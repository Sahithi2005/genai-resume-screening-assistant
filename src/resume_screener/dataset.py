"""Kaggle 'Resume Dataset' by snehaanbhawal (2,484 resumes, 24 categories, scraped from livecareer.com).
Download Resume/Resume.csv from https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset
and save it as data/Resume.csv. Columns: ID, Resume_str, Resume_html, Category."""
from pathlib import Path

import pandas as pd

DEFAULT = Path(__file__).resolve().parents[2] / "data" / "Resume.csv"


def load(path=DEFAULT) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Download Resume.csv from Kaggle (snehaanbhawal/resume-dataset) into data/.")
    df = pd.read_csv(path)[["ID", "Resume_str", "Category"]].dropna(subset=["Resume_str"])
    return df.rename(columns={"Resume_str": "text"})
