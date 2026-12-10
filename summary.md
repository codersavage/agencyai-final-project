# Does a personal brain make an agent work better for me?

My project is a "personal brain": a folder of Markdown notes about my background, preferences, goals, and projects, which my OpenClaw agent uses as context. A nightly job adds observations about me to an inbox, and a weekly review is meant to move the good ones into my profile.

## Claim

The brain helps when the agent reads it. In everyday use the agent rarely reads it, so the brain is limited by delivery, not by capture.

## Evidence

**Capture works.** Over ten weeks the nightly job ran 63 times and logged about 240 tagged observations in 30 daily notes.

**The agent rarely opens the brain.** These counts cover all 90 sessions that were not scheduled jobs.

| What the session did | Sessions |
| --- | --- |
| Opened any brain file | 15 |
| Opened a profile file | 7 |
| Loaded a skill | 27 |

In the last two weeks, 47 of 58 sessions were helper sub-tasks that the main agent handed work to. None of them opened the brain.

**Saved lessons did not come back.** On Oct 9 my feedback that long answers are "yapping" was saved as a principle. No later session with me opened that file, and I repeated the correction on Nov 29, Nov 30, and Dec 2. No profile, goals, projects, or principles file was edited after Oct 20.

**Handed over in full, the brain helps.** I asked Claude Sonnet 5.5 for the same cover letter twice. One prompt held a one-sentence description of me. The other held the whole brain. I rated the brain letter 7 out of 10 and the short letter 4. The short letter left a bracketed placeholder where my experience belonged. Every specific claim checked in the brain letter traced back to a line in the brain.

## Limits

- I am the only user, and I built the system I am judging.
- The test is one task, run once per version, and my ratings were not blind.
- The test pasted the whole brain into the prompt. That is the best case, not how my agent uses the brain.
- A safety filter on Claude Opus 5.5 stopped the whole-brain run, so the test moved to Sonnet 5.5. The same kind of filter blocked a close read of my sessions before Nov 24. The counts cover every session, but the close reading covers only the last two weeks.
- The counts see which files a session opened. They do not see what memory search returned, so they undercount brain use.
- The folder organization is a guess. The best structure is unknown, the original was partly recommended by a chat assistant, and nothing here separates the organization from the facts inside it.

## Repo

The repo holds the session-log script in `scripts/`, the cover letter test in `cover_letter_test/`, and my portfolio in `portfolio/`. The brain itself lives in a separate private repo.
