"""
Screen one resume file:      python -m resume_screener.cli one --resume r.txt --jd jd.txt
Rank a Kaggle category:      python -m resume_screener.cli batch --category "INFORMATION-TECHNOLOGY" --jd jd.txt --top 10
Add --llm to also use Claude for skill extraction (needs ANTHROPIC_API_KEY; output validated against the text).
"""
import argparse
from pathlib import Path

from resume_screener import dataset, matcher, skills
from resume_screener.storage import Store


def get_skills(text, use_llm):
    if use_llm:
        llm = skills.llm_extract_skills(text)
        if llm is not None:
            return llm | skills.extract_skills(text), "lexicon+llm"
    return skills.extract_skills(text), "lexicon"


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("one", "batch"):
        p = sub.add_parser(name)
        p.add_argument("--jd", required=True); p.add_argument("--db", default="screenings.db"); p.add_argument("--llm", action="store_true")
        if name == "one":
            p.add_argument("--resume", required=True)
        else:
            p.add_argument("--category"); p.add_argument("--csv", default=str(dataset.DEFAULT)); p.add_argument("--top", type=int, default=10)
            p.add_argument("--limit", type=int, default=200)
    a = ap.parse_args(argv)
    jd = Path(a.jd).read_text()
    store = Store(a.db)
    job = store.add_job(Path(a.jd).stem, jd)

    if a.cmd == "one":
        text = Path(a.resume).read_text()
        sk, how = get_skills(text, a.llm)
        s = matcher.screen(text, jd, sk); store.save(a.resume, job, s, how)
        print(f"{s.verdict}  score={s.score:.2f}\n{s.summary}")
        return
    df = dataset.load(a.csv)
    if a.category:
        df = df[df.Category.str.upper() == a.category.upper()]
    for _, row in df.head(a.limit).iterrows():
        sk, how = get_skills(row.text, a.llm)
        store.save(f"{row.Category}/{row.ID}", job, matcher.screen(row.text, jd, sk), how)
    for ref, score, verdict, summary in store.top(job, a.top):
        print(f"{score:.2f}  {verdict:13s} {ref}\n      {summary}")


if __name__ == "__main__":
    main()
