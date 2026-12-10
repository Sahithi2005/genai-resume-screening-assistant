# Data

**Dataset:** Resume Dataset (snehaanbhawal), 2,484 resumes across 24 job categories.
**Source:** https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset

Not bundled in this repo: download it and save `Resume/Resume.csv` here as `data/Resume.csv`.

```bash
pip install kaggle   # needs ~/.kaggle/kaggle.json (Kaggle > Settings > API > Create New Token)
kaggle datasets download -d snehaanbhawal/resume-dataset -p data --unzip
cp data/Resume/Resume.csv data/Resume.csv
```
