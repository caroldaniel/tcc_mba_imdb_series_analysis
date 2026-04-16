from pathlib import Path
import pandas as pd
import numpy as np


BASE_DIR = Path.cwd().parents[0]  # ajuste se necessário
RAW_IMDB_DIR = BASE_DIR / "data_raw" / "imdb"
OUT_DIR = BASE_DIR / "data_processed" / "universe"
OUT_DIR.mkdir(parents=True, exist_ok=True)

basics = pd.read_csv(
    RAW_IMDB_DIR / "title.basics.tsv.gz",
    sep="\t",
    na_values="\\N",
    low_memory=False,
    compression="gzip"
)

ratings = pd.read_csv(
    RAW_IMDB_DIR / "title.ratings.tsv.gz",
    sep="\t",
    na_values="\\N",
    low_memory=False,
    compression="gzip"
)

akas = pd.read_csv(
    RAW_IMDB_DIR / "title.akas.tsv.gz",
    sep="\t",
    na_values="\\N",
    low_memory=False,
    compression="gzip"
)

episodes = pd.read_csv(
    RAW_IMDB_DIR / "title.episode.tsv.gz",
    sep="\t",
    na_values="\\N",
    low_memory=False,
    compression="gzip"
)

series = basics[basics["titleType"].isin(["tvSeries", "tvMiniSeries"])].copy()

series["startYear"] = pd.to_numeric(series["startYear"], errors="coerce")
series["endYear"] = pd.to_numeric(series["endYear"], errors="coerce")

series = series[(
    (series["startYear"] >= 2008) & (series["startYear"] <= 2026)
)].copy()

df = series.merge(ratings, on="tconst", how="left")

df["averageRating"] = pd.to_numeric(df["averageRating"], errors="coerce")
df["numVotes"] = pd.to_numeric(df["numVotes"], errors="coerce")

df = df[df["numVotes"] > 1000].copy()

df["log_numVotes"] = np.log10(df["numVotes"])
df["title_age"] = 2026 - df["startYear"]
df["is_ended"] = df["endYear"].notna().astype(int)


def map_genre_group(genres):
    if pd.isna(genres):
        return "Other"

    genres = genres.split(",")

    if "Drama" in genres:
        return "Drama"
    elif "Comedy" in genres:
        return "Comedy"
    elif "Crime" in genres or "Mystery" in genres or "Thriller" in genres:
        return "Crime_Thriller"
    elif "Action" in genres or "Adventure" in genres:
        return "Action_Adventure"
    elif "Sci-Fi" in genres or "Fantasy" in genres:
        return "SciFi_Fantasy"
    elif "Animation" in genres:
        return "Animation"
    elif "Documentary" in genres:
        return "Documentary"
    elif "Romance" in genres:
        return "Romance"
    else:
        return "Other"


df["genre_group"] = df["genres"].apply(map_genre_group)

episode_counts = (
    episodes.groupby("parentTconst")
    .size()
    .reset_index(name="episode_count")
    .rename(columns={"parentTconst": "tconst"})
)

df = df.merge(episode_counts, on="tconst", how="left")
df["episode_count"] = df["episode_count"].fillna(0)
