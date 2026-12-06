"""Text cleaning for scraped job data."""
import re
from datetime import date, timedelta

import pandas as pd

# Map messy spellings -> canonical skill names
SKILL_ALIASES = {
    "py": "Python", "python3": "Python", "python": "Python",
    "ml": "Machine Learning", "machine learning": "Machine Learning",
    "js": "JavaScript", "javascript": "JavaScript",
    "reactjs": "React", "react": "React",
    "nodejs": "Node.js", "node.js": "Node.js",
    "postgres": "PostgreSQL", "postgresql": "PostgreSQL",
    "k8s": "Kubernetes", "kubernetes": "Kubernetes",
    "pyspark": "Spark", "spark": "Spark",
    "sql": "SQL", "aws": "AWS", "ci/cd": "CI/CD", "html": "HTML", "css": "CSS",
    "tensorflow": "TensorFlow", "pytorch": "PyTorch", "typescript": "TypeScript",
    "power bi": "Power BI", "powerbi": "Power BI", "rest apis": "REST APIs",
}


def clean_title(t: str) -> str:
    t = re.sub(r"\s+", " ", str(t)).strip().title()
    return t


def extract_city(loc: str) -> str:
    return re.sub(r"\s+", " ", str(loc).split(",")[0]).strip().title()


def parse_posted(text: str, today: date | None = None):
    today = today or date.today()
    s = str(text).lower().strip()
    if s in ("today", "just posted"):
        return today
    if m := re.match(r"(\d+)\+?\s*day", s):
        return today - timedelta(days=int(m[1]))
    if m := re.match(r"(\d+)\+?\s*week", s):
        return today - timedelta(weeks=int(m[1]))
    if m := re.match(r"(\d+)\+?\s*month", s):
        return today - timedelta(days=30 * int(m[1]))
    try:
        return pd.to_datetime(s).date()
    except Exception:
        return pd.NaT


def clean_skills(raw: str) -> list[str]:
    tokens = re.split(r"[,;|]", str(raw))  # "/" kept so CI/CD survives
    out = []
    for tok in tokens:
        key = re.sub(r"\s+", " ", tok).strip().lower()
        if not key:
            continue
        canon = SKILL_ALIASES.get(key, key.title() if key.islower() else tok.strip())
        if canon not in out:  # dedupe within a posting
            out.append(canon)
    return out


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["title"] = df["title"].map(clean_title)
    df["role"] = df["title"].str.replace(r"^Senior\s+", "", regex=True)  # group seniority
    df["company"] = df["company"].str.strip()
    df["city"] = df["location"].map(extract_city)
    df["posted_date"] = df["posted"].map(parse_posted)
    df["skills"] = df["skills"].map(clean_skills)
    before = len(df)
    df = df.dropna(subset=["title", "city"]).drop_duplicates(
        subset=["title", "company", "city", "posted_date"])
    print(f"[clean] {before} -> {len(df)} rows after dedupe/dropna")
    return df.reset_index(drop=True)
