"""Generate a small static job board (with robots.txt) for safe local testing."""
import random
from pathlib import Path

random.seed(7)
ROOT = Path("sample_site")
(ROOT / "jobs").mkdir(parents=True, exist_ok=True)
(ROOT / "private").mkdir(exist_ok=True)

TITLES = ["Data Analyst", "Senior Data Analyst", "Data Scientist", "Machine Learning Engineer",
          "Backend Developer", "Frontend Developer", "DevOps Engineer", "Business Analyst",
          "Data Engineer", "Full Stack Developer"]
COMPANIES = ["Acme Corp", "Globex", "Initech", "Umbrella Tech", "Hooli", "Stark Systems",
             "Wayne Digital", "Soylent Data", "Cyberdyne", "Tyrell Labs"]
CITIES = ["Hyderabad, Telangana", "Bengaluru, Karnataka", "Pune, Maharashtra",
          "Mumbai, Maharashtra", "Chennai, Tamil Nadu"]
# Deliberately messy skill spellings to exercise the cleaning step
SKILLS = {
    "Data Analyst": ["SQL", "Excel", "Power BI", "Tableau", "Python", "Statistics"],
    "Data Scientist": ["Python", "py", "Machine Learning", "ML", "SQL", "Statistics", "TensorFlow"],
    "Machine Learning Engineer": ["Python3", "PyTorch", "TensorFlow", "Docker", "AWS", "ML"],
    "Backend Developer": ["Java", "Python", "PostgreSQL", "Postgres", "Docker", "REST APIs", "AWS"],
    "Frontend Developer": ["JavaScript", "JS", "React", "ReactJS", "HTML", "CSS", "TypeScript"],
    "DevOps Engineer": ["Docker", "Kubernetes", "K8s", "AWS", "Terraform", "Linux", "CI/CD"],
    "Business Analyst": ["Excel", "SQL", "Power BI", "Tableau", "Communication"],
    "Data Engineer": ["Python", "SQL", "Spark", "PySpark", "AWS", "Airflow", "Kafka"],
    "Full Stack Developer": ["JavaScript", "React", "Node.js", "NodeJS", "SQL", "Docker", "AWS"],
}
SKILLS["Senior Data Analyst"] = SKILLS["Data Analyst"]
POSTED = ["Today", "Just posted", "1 day ago", "3 days ago", "5 days ago",
          "2 weeks ago", "1 month ago", "2024-11-02", "30+ days ago"]

def card(i):
    t = random.choice(TITLES)
    pool = SKILLS[t]
    sk = random.sample(pool, k=min(len(pool), random.randint(3, 5)))
    sep = random.choice([", ", " | ", "; "])
    return f"""
  <div class="job-card" id="job-{i}">
    <h2 class="job-title">  {t.upper() if random.random() < .15 else t}  </h2>
    <span class="company">{random.choice(COMPANIES)}</span>
    <span class="location">{random.choice(CITIES)}</span>
    <span class="posted">{random.choice(POSTED)}</span>
    <p class="skills">{sep.join(sk)}</p>
  </div>"""

PAGES, PER = 5, 12
for p in range(1, PAGES + 1):
    cards = "".join(card((p - 1) * PER + k) for k in range(PER))
    nxt = f'<a rel="next" href="/jobs/page{p+1}.html">Next</a>' if p < PAGES else ""
    (ROOT / "jobs" / f"page{p}.html").write_text(
        f"<html><head><title>Jobs p{p}</title></head><body>{cards}\n{nxt}</body></html>")

(ROOT / "private" / "applicants.html").write_text("<html><body>PRIVATE - must not be scraped</body></html>")
(ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /private/\nAllow: /jobs/\nCrawl-delay: 1\n")
print("Sample site written to", ROOT)
