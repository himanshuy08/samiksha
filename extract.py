"""Ask the LLM for JSON per call, then validate every value before saving."""
import json
import os
import re
import time
import pandas as pd
from openai import OpenAI, RateLimitError
from config import (BASE_URL, MODEL, API_KEY, TEMPERATURE, RETRY_WAIT_SEC,
                    ALLOWED, PATTERNS, FREE_TEXT, FIELDS, EXTRACTED_CSV)
from load_calls import load_transcripts

CALL_DATE = "2026-12-11"  # fixed so "kal" resolves the same way on every run
client = OpenAI(base_url=BASE_URL, api_key=API_KEY)


def build_prompt(transcript):
    rules = "\n".join(f"- {k}: one of {v}" for k, v in ALLOWED.items())
    return f"""You read a clinic appointment call (Hinglish) and return JSON only.
Call date is {CALL_DATE} (a Friday); use it to turn "kal", "parso" or a weekday
name into a date (a weekday means its next occurrence after the call date).
Use null for anything not mentioned. Never guess a date or time. Keys: {FIELDS}
{rules}
- phone: 10 digits. date: YYYY-MM-DD. time: HH:MM (24-hour, so 4 baje shaam = 16:00).
- date and time are for the appointment the caller wants. If the caller only asks
  about timings or fees, or no day or time is said, use null.
- intent is "other" if the caller asks for something that is not booking,
  rescheduling, cancelling or enquiring about appointments or doctors.
- sentiment: "positive" only if the caller clearly shows happiness or praise;
  polite thanks or a flat tone is "neutral"; frustration or giving up is "negative".
- call_successful is "yes" only if the caller's request was fully done.
- failure_mode is "none" if the call succeeded.
- patient_name: write in English letters. doctor: format "Dr. Name".
- summary: 1-2 lines in English.

Transcript:
{transcript}"""


def ask_llm(transcript):
    for attempt in (1, 2):  # retry once: rate limits are usually short
        try:
            reply = client.chat.completions.create(
                model=MODEL, temperature=TEMPERATURE,
                response_format={"type": "json_object"},
                messages=[{"role": "user", "content": build_prompt(transcript)}])
            return reply.choices[0].message.content
        except RateLimitError:
            if attempt == 2:
                raise
            time.sleep(RETRY_WAIT_SEC)


def parse_json(text):
    # Cut from first { to last } in case the model adds extra words around it
    try:
        return json.loads(text[text.index("{"): text.rindex("}") + 1])
    except ValueError:
        return {}


def clean_value(field, value):
    """Return a valid value or None. Never trust the model's output."""
    # "none" is NOT here: it is a valid failure_mode
    if value is None or str(value).strip().lower() in ("", "null", "n/a"):
        return None
    value = str(value).strip()
    if field in ALLOWED:
        value = value.lower()
        return value if value in ALLOWED[field] else None
    if field == "phone":
        value = re.sub(r"\D", "", value)  # drop spaces, dashes, +
        value = value[-10:] if len(value) == 12 and value.startswith("91") else value
    if field in PATTERNS:
        return value if re.match(PATTERNS[field], value) else None
    return value if field in FREE_TEXT else None


def extract_call(transcript):
    data = parse_json(ask_llm(transcript))
    return {f: clean_value(f, data.get(f)) for f in FIELDS}


if __name__ == "__main__":
    rows = []
    for call_id, text in load_transcripts().items():
        try:
            rows.append({"call_id": call_id, **extract_call(text)})
            print("done", call_id)
        except Exception as err:  # one bad call must not stop the whole run
            print("failed", call_id, err)
            rows.append({"call_id": call_id, **{f: None for f in FIELDS}})
    os.makedirs("output", exist_ok=True)
    pd.DataFrame(rows).to_csv(EXTRACTED_CSV, index=False)
    print(f"Saved {len(rows)} rows to {EXTRACTED_CSV}")
