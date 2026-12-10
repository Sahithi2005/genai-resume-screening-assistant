# GenAI Resume Screening Assistant

Extracts skills from resumes, compares them with a job description, and reports a match score, matched skills and
**skill gaps**. Results are stored in SQLite so candidates can be ranked per job.

## Design
- **Skill extraction:** a deterministic lexicon (word-boundary regexes, so `java` != `javascript`, `r` != "research")
  and an *optional* Claude extractor (`--llm`, needs `ANTHROPIC_API_KEY`). LLM output is **validated against the resume
  text** - a skill the model claims but the resume doesn't contain is dropped.
- **Scoring:** `0.7 x skill coverage + 0.3 x TF-IDF cosine similarity` (falls back to text similarity if the JD names no
  known skills). Verdicts: Strong >= 0.65, Partial >= 0.35, else Weak.
- **Storage:** `job_descriptions` and `screenings` tables in SQLite.

## Get the data
Kaggle *Resume Dataset* (2,484 resumes, 24 categories): <https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset>.
Save `Resume/Resume.csv` as `data/Resume.csv`.

## Run
```bash
pip install -r requirements.txt
export PYTHONPATH=src
python -m resume_screener.cli one   --resume my_resume.txt --jd job.txt
python -m resume_screener.cli batch --category INFORMATION-TECHNOLOGY --jd job.txt --top 10 [--llm]
python -m unittest discover -s tests -v
```

## Limits (be honest in interviews)
This is a screening *aid*, not a hiring decision-maker. No agreement metric (e.g. "71% matching agreement") is
claimed here: measuring one needs human-labelled pairs, which this repo does not include.

## Dataset
Source, size and download steps: [`data/README.md`](data/README.md).
