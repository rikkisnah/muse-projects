"""One-stop book pipeline: Kindle link -> rebuilt ebook in Drive.

    python book.py URL [--run-name X] [--from STAGE]
                       [--proofread sheet|skip] [--no-commit]
                       [--typeset-pdf] [--yes]
                       [--title T] [--subtitle S] [--author A]

Stages: capture (all pages, from the beginning, dynamically
sized cap) -> identify (title-based friendly slug) -> file the
raw scan (Drive rik-ebooks/ + the rik-ebooks repo) -> rebuild
(OCR, layout, audit, typeset EPUB) -> facsimile PDF (cleaned
screenshots with a searchable text layer) -> validate ->
deliver to Drive rik-ebooks/rebuilt/ -> commits (no push).

Progress is kept in output/<run>/pipeline-state.json; rerunning
resumes from the first unfinished stage. The only manual acts
are the one-time browser sign-in and, if the start gate fails,
jumping to the cover. With --proofread=sheet the rebuild stage
pauses once the proofreading contact sheets exist; fill
corrections/prose.json (and optionally build/drops/inserts.json)
in the book folder, then rerun the same command to finish.
"""

import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import time
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

from captureloop.browser import open_browser
from captureloop.completeness import check_locations, parse_footer
from captureloop.convert import convert_all, ocr_page
from captureloop.imagediff import is_near_identical
from captureloop.loop import (CaptureConfig, estimate_cap,
                              rewind_to_start, run_capture)
from captureloop.naming import find_pages, page_filename
from captureloop.verify import verify_conversion

STAGES = ("capture", "identify", "file-raw", "rebuild", "deliver")


def slugify(title, limit=60):
    text = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if len(slug) > limit:
        slug = slug[:limit].rsplit("-", 1)[0]
    return slug or "book"


def parse_asin(url):
    m = re.search(r"(?:asin=|/dp/|/product/)([A-Z0-9]{10})", url)
    return m.group(1) if m else "book"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def drive_rik_ebooks():
    base = Path.home() / "Library" / "CloudStorage"
    for cand in sorted(base.glob("GoogleDrive-*")):
        rik = cand / "My Drive" / "rik-ebooks"
        if rik.is_dir():
            return rik
    raise SystemExit("Google Drive rik-ebooks folder not found under "
                     "~/Library/CloudStorage/GoogleDrive-*/My Drive/")


def drive_id(path):
    try:
        out = subprocess.run(["xattr", "-p", "com.google.drivefs.item-id#S",
                              str(path)], capture_output=True, text=True)
        return out.stdout.strip() or None
    except OSError:
        return None


def wait_drive_id(path, timeout=300):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        got = drive_id(path)
        if got:
            return got
        time.sleep(5)
    return None


def drive_link(file_id):
    return f"https://drive.google.com/file/d/{file_id}/view" if file_id else None


class State:
    def __init__(self, work):
        self.path = work / "pipeline-state.json"
        self.data = json.loads(self.path.read_text()) if self.path.exists() else {}

    def done(self, stage):
        return self.data.get(stage, {}).get("status") == "done"

    def mark(self, stage, **info):
        self.data[stage] = {"status": "done", "at": time.strftime("%Y-%m-%d %H:%M:%S"),
                            **info}
        self.path.write_text(json.dumps(self.data, indent=1))

    def get(self, stage, key, default=None):
        return self.data.get(stage, {}).get(key, default)


def footer_of_screenshot(raw, scratch):
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    crop = im.crop((280, 832, 1000, 900))
    crop = crop.resize((crop.width * 2, crop.height * 2))
    path = scratch / "footer.png"
    crop.save(path)
    try:
        return parse_footer(ocr_page(path))
    except Exception:
        return None


def merge_segments(seg_dirs, out_dir):
    """Append segment screenshots, dropping the overlapping prefix."""
    out_dir.mkdir(parents=True, exist_ok=True)
    merged = []
    for seg in seg_dirs:
        pages = find_pages(seg)
        drop = 0
        if merged:
            tail = [Image.open(p).convert("RGB") for p in merged[-3:]]
            head = [Image.open(p).convert("RGB") for p in pages[:3]]
            for k in range(min(3, len(head), len(tail)), 0, -1):
                if all(is_near_identical(tail[-k + i], head[i])
                       for i in range(k)):
                    drop = k
                    break
        for src in pages[drop:]:
            dst = out_dir / page_filename(len(merged) + 1)
            shutil.copyfile(src, dst)
            merged.append(dst)
    return merged


def _verify_and_mark_capture(state, work, shots, total, started):
    verified = verify_conversion(shots_dir=shots,
                                 pdf_path=work / "capture.pdf",
                                 md_path=work / "capture.md")
    samples = []
    for line in (work / "capture.md").read_text().splitlines():
        f = parse_footer(line)
        if f:
            samples.append(f)
    issues = check_locations(samples)
    fatal = [i for i in issues if not i.startswith("gap:")]
    for issue in issues:
        print(f"[capture] completeness: {issue}")
    if fatal:
        raise SystemExit(f"capture incomplete: {fatal}")
    total = total or next((s.total for s in reversed(samples)
                           if s.kind == "page"), None)
    state.mark("capture", pages=verified.screenshots, total=total,
               seconds=round(time.monotonic() - started))
    print(f"[capture] VERIFY PASS {verified.screenshots} pages, "
          f"{time.monotonic() - started:.0f}s")


def stage_capture(args, state, work):
    if state.done("capture"):
        print("[capture] already done, skipping")
        return
    shots = work / "shots"
    if shots.exists() and find_pages(shots):
        # A prior run finished capturing but failed a late check:
        # converted files next to the shots prove it. Re-verify
        # instead of capturing the whole book again.
        if (work / "capture.md").exists() and (work / "capture.pdf").exists():
            print("[capture] reusing captured screenshots, re-verifying")
            _verify_and_mark_capture(state, work, shots, None,
                                     time.monotonic())
            return
        raise SystemExit(f"{shots} already has screenshots but capture is "
                         "not marked done; move it aside or pick --run-name")
    config = CaptureConfig()
    started = time.monotonic()
    with open_browser(profile_dir=args.profile) as session:
        session.goto(args.url)
        if not args.yes:
            input("Sign in if needed in the Chrome window, then press "
                  "Enter here to rewind and capture: ")
            session.goto(args.url)
        moved = rewind_to_start(take_screenshot=session.screenshot,
                                turn_back=session.turn_back, config=config)
        print(f"[capture] rewound {moved} page(s)")
        session.dismiss_dialogs()
        footer = footer_of_screenshot(session.screenshot(), work)
        total = footer.total if footer and footer.kind == "page" else None
        if footer and footer.current > max(2, footer.total * 0.02):
            if args.yes:
                raise SystemExit(f"start gate failed: footer at "
                                 f"{footer.current} of {footer.total}")
            input(f"Book still at {footer.current} of {total}. Jump to "
                  "the cover in Chrome, then press Enter: ")
            rewind_to_start(take_screenshot=session.screenshot,
                            turn_back=session.turn_back, config=config)
            footer = footer_of_screenshot(session.screenshot(), work)
            total = footer.total if footer and footer.kind == "page" else total
        cap = estimate_cap(total)
        estimate = f"~{cap} max screenshots"
        print(f"[capture] book total: {total or 'unknown'}; cap {estimate}")
        seg_dirs, index = [], 1
        while True:
            seg = work / f"seg-{index}"
            result = run_capture(
                take_screenshot=session.screenshot,
                turn_page=session.turn, out_dir=seg,
                config=CaptureConfig(max_pages=cap))
            seg_dirs.append(seg)
            pace = result.stats.get("elapsed", 0) / max(result.pages_saved, 1)
            print(f"[capture] segment {index}: {result.status}, "
                  f"{result.pages_saved} page(s), {pace:.2f} s/page")
            if result.status == "clean":
                break
            index += 1
            if index > 20:
                raise SystemExit("capture exceeded 20 capped segments")
    merge_segments(seg_dirs, shots)
    convert_all(in_dir=shots, out_pdf=work / "capture.pdf",
                out_md=work / "capture.md", force=True)
    _verify_and_mark_capture(state, work, shots, total, started)


_SKIP_WORDS = ("kindle", "copyright", "contents", "published", "isbn",
               "all rights", "edition", "press", "books", "inc.")


def derive_metadata(md_text):
    """Best-effort title/author from the Markdown front pages."""
    sections = re.split(r"^## Page \d+\s*$", md_text, flags=re.M)[1:6]
    lines = [l.strip() for s in sections for l in s.splitlines() if l.strip()]
    author = None
    for line in lines:
        m = re.match(r"(?:by\s+)?([A-Z][A-Za-z.'-]+(?: [A-Z][A-Za-z.'-]+)+"
                     r"(?:,? (?:and|&) [A-Z][A-Za-z.'-]+"
                     r"(?: [A-Z][A-Za-z.'-]+)+)?)$", line)
        if m and " " in line and len(line) < 70 and author is None:
            author = m.group(1)
    candidates = []
    for line in lines:
        low = line.lower()
        if any(w in low for w in _SKIP_WORDS) or len(line) < 8 or len(line) > 90:
            continue
        words = line.split()
        titleish = sum(1 for w in words if w[:1].isupper())
        if titleish >= max(2, len(words) - 1):
            candidates.append(line)
    title = max(candidates, key=len) if candidates else None
    return title, author


def stage_identify(args, state, work):
    if state.done("identify"):
        print("[identify] already done, skipping")
        return
    derived_title, derived_author = derive_metadata(
        (work / "capture.md").read_text())
    title = args.title or derived_title
    author = args.author or derived_author or ""
    if not title:
        raise SystemExit("could not derive the book title; pass --title/--author")
    slug = args.slug or slugify(title)
    print(f"[identify] title={title!r} author={author!r} slug={slug}")
    if derived_title and args.title and derived_title != title:
        print(f"[identify] (auto-derived title was {derived_title!r})")
    state.mark("identify", title=title, subtitle=args.subtitle or "",
               author=author, slug=slug, asin=parse_asin(args.url))


def stage_file_raw(args, state, work):
    if state.done("file-raw"):
        print("[file-raw] already done, skipping")
        return
    slug = state.get("identify", "slug")
    title = state.get("identify", "title")
    subtitle = state.get("identify", "subtitle") or ""
    author = state.get("identify", "author") or ""
    asin = state.get("identify", "asin")
    drive = drive_rik_ebooks()
    dest = drive / f"{slug}.pdf"
    raw = work / "capture.pdf"
    if dest.exists():
        if sha256(dest) != sha256(raw):
            raise SystemExit(f"{dest} exists with different content; "
                             "refusing to overwrite")
        print("[file-raw] Drive copy already present with same hash")
    else:
        shutil.copyfile(raw, dest)
    if sha256(dest) != sha256(raw):
        raise SystemExit("Drive copy hash mismatch")
    file_id = wait_drive_id(dest)
    link = drive_link(file_id)
    print(f"[file-raw] Drive: {link or dest}")
    rik = Path(args.rik).expanduser()
    book = rik / slug
    (book / "source").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(work / "capture.md", book / f"{slug}.md")
    src = book / "source" / f"{slug}.pdf"
    if not src.exists():
        shutil.copyfile(dest, src)
    if sha256(src) != sha256(dest):
        raise SystemExit("source copy hash mismatch vs Drive")
    full_title = title + (f": {subtitle}" if subtitle else "")
    (book / "README.md").write_text(
        f"# {title}\n\n**{full_title}**\nby {author}\n\n"
        f"- Kindle book on Amazon: https://read.amazon.com/?asin={asin}\n"
        f"  (ASIN: {asin})\n"
        f"- Markdown (personal OCR copy):\n  [{slug}.md]({slug}.md)\n"
        f"- PDF (private): {link or '(Drive id pending)'}\n"
        "  (Google Drive, `My Drive/rik-ebooks/` — sign-in required, "
        "not shared publicly)\n")
    repo_readme = rik / "README.md"
    text = repo_readme.read_text()
    if f"]({slug}/)" not in text:
        entry = (f"- [{title}]({slug}/)\n"
                 f"  by {author} · [Kindle on Amazon]"
                 f"(https://read.amazon.com/?asin={asin}) ·\n"
                 f"  Markdown in folder · PDF: [private (Google Drive)]"
                 f"({link or ''})\n")
        repo_readme.write_text(text.rstrip("\n") + "\n" + entry)
    state.mark("file-raw", drive_id=file_id, drive_link=link)
    print(f"[file-raw] filed under {slug}/ in rik-ebooks")


class PipelinePause(Exception):
    """Raised when a human/agent step (proofreading) must happen."""


def rik_python(rik):
    return str(Path(rik).expanduser() / ".venv" / "bin" / "python")


def run_cmd(cmd, cwd=None):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], cwd=cwd, check=True)


def detect_skip(md_text):
    parts = re.split(r"^## Page (\d+)\s*$", md_text, flags=re.M)[1:]
    sections = {int(n): body for n, body in zip(parts[::2], parts[1::2])}
    contents = []
    for n in sorted(sections):
        lines = [l.strip() for l in sections[n].splitlines() if l.strip()]
        if not contents:
            if any(l.lower() == "contents" for l in lines[:3]):
                contents.append(n)
            continue
        numbered = sum(1 for l in lines if re.search(r"\d{1,4}\s*$", l))
        if lines and numbered >= max(3, len(lines) // 3):
            contents.append(n)
        else:
            break
    return sorted({1, 2, 3} | set(contents))


def cover_crop(first_shot):
    try:
        import numpy as np
        g = np.asarray(Image.open(first_shot).convert("L"))
        dark = g[62:818, 120:1160] < 40
        rows = [i for i in range(dark.shape[0]) if dark[i].mean() > 0.5]
        cols = [i for i in range(dark.shape[1]) if dark[:, i].mean() > 0.5]
        if rows and cols:
            return [120 + min(cols), 62 + min(rows),
                    120 + max(cols) + 1, 62 + max(rows) + 1]
    except Exception:
        pass
    return [128, 62, 1152, 810]


def write_book_json(args, state, work, book):
    path = book / "book.json"
    if path.exists():
        return json.loads(path.read_text())
    md = (work / "capture.md").read_text()
    year = ""
    m = re.search(r"(?:©|Copyright)[^\n]*?((?:19|20)\d\d)", md[:20000])
    if m:
        year = m.group(1)
    shots = find_pages(work / "shots")
    cfg = {
        "title": state.get("identify", "title"),
        "subtitle": state.get("identify", "subtitle") or "",
        "author": state.get("identify", "author") or "",
        "year": year, "lang": "en-US",
        "slug": state.get("identify", "slug"),
        "skip": detect_skip(md),
        "cover": {"page": 1, "crop": cover_crop(shots[0])},
        "heading_levels": [{"min": 25, "level": 1}, {"min": 21, "level": 2},
                           {"min": 18, "level": 3}, {"level": 4}],
        "chapter_levels": [1], "toc_depth": 2, "replace": [],
    }
    path.write_text(json.dumps(cfg, indent=1))
    print(f"[rebuild] wrote book.json (skip={cfg['skip']}, cover={cfg['cover']['crop']})")
    return cfg


def drop_candidates(book):
    """Ink-between-words hunt; writes build/drops sheets + candidates."""
    import numpy as np
    from PIL import ImageDraw
    build = book / "build"
    cfg = json.loads((book / "book.json").read_text())
    skip = set(cfg.get("skip", []))
    lay = json.loads((build / "layout.json").read_text())
    out = build / "drops"
    out.mkdir(exist_ok=True)
    edges = [(120, 640), (640, 1160)]
    cache = {}
    cands = []
    for pg in lay:
        page = pg["page"]
        if page in skip:
            continue
        for ci, items in enumerate(pg["cols"]):
            lines = [it for it in items
                     if it.get("t") == "line" and it["base"] - it["y0"] <= 17]
            if not lines:
                continue
            margin = sorted(l["x0"] for l in lines)[len(lines) // 2]
            L, R = edges[ci]
            for l in lines:
                ws = l["words"]
                if not ws:
                    continue
                tests = [(ws[i]["x1"] + 1, ws[i + 1]["x0"] - 1,
                          ws[i]["t"], ws[i + 1]["t"]) for i in range(len(ws) - 1)]
                if ws[0]["x0"] > margin + 16:
                    tests.append((margin, ws[0]["x0"] - 2, None, ws[0]["t"]))
                if ws[-1]["x1"] < R - 24:
                    tests.append((ws[-1]["x1"] + 2, min(R - 2, ws[-1]["x1"] + 58),
                                  ws[-1]["t"], None))
                for gx0, gx1, before, after in tests:
                    if gx1 - gx0 < 11:
                        continue
                    if page not in cache:
                        cache[page] = np.asarray(
                            Image.open(build / "pages" / f"{page:04d}.jpg").convert("L"))
                    g = cache[page]
                    crop = g[l["y0"]:l["base"], int(gx0):int(gx1)]
                    dark = crop < 140
                    if dark.sum() >= 30 and dark.any(axis=0).sum() >= 4:
                        cands.append({"page": page, "col": ci, "y": l["y0"],
                                      "before": before, "after": after,
                                      "gx": [round(gx0), round(gx1)]})
    (out / "candidates.json").write_text(json.dumps(cands, indent=1))
    per = 7
    for s in range(0, len(cands), per):
        tiles = []
        for i, c in enumerate(cands[s:s + per], s + 1):
            im = Image.open(build / "pages" / f"{c['page']:04d}.jpg").convert("RGB")
            L, R = edges[c["col"]]
            crop = im.crop((max(L, c["gx"][0] - 150), max(0, c["y"] - 8),
                            min(R, c["gx"][1] + 150), c["y"] + 34))
            crop = crop.resize((crop.width * 3, crop.height * 3))
            tile = Image.new("RGB", (crop.width, crop.height + 24), "white")
            ImageDraw.Draw(tile).text(
                (4, 5), f"#{i} p{c['page']} c{c['col']} y{c['y']} "
                        f"{c['before']!r} > {c['after']!r}", fill="red")
            tile.paste(crop, (0, 24))
            tiles.append(tile)
        if tiles:
            sheet = Image.new("RGB", (max(t.width for t in tiles),
                                      sum(t.height for t in tiles)), "white")
            y = 0
            for t in tiles:
                sheet.paste(t, (0, y))
                y += t.height
            sheet.save(out / f"sheet-{s // per + 1}.png")
    print(f"[rebuild] dropped-word candidates: {len(cands)} -> {out}")
    return cands


def validate_outputs(book, slug):
    from pypdf import PdfReader
    pdf = book / f"{slug}.pdf"
    epub = book / f"{slug}.epub"
    reader = PdfReader(str(pdf))
    sample = reader.pages[min(10, len(reader.pages) - 1)].extract_text() or ""
    if len(sample.strip()) < 40:
        raise SystemExit("facsimile text layer looks empty on sampled page")
    z = zipfile.ZipFile(epub)
    if z.testzip() is not None:
        raise SystemExit("EPUB zip corrupt")
    for name in z.namelist():
        if name.endswith((".xhtml", ".html")):
            ET.fromstring(z.read(name))
    print(f"[validate] PDF {len(reader.pages)} pages, text layer ok; "
          f"EPUB {len(z.namelist())} entries parse ok")
    return len(reader.pages)


def stage_rebuild(args, state, work):
    if state.done("rebuild"):
        print("[rebuild] already done, skipping")
        return
    rik = Path(args.rik).expanduser()
    slug = state.get("identify", "slug")
    book = rik / slug
    build = book / "build"
    py = rik_python(rik)
    write_book_json(args, state, work, book)
    src = book / "source" / f"{slug}.pdf"
    if not (build / "ocr.json").exists():
        run_cmd([py, "tools/ocr.py", src, build], cwd=rik)
    run_cmd([py, "tools/layout.py", build], cwd=rik)
    drop_candidates(book)
    run_cmd([py, "tools/assemble.py", book], cwd=rik)
    audit = subprocess.run([py, "tools/audit.py", str(book)], cwd=rik)
    if audit.returncode != 0 and not args.skip_audit:
        raise SystemExit(f"audit gate failed; see {build / 'audit.json'} "
                         "(fix with overrides, or rerun with --skip-audit)")
    flagged = 0
    index = build / "prose" / "index.json"
    if index.exists():
        flagged = len(json.loads(index.read_text()))
    corrections = book / "corrections" / "prose.json"
    if args.proofread == "sheet" and flagged and not corrections.exists():
        raise PipelinePause(
            f"{flagged} flagged blocks: proofread {build / 'prose'}/sheet-*.png "
            f"against prose/index.json into {corrections} "
            f'({{"id": [["wrong", "right"]]}}), optionally write dropped '
            f"words to {build / 'drops' / 'inserts.json'} "
            '({"insert": [[page, col, y, before, after, word]]}), '
            "then rerun the same command.")
    inserts_file = build / "drops" / "inserts.json"
    if inserts_file.exists():
        cfg = json.loads((book / "book.json").read_text())
        have = {tuple(x) for x in cfg.get("insert", [])}
        new = [x for x in json.loads(inserts_file.read_text())["insert"]
               if tuple(x) not in have]
        if new:
            cfg["insert"] = cfg.get("insert", []) + new
            (book / "book.json").write_text(json.dumps(cfg, indent=1))
            run_cmd([py, "tools/assemble.py", book], cwd=rik)
    run_cmd([py, "tools/build.py", book], cwd=rik)
    if args.typeset_pdf:
        shutil.copyfile(book / f"{slug}.pdf", book / f"{slug}-typeset.pdf")
    run_cmd([py, "tools/facsimile.py", book], cwd=rik)
    pages = validate_outputs(book, slug)
    state.mark("rebuild", pages=pages, flagged=flagged)
    print(f"[rebuild] done ({pages} facsimile pages)")


def git_commit(rik, files, message):
    run_cmd(["git", "add"] + files, cwd=rik)
    clean = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=rik)
    if clean.returncode != 0:
        run_cmd(["git", "commit", "-m", message], cwd=rik)
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                             cwd=rik, capture_output=True, text=True)
        return out.stdout.strip()
    return None


def stage_deliver(args, state, work):
    if state.done("deliver"):
        print("[deliver] already done, skipping")
        return
    slug = state.get("identify", "slug")
    title = state.get("identify", "title")
    rik = Path(args.rik).expanduser()
    book = rik / slug
    rebuilt = drive_rik_ebooks() / "rebuilt"
    links = {}
    for ext in ("pdf", "epub"):
        src = book / f"{slug}.{ext}"
        dest = rebuilt / f"{slug}.{ext}"
        if dest.exists() and sha256(dest) != sha256(src):
            if not args.replace_delivered:
                raise SystemExit(f"{dest} exists with different content; "
                                 "pass --replace-delivered to replace it")
        shutil.copyfile(src, dest)
        if sha256(dest) != sha256(src):
            raise SystemExit(f"Drive copy hash mismatch for {dest}")
        links[ext] = drive_link(wait_drive_id(dest))
        print(f"[deliver] {ext}: {links[ext] or dest}")
    commits = []
    if not args.no_commit:
        c1 = git_commit(rik, ["README.md", f"{slug}/README.md",
                              f"{slug}/{slug}.md"], f"Add {title} ebook")
        groups = [f"{slug}/book.json"]
        if (book / "corrections").exists():
            groups.append(f"{slug}/corrections")
        c2 = git_commit(rik, groups, f"Rebuild {title}")
        commits = [c for c in (c1, c2) if c]
    state.mark("deliver", links=links, commits=commits)
    print(f"[deliver] done. PDF: {links.get('pdf')}  EPUB: {links.get('epub')}")


def main(argv=None):
    p = argparse.ArgumentParser(description="Kindle link -> rebuilt ebook")
    p.add_argument("url")
    p.add_argument("--run-name")
    p.add_argument("--profile", default="chrome-profile")
    p.add_argument("--rik", default="~/src/rikkisnah/rik-ebooks")
    p.add_argument("--from", dest="from_stage", choices=STAGES)
    p.add_argument("--proofread", choices=("sheet", "skip"), default="sheet")
    p.add_argument("--skip-audit", action="store_true")
    p.add_argument("--no-commit", action="store_true")
    p.add_argument("--typeset-pdf", action="store_true")
    p.add_argument("--replace-delivered", action="store_true")
    p.add_argument("--yes", action="store_true",
                   help="no sign-in prompt (profile already signed in)")
    p.add_argument("--title")
    p.add_argument("--subtitle")
    p.add_argument("--author")
    p.add_argument("--slug")
    args = p.parse_args(argv)
    if shutil.which("tesseract") is None:
        raise SystemExit("tesseract not found (brew install tesseract)")
    run_name = args.run_name or f"book-{parse_asin(args.url)}"
    work = Path("output") / run_name
    work.mkdir(parents=True, exist_ok=True)
    state = State(work)
    start = STAGES.index(args.from_stage) if args.from_stage else 0
    fns = {"capture": stage_capture, "identify": stage_identify,
           "file-raw": stage_file_raw, "rebuild": stage_rebuild,
           "deliver": stage_deliver}
    try:
        for stage in STAGES[start:]:
            fns[stage](args, state, work)
    except PipelinePause as pause:
        print(f"\nPAUSED for proofreading: {pause}")
        return 2
    links = state.get("deliver", "links", {}) or {}
    print("\nDONE")
    print(f"  raw PDF:  {state.get('file-raw', 'drive_link')}")
    print(f"  rebuilt PDF (facsimile): {links.get('pdf')}")
    print(f"  rebuilt EPUB (typeset):  {links.get('epub')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
