import logging
from pathlib import Path

import pandas as pd

BASE_DIR = Path.cwd().parents[0]
OUT_DIR = BASE_DIR / "data_processed" / "universe"
OUT_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# -------------------------------------------------------------------
# Build episode features
# -------------------------------------------------------------------
# Goal:
# - Start with episode list for universe from previous step
# - Build features on total episode count, season counts, and episode counts per season
# -------------------------------------------------------------------

logger.info("Loading episode list...")
episodes = pd.read_csv(
    OUT_DIR / "02_imdb_episode_list_for_universe.csv",
    dtype={
        "episode_tconst": str,
        "series_tconst": str
    }
)

# -------------------------------------------------------------------
# Prepare episode features
# -------------------------------------------------------------------

episodes["seasonNumber"] = pd.to_numeric(
    episodes["seasonNumber"],
    errors="coerce"
)

episodes["episodeNumber"] = pd.to_numeric(
    episodes["episodeNumber"],
    errors="coerce"
)

logger.info("Building total episode counts...")

episode_totals = (
    episodes
    .groupby("series_tconst")
    .agg(
        episode_count=("episode_tconst", "nunique")
    )
    .reset_index()
    .rename(columns={"series_tconst": "tconst"})
)

logger.info("Building season-level features...")

episodes_with_season = episodes.dropna(subset=["seasonNumber"]).copy()

episodes_per_season = (
    episodes_with_season
    .groupby(["series_tconst", "seasonNumber"])
    .agg(
        episodes_in_season=("episode_tconst", "nunique")
    )
    .reset_index()
)

season_features = (
    episodes_per_season
    .groupby("series_tconst")
    .agg(
        season_count=("seasonNumber", "nunique"),
        min_episode_count=("episodes_in_season", "min"),
        max_episode_count=("episodes_in_season", "max"),
        avg_episode_count=("episodes_in_season", "mean"),
    )
    .reset_index()
    .rename(columns={"series_tconst": "tconst"})
)

episode_features = episode_totals.merge(
    season_features,
    on="tconst",
    how="left"
)

episode_features["avg_episode_count"] = episode_features["avg_episode_count"].round(2)

fill_zero_cols = [
    "season_count",
    "min_episode_count",
    "max_episode_count",
    "avg_episode_count",
]

for col in fill_zero_cols:
    episode_features[col] = episode_features[col].fillna(0)

int_cols = [
    "episode_count",
    "season_count",
    "min_episode_count",
    "max_episode_count",
]

for col in int_cols:
    episode_features[col] = episode_features[col].astype(int)

output_path = OUT_DIR / "03_imdb_series_episode_features.csv"
episode_features.to_csv(output_path, index=False)

logger.info("Saved episode features to %s", output_path)
logger.info("Episode features rows: %s", len(episode_features))
