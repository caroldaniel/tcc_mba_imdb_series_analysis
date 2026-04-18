import ast
import logging
from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path.cwd().parents[0]
UNIVERSE_DIR = BASE_DIR / "data_processed" / "universe"
ANALYTICS_DIR = BASE_DIR / "data_processed" / "analytics"
ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


SERIES_FILE = UNIVERSE_DIR / "01_imdb_series_universe.csv"
EPISODE_FEATURES_FILE = UNIVERSE_DIR / "03_imdb_series_episode_features.csv"
TMDB_FILE = UNIVERSE_DIR / "04_imdb_tmdb_enrichment.csv"

OUTPUT_FILE = ANALYTICS_DIR / "05_series_analysis_base.csv"
DROPPED_NO_EPISODES_FILE = ANALYTICS_DIR / "05_dropped_no_episode_features.csv"
DROPPED_NO_TMDB_MATCH_FILE = ANALYTICS_DIR / "05_dropped_no_tmdb_match.csv"


def parse_genres(value):
    """
    Parses genres stored as Python-list-like strings.
    Example: "['Action', 'Drama']" -> ['Action', 'Drama']
    """
    if pd.isna(value):
        return []

    if isinstance(value, list):
        return value

    value = str(value).strip()

    try:
        parsed = ast.literal_eval(value)
        if isinstance(parsed, list):
            return parsed
    except (ValueError, SyntaxError):
        pass

    if "," in value:
        return [x.strip() for x in value.split(",") if x.strip()]

    return [value] if value else []


logger.info("Loading series universe...")
series = pd.read_csv(
    SERIES_FILE,
    dtype={"tconst": str}
)

logger.info("Loading episode features...")
episode_features = pd.read_csv(
    EPISODE_FEATURES_FILE,
    dtype={"tconst": str}
)

logger.info("Loading TMDb enrichment...")
tmdb = pd.read_csv(
    TMDB_FILE,
    dtype={"tconst": str}
)

logger.info("Series universe rows: %s", len(series))
logger.info("Episode feature rows: %s", len(episode_features))
logger.info("TMDb enrichment rows: %s", len(tmdb))


# ------------------------------------------------------------
# Basic deduplication checks
# ------------------------------------------------------------
if series["tconst"].duplicated().any():
    duplicated = series.loc[series["tconst"].duplicated(), "tconst"].tolist()
    raise ValueError(f"Duplicated tconst in series universe. Examples: {duplicated[:5]}")

if episode_features["tconst"].duplicated().any():
    duplicated = episode_features.loc[episode_features["tconst"].duplicated(), "tconst"].tolist()
    raise ValueError(f"Duplicated tconst in episode features. Examples: {duplicated[:5]}")

if tmdb["tconst"].duplicated().any():
    logger.warning("TMDb enrichment has duplicated tconst values. Keeping the first matched row.")

    tmdb["match_priority"] = np.where(tmdb["tmdb_status_match"].eq("matched"), 1, 0)

    tmdb = (
        tmdb.sort_values(["tconst", "match_priority"], ascending=[True, False])
        .drop_duplicates(subset=["tconst"], keep="first")
        .drop(columns=["match_priority"])
    )


# ------------------------------------------------------------
# Merge 1: series + episode features
# ------------------------------------------------------------
df = series.merge(
    episode_features,
    on="tconst",
    how="left",
    validate="one_to_one",
    indicator="episode_merge_status"
)

no_episode_features = df[df["episode_merge_status"] == "left_only"].copy()

logger.info("Rows without episode features: %s", len(no_episode_features))

if len(no_episode_features) > 0:
    no_episode_features.to_csv(DROPPED_NO_EPISODES_FILE, index=False)
    logger.info("Saved dropped no-episode rows to %s", DROPPED_NO_EPISODES_FILE)

# Drop titles without episode features
df = df[df["episode_merge_status"] == "both"].copy()
df = df.drop(columns=["episode_merge_status"])

logger.info("Rows after dropping titles without episode features: %s", len(df))


# ------------------------------------------------------------
# Merge 2: add TMDb enrichment
# ------------------------------------------------------------
df = df.merge(
    tmdb,
    on="tconst",
    how="left",
    validate="one_to_one",
    indicator="tmdb_merge_status"
)

logger.info("Rows after TMDb merge: %s", len(df))

# If your TMDb enrichment has all rows but some did not match,
# keep only matched rows for the final enriched analysis base.
no_tmdb_match = df[
    (df["tmdb_merge_status"] != "both") |
    (~df["tmdb_status_match"].eq("matched"))
].copy()

logger.info("Rows without valid TMDb match: %s", len(no_tmdb_match))

if len(no_tmdb_match) > 0:
    no_tmdb_match.to_csv(DROPPED_NO_TMDB_MATCH_FILE, index=False)
    logger.info("Saved dropped no-TMDb-match rows to %s", DROPPED_NO_TMDB_MATCH_FILE)

df = df[
    (df["tmdb_merge_status"] == "both") &
    (df["tmdb_status_match"].eq("matched"))
].copy()

df = df.drop(columns=["tmdb_merge_status"])

logger.info("Rows after keeping only matched TMDb rows: %s", len(df))


# ------------------------------------------------------------
# Type corrections
# ------------------------------------------------------------
numeric_cols = [
    "startYear",
    "endYear",
    "is_ongoing",
    "runtimeMinutes",
    "genre_count",
    "numVotes",
    "episode_count",
    "season_count",
    "min_episode_count",
    "max_episode_count",
]
try: 
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
except Exception as e:
    logger.error("Error converting column %s to numeric: %s", col, e)

float_cols = [
    "averageRating",
    "avg_episode_count",
]

try:
    for col in float_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
except Exception as e:
    logger.error("Error converting column %s to float: %s", col, e)

# ------------------------------------------------------------
# Analytical derived columns
# Keep only the truly essential one here: log_numVotes.
# Other analytical groupings can be created in the notebook.
# ------------------------------------------------------------
df["log_numVotes"] = np.log10(df["numVotes"])

# Normalize genre representation
df["genres"] = df["genres"].apply(parse_genres)
df["genre_count"] = df["genres"].apply(len)


# ------------------------------------------------------------
# Final column selection
# ------------------------------------------------------------
final_cols = [
    # identifiers
    "tconst",
    "titleType",
    "primaryTitle",
    "originalTitle",

    # time
    "startYear",
    "endYear",
    "is_ongoing",

    # structure
    "runtimeMinutes",
    "genres",
    "genre_count",

    # reception and engagement
    "averageRating",
    "numVotes",
    "log_numVotes",

    # episode features
    "episode_count",
    "season_count",
    "min_episode_count",
    "max_episode_count",
    "avg_episode_count",

    # TMDb enrichment
    "tmdb_id",
    "tmdb_name",
    "tmdb_original_language",
    "tmdb_spoken_languages",
    "tmdb_origin_country",
    "tmdb_status_match",
]

final_cols = [col for col in final_cols if col in df.columns]
df_final = df[final_cols].copy()


# ------------------------------------------------------------
# Quality checks
# ------------------------------------------------------------
logger.info("Final analysis rows: %s", len(df_final))
logger.info("Final analysis columns: %s", len(df_final.columns))

logger.info("Start year range: %s - %s", df_final["startYear"].min(), df_final["startYear"].max())
logger.info("Average rating missing: %s", df_final["averageRating"].isna().sum())
logger.info("NumVotes missing: %s", df_final["numVotes"].isna().sum())
logger.info("Episode count missing: %s", df_final["episode_count"].isna().sum())
logger.info("TMDb language missing: %s", df_final["tmdb_original_language"].isna().sum())
logger.info("TMDb country missing: %s", df_final["tmdb_origin_country"].isna().sum())

logger.info("Top TMDb original languages:")
logger.info("\n%s", df_final["tmdb_original_language"].value_counts(dropna=False).head(10))

logger.info("Top TMDb origin countries:")
logger.info("\n%s", df_final["tmdb_origin_country"].value_counts(dropna=False).head(10))


# ------------------------------------------------------------
# Save final file
# ------------------------------------------------------------
df_final.to_csv(OUTPUT_FILE, index=False)

logger.info("Saved final analysis base to %s", OUTPUT_FILE)

print(df_final.head())
print(df_final.info())
