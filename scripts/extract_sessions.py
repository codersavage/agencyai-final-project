"""
Turn OpenClaw session logs into readable transcripts plus a usage table.

OpenClaw keeps live sessions in a SQLite database and archived sessions as
zstd-compressed JSONL files. This script reads both, writes one plain-text
transcript per session, and writes index.tsv, which records for every session
which brain files the agent opened and which it changed.

Usage:
    python3 extract_sessions.py OUTPUT_DIR [AGENT_NAME]
"""

import json
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

OPENCLAW_HOME = Path.home() / ".openclaw"
BRAIN_FOLDERS = (
    "00_PROFILE|01_GOALS|02_PROJECTS|03_IDEAS|04_PRINCIPLES|"
    "07_ROUTINES|09_CONVERSATIONS|99_INBOX|educator"
)
BRAIN_PATH = re.compile(
    rf"(?:(?:{BRAIN_FOLDERS})/[\w.\-]*|PersonalAI/(?:README|AGENTS|DREAMS)\.md)"
)
WRITE_CALL = re.compile(r"\b(?:write|edit|apply_patch)\s*\(|>>?\s*\S*\.md")
# A skill is loaded by reading its SKILL.md or by calling skills.read("name")
SKILL_LOAD = re.compile(
    r"""(?:([\w\-]+)/SKILL\.md|skills\.read\(\s*\\?["']([\w\-]+))"""
)
MEMORY_SEARCH = re.compile(r"\b(?:memory_search|memory_get|sessions_search)\b")
USER_TEXT_LIMIT = 6000
ASSISTANT_TEXT_LIMIT = 2500


def decompress(blob):
    """
    Decompress one zstd-compressed blob with the zstd command line tool.

    Parameters:
        blob (bytes): The compressed bytes
    Returns:
        The decompressed text
    """
    result = subprocess.run(
        ["zstd", "-dc"], input=blob, capture_output=True, check=True
    )
    return result.stdout.decode("utf-8", errors="replace")


def parse_lines(text):
    """
    Parse JSONL text into a list of events, skipping lines that do not parse.

    Parameters:
        text (str): One JSON object per line
    Returns:
        A list of event dictionaries
    """
    events = []
    for line in text.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return events


def read_archived_sessions(sessions_dir):
    """
    Read every archived session file in a folder.

    Parameters:
        sessions_dir (Path): Folder holding *.jsonl.deleted.*.zst files
    Returns:
        A dictionary that maps session id to its list of events
    """
    sessions = {}
    for archive in sorted(sessions_dir.glob("*.zst")):
        session_id = archive.name.split(".")[0]
        sessions[session_id] = parse_lines(decompress(archive.read_bytes()))
    return sessions


def read_live_sessions(database_path):
    """
    Read every session stored in an agent's SQLite database.

    Parameters:
        database_path (Path): The agent's openclaw-agent.sqlite file
    Returns:
        A dictionary that maps session id to its list of events
    """
    connection = sqlite3.connect(f"file:{database_path}?mode=ro", uri=True)
    rows = connection.execute(
        "SELECT session_id, event_json, event_zstd FROM transcript_events "
        "ORDER BY session_id, seq"
    )
    sessions = {}
    for session_id, event_json, event_zstd in rows:
        if event_json is None:
            event_json = decompress(event_zstd)
        sessions.setdefault(session_id, []).extend(parse_lines(event_json))
    connection.close()
    return sessions


def clip(text, limit):
    """
    Shorten text to a character limit and say how much was cut.

    Parameters:
        text (str): The text to shorten
        limit (int): The most characters to keep
    Returns:
        The text, cut at the limit with a note when it was longer
    """
    if len(text) <= limit:
        return text
    return f"{text[:limit]} [... {len(text) - limit} more characters cut]"


def content_blocks(message):
    """
    Return a message's content as a list of blocks.

    Parameters:
        message (dict): A message with string or list content
    Returns:
        A list of block dictionaries
    """
    content = message.get("content", "")
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return content


def render_session(events):
    """
    Build a readable transcript and usage facts for one session.

    Parameters:
        events (list): The session's events in order
    Returns:
        A tuple of the transcript text and a dictionary of usage facts
    """
    lines = []
    facts = {
        "start": "",
        "origin": "human",
        "user_messages": 0,
        "tool_calls": 0,
        "brain_read": set(),
        "brain_written": set(),
        "skills_read": set(),
        "memory_searches": 0,
    }
    for event in events:
        if event.get("type") == "session":
            facts["start"] = event.get("timestamp", "")
            continue
        message = event.get("message")
        if not isinstance(message, dict):
            continue
        role = message.get("role")
        timestamp = event.get("timestamp", "")[:16]
        for block in content_blocks(message):
            kind = block.get("type")
            if role == "user" and kind == "text":
                text = block.get("text", "")
                if facts["user_messages"] == 0 and text.startswith("[cron:"):
                    facts["origin"] = "cron"
                facts["user_messages"] += 1
                lines.append(f"\n### USER {timestamp}\n{clip(text, USER_TEXT_LIMIT)}")
            elif role == "assistant" and kind == "text":
                text = block.get("text", "")
                lines.append(
                    f"\n### ASSISTANT {timestamp}\n{clip(text, ASSISTANT_TEXT_LIMIT)}"
                )
            elif role == "assistant" and kind == "toolCall":
                facts["tool_calls"] += 1
                arguments = json.dumps(block.get("arguments", {}))
                touched = sorted(set(BRAIN_PATH.findall(arguments)))
                # A call counts as a write when it edits a file or redirects into one
                is_write = bool(WRITE_CALL.search(arguments))
                target = facts["brain_written"] if is_write else facts["brain_read"]
                target.update(touched)
                skill_matches = SKILL_LOAD.findall(arguments)
                skills = sorted({path_name or call_name for path_name, call_name in skill_matches})
                facts["skills_read"].update(skills)
                searched_memory = bool(MEMORY_SEARCH.search(arguments))
                searched_memory = searched_memory or bool(
                    MEMORY_SEARCH.search(block.get("name", ""))
                )
                if searched_memory:
                    facts["memory_searches"] += 1
                title = block.get("arguments", {}).get("title", "")
                verb = "wrote" if is_write else "read"
                note = f" {verb} brain: {', '.join(touched)}" if touched else ""
                if skills:
                    note += f" loaded skill: {', '.join(skills)}"
                if searched_memory:
                    note += " searched memory"
                lines.append(f"[tool {block.get('name')}: {title}]{note}")
    return "\n".join(lines), facts


def main():
    """
    Write a transcript per session and an index of brain-file usage.

    Returns:
        None
    """
    output_dir = Path(sys.argv[1])
    agent_name = sys.argv[2] if len(sys.argv) > 2 else "main"
    agent_dir = OPENCLAW_HOME / "agents" / agent_name
    output_dir.mkdir(parents=True, exist_ok=True)

    sessions = read_archived_sessions(agent_dir / "sessions")
    sessions.update(read_live_sessions(agent_dir / "agent" / "openclaw-agent.sqlite"))

    index_rows = []
    for session_id, events in sessions.items():
        transcript, facts = render_session(events)
        if facts["user_messages"] == 0:
            continue
        day = facts["start"][:10] or "unknown"
        file_name = f"{day}_{facts['origin']}_{session_id[:8]}.txt"
        header = f"# session {session_id} started {facts['start']} origin {facts['origin']}\n"
        (output_dir / file_name).write_text(header + transcript)
        index_rows.append(
            [
                file_name,
                facts["origin"],
                str(facts["user_messages"]),
                str(facts["tool_calls"]),
                str(len(transcript)),
                ";".join(sorted(facts["brain_read"])),
                ";".join(sorted(facts["brain_written"])),
                ";".join(sorted(facts["skills_read"])),
                str(facts["memory_searches"]),
            ]
        )

    index_rows.sort()
    column_names = [
        "file", "origin", "user_messages", "tool_calls",
        "characters", "brain_read", "brain_written",
        "skills_read", "memory_searches",
    ]
    table = ["\t".join(column_names)] + ["\t".join(row) for row in index_rows]
    (output_dir / "index.tsv").write_text("\n".join(table) + "\n")


if __name__ == "__main__":
    main()
