"""Frequency analysis and visualisation."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

OUT = Path("output")


def top_roles(df, n=10):
    return df["role"].value_counts().head(n).rename_axis("role").reset_index(name="postings")


def skill_frequency(df):
    exploded = df.explode("skills").rename(columns={"skills": "skill"}).reset_index(drop=True)
    freq = exploded["skill"].value_counts().rename_axis("skill").reset_index(name="mentions")
    freq["pct_of_postings"] = (freq["mentions"] / len(df) * 100).round(1)
    return freq, exploded


def skills_by_city(exploded):
    return pd.crosstab(exploded["skill"], exploded["city"])


def plot_all(df, roles, freq, by_city, top_n=10):
    OUT.mkdir(exist_ok=True)
    sns.set_theme(style="whitegrid")

    # 1. Top roles
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=roles, y="role", x="postings", color="#4C72B0", ax=ax)
    ax.set_title("Most In-Demand Roles")
    fig.tight_layout(); fig.savefig(OUT / "top_roles.png", dpi=150); plt.close(fig)

    # 2. Top skills overall
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=freq.head(top_n + 5), y="skill", x="mentions", color="#55A868", ax=ax)
    ax.set_title("Most In-Demand Skills (all cities)")
    fig.tight_layout(); fig.savefig(OUT / "top_skills.png", dpi=150); plt.close(fig)

    # 3. BONUS: skills by city (heatmap)
    top_skills = freq.head(top_n + 5)["skill"]
    sub = by_city.loc[top_skills]
    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(sub, annot=True, fmt="d", cmap="YlGnBu", cbar_kws={"label": "mentions"}, ax=ax)
    ax.set_title("Skill Demand by City"); ax.set_xlabel(""); ax.set_ylabel("")
    fig.tight_layout(); fig.savefig(OUT / "skills_by_city_heatmap.png", dpi=150); plt.close(fig)

    # 4. BONUS: top-5 skills per city (small multiples)
    cities = by_city.columns
    fig, axes = plt.subplots(1, len(cities), figsize=(4 * len(cities), 4.5), sharex=True)
    for ax, city in zip(axes, cities):
        by_city[city].nlargest(5).sort_values().plot.barh(ax=ax, color="#C44E52")
        ax.set_title(city); ax.set_ylabel("")
    fig.suptitle("Top 5 Skills per City", y=1.02)
    fig.tight_layout(); fig.savefig(OUT / "top_skills_per_city.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
