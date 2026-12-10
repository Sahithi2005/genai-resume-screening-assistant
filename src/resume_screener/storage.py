import json
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS job_descriptions (id INTEGER PRIMARY KEY, title TEXT, text TEXT);
CREATE TABLE IF NOT EXISTS screenings (
    id INTEGER PRIMARY KEY, candidate_ref TEXT NOT NULL, job_id INTEGER NOT NULL REFERENCES job_descriptions(id),
    score REAL, verdict TEXT, matched TEXT, missing TEXT, summary TEXT, extractor TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""


class Store:
    def __init__(self, path=":memory:"):
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.con = sqlite3.connect(path)
        self.con.executescript(SCHEMA)

    def add_job(self, title, text) -> int:
        cur = self.con.execute("INSERT INTO job_descriptions(title, text) VALUES (?,?)", (title, text))
        self.con.commit()
        return cur.lastrowid

    def save(self, candidate_ref, job_id, s, extractor="lexicon") -> int:
        cur = self.con.execute(
            "INSERT INTO screenings(candidate_ref, job_id, score, verdict, matched, missing, summary, extractor) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (str(candidate_ref), job_id, s.score, s.verdict, json.dumps(s.matched), json.dumps(s.missing), s.summary, extractor))
        self.con.commit()
        return cur.lastrowid

    def top(self, job_id, n=10):
        return self.con.execute(
            "SELECT candidate_ref, score, verdict, summary FROM screenings WHERE job_id=? ORDER BY score DESC LIMIT ?",
            (job_id, n)).fetchall()
