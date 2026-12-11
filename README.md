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

| Field | First run | After prompt fix |
|---|---|---|
| intent | 92% | 96% |
| call_successful | 100% | 100% |
| patient_name | 100% | 100% |
| phone | 100% | 100% |
| doctor | 96% | 96% |
| date | 84% | 96% |
| time | 96% | 100% |
| language | 96% | 96% |
| sentiment | 84% | 80% |
| failure_mode | 96% | 100% |

![Accuracy per field](docs/accuracy.png)

Model: `qwen/qwen3.8-27b` on Groq, temperature 0.

Average across the 10 fields: 94.4% on the first run, 96.4% after the prompt fix.

**What I changed and why.** The first run's weakest fields were date and sentiment (84% each). Dates were wrong because the model guessed a date when the caller only asked about timings, and misread weekday names and evening times. I added explicit prompt rules: never guess a date or time, resolve weekdays from the call date, and read "4 baje shaam" as 16:00. Date rose to 96% and time to 100%.

**What got worse.** I also made "positive" sentiment stricter, and that overcorrected: the model now says "neutral" on 4 calls I labelled "positive", so sentiment fell from 84% to 80%. I stopped there.

**Caveat.** I tuned the prompt on the same 25 calls I score on, so the gain is real on this set but not proof of generalisation. A fresh set of labelled calls is the next test.

The 9 remaining mistakes are in `output/mistakes.csv`: 4 sentiment, and one each for intent (an off-topic call called "enquiry"), doctor (Iyer spelt "Ayyar"), date (a weekday), and language.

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
