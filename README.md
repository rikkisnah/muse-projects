# Projects built with Meta Muse

Small, self-contained projects built with Meta Muse (Muse Code).
Each folder is one project with its own README that explains what it
does, how to run it and how it works.

## Projects

| Project | What it does | Language |
|---------|--------------|----------|
| [Pagerazzi capture loop](pagerazzi/) | Opens a web page in Chrome, screenshots each page as it steps through the content, then stitches the screenshots into a PDF and reads their text into Markdown with OCR | Python |

## Running a project

Go into the project folder and follow its README. For the capture
loop everything is driven by its `Makefile`:

```bash
cd pagerazzi
make help    # all targets and variables
make setup   # venv + dependencies + unit tests
make local   # capture the bundled test page, no account needed
```

Step-by-step manual and copy-paste Muse prompts for that project
are in its [`RUNBOOK.md`](pagerazzi/RUNBOOK.md).

## Licence

[MIT](LICENSE). Use the code however you like.

## Disclaimer

A personal, unofficial collection of projects. Not affiliated with
or endorsed by Meta.
