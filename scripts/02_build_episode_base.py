import logging
from pathlib import Path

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
# Build episode list for universe
# -------------------------------------------------------------------
# Goal:
# - Start with series universe from previous step
# - Load IMDb episode file and filter to episodes from series in universe
# - Save episode list for use in enrichment step
# -------------------------------------------------------------------

logger.info("Loading selected series universe...")
series = pd.read_csv(
    OUT_DIR / "01_imdb_series_universe.csv",
    dtype={"tconst": str}
)

logger.info("Loading IMDb episode file...")
episodes = load_tsv(
    RAW_IMDB_DIR / "title.episode.tsv",
    dtype={
        "tconst": str,
        "parentTconst": str
    }
)

# -------------------------------------------------------------------
# Prepare episode list for universe
# -------------------------------------------------------------------

episodes["seasonNumber"] = pd.to_numeric(
    episodes["seasonNumber"],
    errors="coerce"
)

episodes["episodeNumber"] = pd.to_numeric(
    episodes["episodeNumber"],
    errors="coerce"
)

logger.info("Filtering episodes to selected universe...")

episode_list = episodes[
    episodes["parentTconst"].isin(series["tconst"])
].copy()

episode_list = episode_list.rename(
    columns={
        "tconst": "episode_tconst",
        "parentTconst": "series_tconst"
    }
)

episode_list = episode_list[
    [
        "episode_tconst",
        "series_tconst",
        "seasonNumber",
        "episodeNumber",
    ]
].copy()

episode_list = episode_list.dropna(subset=["seasonNumber", "episodeNumber"])
episode_list["seasonNumber"] = episode_list["seasonNumber"].astype(int)
episode_list["episodeNumber"] = episode_list["episodeNumber"].astype(int)

# -------------------------------------------------------------------
# Save list of episodes for universe
# -------------------------------------------------------------------

output_path = OUT_DIR / "02_imdb_episode_list_for_universe.csv"
episode_list.to_csv(output_path, index=False)

logger.info("Saved episode list to %s", output_path)
logger.info("Episode rows: %s", len(episode_list))
logger.info("Series with at least one episode: %s", episode_list["series_tconst"].nunique())
