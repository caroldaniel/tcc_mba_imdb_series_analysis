import logging
import requests

from config import TMDB_TOKEN

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

headers = {
    "Authorization": f"Bearer {TMDB_TOKEN}",
    "accept": "application/json"
}


def find_tmdb_by_imdb_id(imdb_id):
    url = f"https://api.themoviedb.org/3/find/{imdb_id}"
    params = {"external_source": "imdb_id"}
    r = requests.get(url, headers=headers, params=params, timeout=30)
    r.raise_for_status()
    return r.json()


def get_tv_details(tmdb_id, language="en-US"):
    url = f"https://api.themoviedb.org/3/tv/{tmdb_id}"
    params = {"language": language}
    r = requests.get(url, headers=headers, params=params, timeout=30)
    r.raise_for_status()
    return r.json()


def extract_enrichment(row):
    imdb_id = row["tconst"]

    try:
        found = find_tmdb_by_imdb_id(imdb_id)
        tv_results = found.get("tv_results", [])

        if not tv_results:
            return {
                "tconst": imdb_id,
                "tmdb_id": None,
                "tmdb_name": None,
                "tmdb_original_language": None,
                "tmdb_spoken_languages": None,
                "tmdb_origin_country": None,
                "tmdb_status_match": "not_found"
            }

        candidate = tv_results[0]
        tmdb_id = candidate.get("id")

        details = get_tv_details(tmdb_id)

        spoken_languages = details.get("spoken_languages", [])
        spoken_codes = [
            x.get("iso_639_1") for x in spoken_languages
            if x.get("iso_639_1")
        ]

        origin_country = details.get("origin_country", [])
        origin_country_str = (
            "|".join(origin_country) if origin_country else None
        )
        spoken_codes_str = (
            "|".join(spoken_codes) if spoken_codes else None
        )

        status = "matched" if len(tv_results) == 1 else "multiple_candidates"
        return {
            "tconst": imdb_id,
            "tmdb_id": tmdb_id,
            "tmdb_name": details.get("name"),
            "tmdb_original_language": details.get("original_language"),
            "tmdb_spoken_languages": spoken_codes_str,
            "tmdb_origin_country": origin_country_str,
            "tmdb_status_match": status
        }

    except Exception:
        return {
            "tconst": imdb_id,
            "tmdb_id": None,
            "tmdb_name": None,
            "tmdb_original_language": None,
            "tmdb_spoken_languages": None,
            "tmdb_origin_country": None,
            "tmdb_status_match": "error"
        }


def safe_extract(row):
    try:
        result = extract_enrichment(row)
        if result is None:
            return {
                "tconst": row["tconst"],
                "tmdb_status_match": "no_result",
                "tmdb_error": None
            }
        result.setdefault("tconst", row["tconst"])
        result.setdefault("tmdb_error", None)
        return result
    except Exception as e:
        return {
            "tconst": row["tconst"],
            "tmdb_status_match": "error",
            "tmdb_error": str(e)
        }
