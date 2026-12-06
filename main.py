"""End-to-end pipeline: robots check -> scrape -> clean -> analyse -> plot."""
import argparse
from pathlib import Path

import analysis
import cleaning
import scraper

ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://localhost:8000/jobs/page1.html")
args = ap.parse_args()

raw = scraper.scrape(args.url)
Path("output").mkdir(exist_ok=True)
raw.to_csv("output/raw_jobs.csv", index=False)

df = cleaning.clean(raw)
df.assign(skills=df["skills"].map("; ".join)).to_csv("output/clean_jobs.csv", index=False)

roles = analysis.top_roles(df)
freq, exploded = analysis.skill_frequency(df)
by_city = analysis.skills_by_city(exploded)

roles.to_csv("output/top_roles.csv", index=False)
freq.to_csv("output/skill_frequency.csv", index=False)
by_city.to_csv("output/skills_by_city.csv")
analysis.plot_all(df, roles, freq, by_city)

print("\nTop roles:\n", roles.head(5).to_string(index=False))
print("\nTop skills:\n", freq.head(10).to_string(index=False))
