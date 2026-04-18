import pandas as pd

from pathlib import Path

def load_tsv(path: Path, dtype: dict | None = None) -> pd.DataFrame:
    return pd.read_csv(
        path,
        sep="\t",
        na_values="\\N",
        low_memory=False,
        dtype=dtype
    )

