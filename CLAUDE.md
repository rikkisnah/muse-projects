# CLAUDE.md

> `AGENTS.md` is a symlink to `CLAUDE.md` (Claude Code and Codex CLI are used
> interchangeably), so the two are always identical. **Edit `CLAUDE.md` only;
> never replace the symlink with a regular file.**

Guidance for coding agents working in this repository.

## What this repo is

A set of small projects built with **Meta Muse** (Muse Code). The repo is
meant to be **shared with people outside**, so everything in it is written
for a reader who has never seen the project before.

## Layout

- One folder per project, named for the project: `pagerazzi/`, and so on.
- Each folder is self-contained: its code, its own dependency files if it
  needs them, and a `README.md` that explains what it does, how to run it,
  how it works and what to try next. Larger projects keep their own
  `TASKS.md` (the governing spec), `CONTEXT.md` (measured facts) and
  `MEMORY.md` (decisions and lessons) in the project folder.
- The root `README.md` is the index. **When a project is added, add a row
  to its Projects table.**

## Writing for outside readers

- **Point to public documentation** for facts about tools and libraries.
  If a fact was measured here instead, say so ("observed") rather than
  leaving it unsourced. Never cite a local path, a private note or this
  conversation as a source.
- **This repo is where the knowledge lives.** When something new is learned
  about a project, write it into that project's `CONTEXT.md` (facts) or
  `MEMORY.md` (lessons and decisions) in the same piece of work.
- No personal details and no secrets: never include an account name, IP
  address, token, password or local path under a home folder, and never
  commit run outputs that may hold them. Each project's `.gitignore`
  covers its outputs.
- Example output in READMEs must come from a real run, with those details
  replaced.

## Files to read first

| File | Purpose |
|------|---------|
| `TASKS.md` | What is done, what is next (repo level) |
| `<project>/TASKS.md` | The governing spec for that project, where present |
| `<project>/README.md` | What the project does and how to run it |

Keep `TASKS.md` current: update it when work starts or finishes, and add to
the project's `MEMORY.md` when something surprising is learned.

## Commands

```bash
cd pagerazzi
make help        # all targets and variables
make setup       # venv + dependencies + unit tests
make test        # unit tests, no browser
make local       # capture the bundled test page end to end
make validate    # tests + local canary + live canary
```

## Git

Commit or push only when the user asks.
