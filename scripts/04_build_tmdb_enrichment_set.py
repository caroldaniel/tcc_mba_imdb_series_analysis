import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from src.enrichment import safe_extract

BASE_DIR = Path.cwd().parents[0]
IN_DIR = BASE_DIR / "data_processed" / "universe"
OUT_DIR = BASE_DIR / "data_processed" / "universe"
OUT_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


logger.info("Loading IMDb universe...")
universe = pd.read_csv(
    IN_DIR / "01_imdb_series_with_episode_features.csv",
    dtype={"tconst": str}
)

logger.info("Starting enrichment process on %s series...", len(universe))

results = []
partial_every = 500

with ThreadPoolExecutor(max_workers=10) as executor:
    futures = {
        executor.submit(safe_extract, row)
        for _, row in universe.iterrows()
    }

    for i, future in enumerate(
        tqdm(as_completed(futures), total=len(futures), desc="Processing series"),
        start=1
    ):
        results.append(future.result())

        if i % partial_every == 0:
            partial_df = pd.DataFrame(results)
            partial_df.to_csv(
                OUT_DIR / "02_imdb_tmdb_enrichment_partial.csv",
                index=False
            )
            logger.info("Saved partial enrichment checkpoint at %s rows", i)

enrichment = pd.DataFrame(results)
print(enrichment.head())

# # Merge title info for readability
# df = universe.merge(
#     enrichment,
#     on="tconst",
#     how="left"
# )

output_path = OUT_DIR / "02_imdb_tmdb_enrichment.csv"
enrichment.to_csv(output_path, index=False)

logger.info("Enrichment completed successfully.")
logger.info("Results saved to %s", output_path)
