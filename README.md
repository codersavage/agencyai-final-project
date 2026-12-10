# Does a personal brain make an agent work better for me?

This is my final project for the AgencyAI class. It studies my "personal brain": a folder of Markdown notes about me that my OpenClaw agent uses as context.

Start with [summary.md](summary.md). It is the one-page statement of the claim, the evidence, and the limits.

## The brain repo

The brain itself is a separate repo: https://github.com/codersavage/AnantBrain

It is private, so you need to be added as a collaborator to open it.

## What is in this repo

| Path | What it holds |
| --- | --- |
| [summary.md](summary.md) | The claim, the evidence, and the limits. |
| [scripts/extract_sessions.py](scripts/extract_sessions.py) | Reads OpenClaw's session logs and writes a transcript per session, plus a table of which brain files, skills, and memory searches each session used. |
| [cover_letter_test/](cover_letter_test/) | The test script, the letters each model produced, and my ratings. |
| [portfolio/](portfolio/) | Three skills from my own workflow and three examples of my AI use. |

## Running the code

The session script reads the logs on my machine, so it only works where OpenClaw has run.

```bash
python3 scripts/extract_sessions.py OUTPUT_DIR
```

The cover letter test needs the Claude Code command line and a local copy of the brain.

```bash
python3 cover_letter_test/run_test.py claude-sonnet-5-5
python3 cover_letter_test/run_test.py claude-sonnet-5-5 fill_in
```

## What is left out

The prompts that contain the whole brain, the raw run records, and the session transcripts are excluded by `.gitignore`.
