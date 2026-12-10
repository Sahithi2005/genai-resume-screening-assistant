"""Skill extraction: a deterministic lexicon baseline plus an optional LLM extractor whose output is
validated against the resume text (a skill the LLM 'finds' but that is not in the text is dropped)."""
import json
import os
import re
import urllib.request

LEXICON = {
    "python": ["python"], "sql": ["sql", "mysql", "postgresql", "postgres", "sqlite"], "java": ["java"],
    "javascript": ["javascript", "js", "node.js", "nodejs"], "c++": ["c++"], "r": ["r programming", "rstudio"],
    "machine learning": ["machine learning", "ml"], "deep learning": ["deep learning", "neural network", "neural networks"],
    "nlp": ["nlp", "natural language processing"], "tensorflow": ["tensorflow"], "pytorch": ["pytorch"],
    "scikit-learn": ["scikit-learn", "sklearn"], "pandas": ["pandas"], "numpy": ["numpy"],
    "power bi": ["power bi", "powerbi"], "tableau": ["tableau"], "excel": ["excel", "microsoft excel"],
    "aws": ["aws", "amazon web services"], "azure": ["azure"], "gcp": ["gcp", "google cloud"],
    "docker": ["docker"], "kubernetes": ["kubernetes", "k8s"], "git": ["git", "github"],
    "html": ["html"], "css": ["css"], "react": ["react", "react.js"], "django": ["django"], "flask": ["flask"],
    "fastapi": ["fastapi"], "rest api": ["rest api", "rest apis", "restful"], "etl": ["etl"],
    "data analysis": ["data analysis", "data analytics"], "statistics": ["statistics", "statistical analysis"],
    "project management": ["project management"], "agile": ["agile", "scrum"], "leadership": ["leadership"],
    "communication": ["communication", "communication skills"], "accounting": ["accounting"],
    "financial analysis": ["financial analysis"], "budgeting": ["budgeting", "budget management"],
    "recruiting": ["recruiting", "recruitment", "talent acquisition"], "payroll": ["payroll"],
    "customer service": ["customer service", "customer support"], "sales": ["sales"],
    "marketing": ["marketing", "digital marketing"], "seo": ["seo"], "autocad": ["autocad"],
    "matlab": ["matlab"], "teaching": ["teaching", "lesson planning"], "nursing": ["nursing", "patient care"],
    "inventory management": ["inventory management"], "supply chain": ["supply chain"],
    "quality assurance": ["quality assurance", "qa"], "linux": ["linux"], "security": ["cybersecurity", "information security"],
}
_PATTERNS = {canon: [re.compile(r"(?<![\w+#.])" + re.escape(a) + r"(?![\w+#])", re.I) for a in aliases]
             for canon, aliases in LEXICON.items()}


def extract_skills(text: str) -> set:
    return {canon for canon, pats in _PATTERNS.items() if any(p.search(text) for p in pats)}


def validate_llm_skills(candidates, text: str) -> set:
    """Keep only skills literally supported by the resume text (guards against hallucinated skills)."""
    low = text.lower()
    keep = set()
    for c in candidates:
        c = c.strip().lower()
        canon = next((k for k, aliases in LEXICON.items() if c == k or c in aliases), None)
        if canon and canon in extract_skills(text):
            keep.add(canon)
        elif c and c not in LEXICON and re.search(r"(?<!\w)" + re.escape(c) + r"(?!\w)", low):
            keep.add(c)
    return keep


def llm_extract_skills(text: str, api_key=None, model=None, transport=None):
    """Ask Claude for skills as JSON; returns a validated set or None if unavailable."""
    api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    prompt = ("Extract the professional skills explicitly mentioned in this resume. "
              'Respond with ONLY a JSON array of lowercase strings.\n\nRESUME:\n' + text[:12000])
    body = json.dumps({"model": model or os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5"), "max_tokens": 500,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    try:
        if transport:
            data = transport(body, headers)
        else:
            req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=40) as r:
                data = json.loads(r.read().decode())
        raw = "".join(b.get("text", "") for b in data["content"] if b.get("type") == "text")
        arr = json.loads(raw[raw.index("["): raw.rindex("]") + 1])
        return validate_llm_skills([s for s in arr if isinstance(s, str)], text)
    except Exception:
        return None
