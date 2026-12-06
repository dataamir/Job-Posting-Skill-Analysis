# 🔎 Job Posting Scraper & Skill Analysis

![cover](docs/images/cover.png)

An end-to-end Python pipeline that scrapes job listings, **respects `robots.txt`**, cleans messy text with Pandas, and finds the most in-demand roles and skills, including a **skills-by-city** breakdown.

```
robots.txt check → scrape → clean → skill frequency → visualise
```

## ✨ Features
- **Ethical scraping**: checks `robots.txt` with `urllib.robotparser` before every request, honours `Crawl-Delay`, and identifies itself with a custom User-Agent.
- **Extraction**: job title, company, location, posted date, skills (BeautifulSoup + lxml, pagination supported).
- **Text cleaning**: title/case normalisation, city extraction, relative dates (`"3 days ago"` → real date), skill alias mapping (`py`, `Python3` → `Python`; `K8s` → `Kubernetes`), de-duplication.
- **Analysis**: top roles, skill frequency (count and % of postings), city × skill matrix.
- **Visualisation**: bar charts, a skills-by-city heatmap, and top-5 skills per city.

## 📊 Sample output
> The demo runs against a bundled **synthetic** job board, so the numbers illustrate the pipeline and are not real market data.

| Skills by city | Top skills |
|---|---|
| ![heatmap](docs/images/skills_by_city_heatmap.png) | ![skills](docs/images/top_skills.png) |

| Top roles | Top 5 skills per city |
|---|---|
| ![roles](docs/images/top_roles.png) | ![percity](docs/images/top_skills_per_city.png) |

## 🚀 Quick start
```bash
git clone https://github.com/<your-username>/job-posting-skill-analysis.git
cd job-posting-skill-analysis
pip install -r requirements.txt

python make_sample_site.py                       # generate the demo site
cd sample_site && python -m http.server 8000     # terminal 1: serve it
python main.py                                   # terminal 2: run the pipeline
```
Results (CSVs + PNGs) are written to `output/`.

## 🌐 Using it on a real site
```bash
python main.py --url https://example.com/jobs/page1.html
```
1. **Read the site's `robots.txt` and Terms of Service first.** Many large job boards forbid scraping or provide an official API instead. The scraper stops on any URL that `robots.txt` disallows.
2. Update the CSS selectors in `scraper.parse_page()` (`.job-card`, `.job-title`, …) to match the target HTML.
3. Keep the crawl delay and set a descriptive `USER_AGENT`.

## 🗂 Project structure
| File | Purpose |
|---|---|
| `scraper.py` | robots.txt guard, pagination, HTML parsing |
| `cleaning.py` | text cleaning, date parsing, skill normalisation |
| `analysis.py` | frequency analysis and charts |
| `main.py` | runs the full pipeline |
| `make_sample_site.py` | builds a local test site with a `robots.txt` |

## 🔮 Ideas for extension
- Salary extraction and range analysis
- Skill co-occurrence network ("what is learned alongside Python?")
- Trend tracking over time with scheduled runs
- NLP-based skill extraction from free-text descriptions

## 📄 License
MIT
