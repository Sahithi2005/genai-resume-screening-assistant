"""Compare a resume with a job description: skill coverage + text similarity -> score, gaps, summary."""
from dataclasses import dataclass, field

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from resume_screener.skills import extract_skills

W_SKILLS, W_TEXT = 0.7, 0.3


@dataclass
class Screening:
    score: float
    skill_coverage: float
    text_similarity: float
    matched: list = field(default_factory=list)
    missing: list = field(default_factory=list)
    extra: list = field(default_factory=list)
    summary: str = ""
    verdict: str = ""


def text_similarity(a: str, b: str) -> float:
    if not a.strip() or not b.strip():
        return 0.0
    v = TfidfVectorizer(stop_words="english").fit([a, b])
    return float(cosine_similarity(v.transform([a]), v.transform([b]))[0, 0])


def verdict_for(score: float) -> str:
    return "Strong match" if score >= 0.65 else "Partial match" if score >= 0.35 else "Weak match"


def screen(resume_text: str, jd_text: str, resume_skills=None) -> Screening:
    r_sk = set(resume_skills) if resume_skills is not None else extract_skills(resume_text)
    j_sk = extract_skills(jd_text)
    matched, missing, extra = sorted(r_sk & j_sk), sorted(j_sk - r_sk), sorted(r_sk - j_sk)
    cov = len(matched) / len(j_sk) if j_sk else 0.0
    sim = text_similarity(resume_text, jd_text)
    # if the JD names no recognisable skills, fall back to text similarity alone
    score = W_SKILLS * cov + W_TEXT * sim if j_sk else sim
    parts = [f"Matches {len(matched)} of {len(j_sk)} required skills" + (f" ({', '.join(matched)})." if matched else ".")]
    if missing:
        parts.append(f"Skill gaps: {', '.join(missing)}.")
    return Screening(round(score, 4), round(cov, 4), round(sim, 4), matched, missing, extra, " ".join(parts), verdict_for(score))
