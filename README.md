# Samiksha

**Samiksha: post-call analytics for voice agents**

I built Samiksha to understand what happens on the calls handled by Sahayak, my Hinglish voice agent that books clinic appointments. Sahayak logs every turn of every call, but nobody reads thousands of transcripts. Samiksha turns each transcript into structured fields (intent, success, failure reason, sentiment and so on), checks itself against my hand labels, and shows the result in a dashboard.

## How it works

```
logs/turns.csv  (or data/sample_calls.csv)
        |
        v
load_calls.py   group turns by call_id -> one transcript per call
        |
        v
extract.py      LLM returns JSON -> I validate every value -> output/extracted.csv
        |
        +---------------------------+
        v                           v
evaluate.py                     app.py (Streamlit)
compare with data/labels.csv    metrics, charts, filters,
-> accuracy, chart, mistakes    transcript next to its fields
```

## Run it

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env          # then paste my Groq key into .env

python make_samples.py          # 25 fake Hinglish calls + blank data/labels.csv
python extract.py               # LLM -> output/extracted.csv
python evaluate.py              # accuracy per field + output/mistakes.csv
python -m streamlit run app.py
```

The model and base URL live in `config.py`. To run fully offline I switch to Ollama (`qwen3:4b`) by changing three lines there.

## Schema

| Field | Allowed values / format |
|---|---|
| intent | book, reschedule, cancel, enquiry, other |
| call_successful | yes, no |
| patient_name | text |
| phone | 10 digits |
| doctor | text, e.g. "Dr. Sharma" |
| date | YYYY-MM-DD |
| time | HH:MM (24-hour) |
| language | hindi, english, hinglish |
| sentiment | positive, neutral, negative |
| failure_mode | none, misheard, wrong_tool, no_confirmation, off_topic, agent_confused, caller_dropped |
| summary | 1-2 lines of English |

Anything not mentioned in the call is null. Any value the model returns that breaks these rules is also turned into null, so a wrong format never reaches the dashboard.

## Results

I scored the extraction against 25 calls that I labelled by hand. `summary` is not scored because free text can't be graded by exact match.

| Field | Accuracy |
|---|---|
| intent | 92% |
| call_successful | 100% |
| patient_name | 100% |
| phone | 100% |
| doctor | 96% |
| date | 84% |
| time | 96% |
| language | 96% |
| sentiment | 84% |
| failure_mode | 96% |

![Accuracy per field](docs/accuracy.png)

Model: `qwen/qwen3.8-27b` on Groq, temperature 0.

Average across the 10 fields: 94.4%. The 14 mistakes in `output/mistakes.csv` fall into four groups:

- **Dates (4):** weekday words like "Monday" and "Friday" are ambiguous, and the model sometimes guessed a date or left it empty.
- **Sentiment (4):** the model said "positive" where I said "neutral". The two labels are close, so some of this is my labelling.
- **Intent (2):** off-topic questions (a vaccine price, a prescription) were labelled "enquiry" by the model and "other" by me.
- **One each:** a doctor name spelt differently (Iyer vs Ayyar), a missing time, language on an English-speaking caller, and a failure mode.

## Limitations

- Only 25 sample calls, and I wrote them myself, so real Sahayak calls will be harder.
- I labelled the data myself, so a label can be wrong or a judgement call (for example, whether an unconfirmed booking counts as successful).
- Relative dates like "kal" or "Friday" depend on a call date that I fixed in `extract.py`. With real logs I need the real call timestamp.
- Exact-match scoring is strict: "Dr. Sharma" and "Sharma" count as different.
- The model reads text only, so it cannot hear tone. Sentiment comes from the words alone.
- I run one call at a time with no batching, which is fine for 25 calls but slow for thousands.

## Next steps

- Run on real Sahayak logs and re-label a fresh set.
- Pass the real call timestamp into the prompt.
- Compare models (a local Ollama model against Groq) on the same labels.
- Make the checks for names and doctors more forgiving.
- Add a trend view so I can see whether a prompt change in Sahayak reduces a failure mode over time.
