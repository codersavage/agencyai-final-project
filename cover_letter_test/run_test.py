"""
Run the cover letter test: one task, two versions of what the model knows.

Both versions ask the same Claude model for the same cover letter and give it
the same two sentences about Google DeepMind. The short version gets one
sentence about the applicant. The brain version gets every durable file in the
personal brain. Each call runs through the Claude Code command line with tools,
skills, and settings turned off, from an empty folder, so the prompt is the
only source of information about the applicant.

The two letters are saved under runs/MODEL/ as letter_A.md and letter_B.md in
a random order. answer_key.md in the same folder records which is which.

A third version, letter_C.md, takes two steps. It starts from the letter the
short version produced, then gives the model the whole brain and asks it to
keep that letter's organization and fill in the details.

Usage:
    python3 run_test.py [MODEL]
    python3 run_test.py MODEL fill_in
"""

import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_MODEL = "claude-sonnet-5-5"
EFFORT = "high"
TEST_DIR = Path(__file__).parent
BRAIN_DIR = Path.home() / "Documents" / "Building" / "PersonalAI"
BRAIN_ROOT_FILES = ["README.md", "AGENTS.md"]
BRAIN_FOLDERS = [
    "00_PROFILE", "01_GOALS", "02_PROJECTS", "03_IDEAS", "04_PRINCIPLES",
    "07_ROUTINES", "09_CONVERSATIONS", "99_INBOX",
]

TASK = (
    "Write a cover letter explaining why I would be a good fit to work on "
    "computational biology at Google DeepMind. Reply with the letter only."
)
DEEPMIND_DESCRIPTION = (
    "Google DeepMind's science teams build AI models for biology, most notably "
    "AlphaFold, which predicts the 3D structures of proteins and how they "
    "interact with DNA, RNA, and small molecules. Related models include "
    "AlphaMissense and AlphaGenome, which predict the effects of genetic "
    "variants, and AlphaProteo, which designs new proteins that bind to chosen "
    "targets."
)
FILL_IN_TASK = (
    "Below is a draft cover letter written by someone who knew almost nothing "
    "about me. Keep its organization. Fill in each placeholder, and replace "
    "generic claims with concrete details of what I did, taken from my notes, "
    "wherever details are needed. Reply with the letter only."
)
SHORT_DESCRIPTION = (
    "I am Anant Asthana, a computer science student who is interested in "
    "computational biology."
)


def read_brain():
    """
    Collect every durable brain file into one block of text.

    Returns:
        A string holding each file's path and contents, in path order
    """
    paths = [BRAIN_DIR / name for name in BRAIN_ROOT_FILES]
    for folder in BRAIN_FOLDERS:
        paths.extend(sorted((BRAIN_DIR / folder).glob("*.md")))
    sections = []
    for path in paths:
        relative_path = path.relative_to(BRAIN_DIR)
        sections.append(f'<file path="{relative_path}">\n{path.read_text()}\n</file>')
    intro = (
        "Below is my personal brain, a folder of notes about me. "
        "Each file is shown with its path."
    )
    return intro + "\n\n" + "\n\n".join(sections)


def build_prompt(about_me):
    """
    Build the full prompt for one version of the test.

    Parameters:
        about_me (str): Everything this version is told about the applicant
    Returns:
        The prompt text
    """
    return (
        f"About me:\n{about_me}\n\n"
        f"About Google DeepMind's computational biology work:\n"
        f"{DEEPMIND_DESCRIPTION}\n\n"
        f"{TASK}\n"
    )


def ask_model(model, prompt):
    """
    Send one prompt to a Claude model with no tools, skills, or user settings.

    Parameters:
        model (str): The model ID
        prompt (str): The prompt text
    Returns:
        A dictionary with the model's reply and the run details
    """
    command = [
        "claude", "-p",
        "--model", model,
        "--effort", EFFORT,
        "--system-prompt", "You are a helpful assistant.",
        "--tools", "",
        "--setting-sources", "local",
        "--strict-mcp-config",
        "--disable-slash-commands",
        "--no-session-persistence",
        "--output-format", "json",
    ]
    # An empty working folder keeps project instructions and memory out of the run
    with tempfile.TemporaryDirectory() as empty_dir:
        result = subprocess.run(
            command, input=prompt, capture_output=True, text=True, cwd=empty_dir
        )
    if result.returncode != 0:
        raise RuntimeError(f"claude exited {result.returncode}: {result.stderr[:2000]}")
    return json.loads(result.stdout)


def run_fill_in(model):
    """
    Write letter C by filling the short version's letter with brain details.

    Parameters:
        model (str): The model ID, whose short version must already have run
    Returns:
        None
    """
    run_dir = TEST_DIR / "runs" / model
    private_dir = run_dir / "private"
    short_run = json.loads((private_dir / "run_details_short_description.json").read_text())
    draft = short_run["result"].strip()
    prompt = (
        f"About me:\n{read_brain()}\n\n"
        f"About Google DeepMind's computational biology work:\n"
        f"{DEEPMIND_DESCRIPTION}\n\n"
        f"{FILL_IN_TASK}\n\n"
        f"<draft>\n{draft}\n</draft>\n"
    )
    (private_dir / "prompt_fill_in.md").write_text(prompt)
    reply = ask_model(model, prompt)
    (private_dir / "run_details_fill_in.json").write_text(json.dumps(reply, indent=2))
    if reply.get("is_error"):
        raise RuntimeError(f"fill_in failed: {str(reply.get('result'))[:2000]}")
    (run_dir / "letter_C.md").write_text(reply["result"].strip() + "\n")
    key_line = (
        f"- Letter C came from `fill_in`: the short version's letter plus the whole brain, "
        f"a {len(prompt):,}-character prompt."
    )
    if reply.get("safety_stops", 0) > 0:
        key_line += "\n  A safety filter stopped this run, so this file is not a cover letter."
    with open(run_dir / "answer_key.md", "a") as key_file:
        key_file.write(key_line + "\n")


def main():
    """
    Run both versions, save the letters in random order, and write the key.

    Returns:
        None
    """
    model = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MODEL
    if len(sys.argv) > 2 and sys.argv[2] == "fill_in":
        run_fill_in(model)
        return
    run_dir = TEST_DIR / "runs" / model
    private_dir = run_dir / "private"
    private_dir.mkdir(parents=True, exist_ok=True)
    versions = {
        "short_description": build_prompt(SHORT_DESCRIPTION),
        "whole_brain": build_prompt(read_brain()),
    }

    replies = {}
    safety_stops = {}
    for name, prompt in versions.items():
        (private_dir / f"prompt_{name}.md").write_text(prompt)
        reply = ask_model(model, prompt)
        (private_dir / f"run_details_{name}.json").write_text(json.dumps(reply, indent=2))
        if reply.get("is_error"):
            raise RuntimeError(f"{name} failed: {str(reply.get('result'))[:2000]}")
        replies[name] = reply["result"]
        # A safety stop means the reply is the model's refusal, not a letter
        safety_stops[name] = reply.get("safety_stops", 0)

    order = list(versions)
    random.shuffle(order)
    key_lines = ["# Answer key", "", "Open this only after scoring both letters.", ""]
    for label, name in zip(["A", "B"], order):
        (run_dir / f"letter_{label}.md").write_text(replies[name].strip() + "\n")
        prompt_size = len(versions[name])
        key_lines.append(f"- Letter {label} came from `{name}`, a {prompt_size:,}-character prompt.")
        if safety_stops[name] > 0:
            key_lines.append(
                f"  A safety filter stopped this run {safety_stops[name]} time(s), "
                "so this file is not a cover letter."
            )
    (run_dir / "answer_key.md").write_text("\n".join(key_lines) + "\n")


if __name__ == "__main__":
    main()
