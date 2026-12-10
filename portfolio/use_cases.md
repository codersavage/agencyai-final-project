# Three examples of my AI use

All three are sessions with my OpenClaw agent. The counts come from the session logs, read by `scripts/extract_sessions.py`. Each example still needs the course claim it supports or challenges.

## 1. Trading case study, Oct 4 to Oct 9

1. **Goal.** I asked the agent to take a first pass at a trading case study: a strategy that bets against each stock's overnight price gap.
2. **Correction and back and forth.** I sent about 40 messages over five days. The agent reported that adjusting the strategy for VIX, the market's volatility index, made it worse. I expected the opposite, so I asked it to explain its approach in plain English. The explanation exposed a flaw in how the test was built, and the fixed test supported my hypothesis. I also asked "what is beta?" twice, and told it "you're yapping way too much" and "be concise."
3. **Skills used.** One. The agent loaded `brain-organize` when I asked it to save the exchange.
4. **Brain information used.** It never opened my profile. Information went the other way: it wrote the exchange to the inbox, and at my request added a principle in my own wording, "Keep the human able to hold the hypothesis." My "yapping" feedback became a second principle. No later session with me opened the principles file.

## 2. Course project report, Nov 28 to Dec 2

1. **Goal.** I wanted a replication of a paper's results and a written report for my 10.384 final project.
2. **Correction and back and forth.** I sent twelve messages. The agent finished the whole project alone in 24 minutes, and then I asked it to explain the process it used. Most of my later messages corrected the writing: "be concise," "there's a lot of yap," "i still don't get it," "fewer numbers is better," and "skip the verification just make citations." I had already given the first two corrections in October.
3. **Skills used.** The agent loaded four: `paper-replication-audit`, `python-data-stack-execution`, `latex-document-build`, and `mit-6100-python-style`. It did not load `research-result-reporting`, the skill written for reporting results to me. My feedback from this session was added to that skill afterward.
4. **Brain information used.** A memory search found the agent's own audit of the same paper from October, which saved work. It never opened my profile. My preferences went into the inbox and stayed there.

## 3. Speed journal slide and script, Nov 30 to Dec 1

1. **Goal.** I wanted a one-page slide explaining a paper and a two-minute spoken script for 10.384.
2. **Correction and back and forth.** I sent eleven messages over 17 hours, and the work covered three different papers. My edits were about format and voice: remove the header but keep my name, drop the caption, change "The catch" to "Downside:", and "write a script thats more coherent, less about test more about motivation." My last requests, including "what's a 'hit' in this paper?", got no visible answer.
3. **Skills used.** Five: `browser-page-reading`, `browser-automation`, `canvas`, `latex-document-build`, and `paper-slide-deck`. The agent also staged an update to `paper-slide-deck` with my format preferences.
4. **Brain information used.** When the course site was logged out, the agent read the syllabus rules from a two-day-old inbox note, which kept the work moving. It wrote to the inbox six times and ran six memory searches, some to find my original request in its own session. It never opened my profile.
