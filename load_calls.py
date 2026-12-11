"""Turn the row-per-turn CSV into one readable transcript per call."""
import os
import pandas as pd
from config import TURNS_CSV, SAMPLE_CSV


def pick_source():
    # Prefer real calls; fall back to sample data so the project runs on day one
    return TURNS_CSV if os.path.exists(TURNS_CSV) else SAMPLE_CSV


def format_turn(row):
    # Show who spoke, and when the agent used a tool (helps spot wrong_tool failures)
    lines = []
    if pd.notna(row["user_text"]) and str(row["user_text"]).strip():
        lines.append(f"Caller: {row['user_text']}")
    if pd.notna(row["agent_text"]) and str(row["agent_text"]).strip():
        lines.append(f"Agent: {row['agent_text']}")
    if pd.notna(row["tool_called"]) and str(row["tool_called"]).strip():
        lines.append(f"[tool: {row['tool_called']}]")
    return "\n".join(lines)


def load_transcripts(path=None):
    """Return a dict: {call_id: transcript_text}."""
    df = pd.read_csv(path or pick_source(), dtype={"call_id": str})
    df = df.sort_values(["call_id", "turn_no"])  # keep turns in speaking order

    transcripts = {}
    for call_id, turns in df.groupby("call_id"):
        parts = [format_turn(row) for _, row in turns.iterrows()]
        transcripts[call_id] = "\n".join(p for p in parts if p)
    return transcripts


if __name__ == "__main__":
    calls = load_transcripts()
    print(f"Loaded {len(calls)} calls from {pick_source()}\n")
    first_id = next(iter(calls))  # show one so I can eyeball the format
    print(f"--- {first_id} ---\n{calls[first_id]}")
