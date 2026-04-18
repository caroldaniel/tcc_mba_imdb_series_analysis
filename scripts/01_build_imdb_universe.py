import logging
from pathlib import Path

import numpy as np
import pandas as pd

from src.utils import load_tsv

BASE_DIR = Path.cwd().parents[0]
RAW_IMDB_DIR = BASE_DIR / "data_raw" / "imdb"
OUT_DIR = BASE_DIR / "data_processed" / "universe"
OUT_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# -------------------------------------------------------------------
# Build series universe
# -------------------------------------------------------------------
# Goal:
# - Start with all TV series in IMDb
# - Filter to non-adult, startYear 2008-2026
# - Filter to series with >1000 votes (to ensure some level of popularity)
# - Add column on whether series is ongoing (no endYear)
# - Transform genres column to list and count genres
# -------------------------------------------------------------------

logger.info("Loading IMDb basics and ratings...")
basics = load_tsv(
    RAW_IMDB_DIR / "title.basics.tsv",
    dtype={"tconst": str}
)

ratings = load_tsv(
    RAW_IMDB_DIR / "title.ratings.tsv",
    dtype={"tconst": str}
)


# -------------------------------------------------------------------
# Prepare basics series dataframe
# -------------------------------------------------------------------
series = basics[
    basics["titleType"].isin(["tvSeries", "tvMiniSeries"])
].copy()

series["startYear"] = pd.to_numeric(series["startYear"], errors="coerce").astype("Int64")
series["endYear"] = pd.to_numeric(series["endYear"], errors="coerce").astype("Int64")
series["runtimeMinutes"] = pd.to_numeric(series["runtimeMinutes"], errors="coerce")
series["isAdult"] = pd.to_numeric(series["isAdult"], errors="coerce")

series = series[
    (series["isAdult"] == 0) &
    (series["startYear"].between(2008, 2026, inclusive="both"))
].copy()

series = series.merge(ratings, on="tconst", how="left")

series["averageRating"] = pd.to_numeric(series["averageRating"], errors="coerce")
series["numVotes"] = pd.to_numeric(series["numVotes"], errors="coerce")

series = series[series["numVotes"].fillna(0) > 1000].copy()

series["is_ongoing"] = np.where(series["endYear"].isna(), 1, 0)

series["genres"] = series["genres"].fillna("").apply(
    lambda x: x.split(",") if x else []
)
series["genre_count"] = series["genres"].apply(len)

cols = [
    "tconst",
    "titleType",
    "primaryTitle",
    "originalTitle",
    "startYear",
    "endYear",
    "is_ongoing",
    "runtimeMinutes",
    "genres",
    "genre_count",
    "averageRating",
    "numVotes",
]

series = series[cols].copy()

# -------------------------------------------------------------------
# Save universe
# -------------------------------------------------------------------

output_path = OUT_DIR / "01_imdb_series_universe.csv"
series.to_csv(output_path, index=False)

logger.info("Saved series universe to %s", output_path)
logger.info("Final universe rows: %s", len(series))
