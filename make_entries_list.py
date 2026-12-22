"""This script requires https://github.com/EurovisionAPI/dataset repo to be cloned on your machine!"""

from collections import OrderedDict
import json
from pathlib import Path

# esc-dataset lives one folder above this project
PROJECT_DIR = Path(__file__).resolve().parent
DATASET_DIR = PROJECT_DIR.parent / "esc-dataset"
DATA_DIR = DATASET_DIR / "data"
SENIOR_DIR = DATA_DIR / "senior"
COUNTRIES_FILE = DATA_DIR / "countries.json"
OUTPUT_FILE = PROJECT_DIR / "json_results/entries_list.json"

# toggles for namings of certain countries
BELARUS_LOWERCASE = False
MACEDONIA_SHORT = True
RUSSIA_LOWERCASE = False

# extra settings
MAKE_SIMPLE_LIST = False


def load_countries(path: Path) -> dict[str, str]:
    """Load the country code -> country name mapping."""
    with path.open(encoding="utf-8") as f:
        raw = json.load(f)

    mapping: dict[str, str] = {}

    for code, value in raw.items():
        mapping[code] = value

    # country names overrides
    if MACEDONIA_SHORT:
        mapping["MK"] = "Macedonia"

    if RUSSIA_LOWERCASE:
        mapping["RU"] = "Russia"

    if BELARUS_LOWERCASE:
        mapping["BY"] = "Belarus"

    return mapping


def get_entry_details_dict(entry_data: dict) -> dict[str, str | None] | str:
    if MAKE_SIMPLE_LIST:
        return f"{entry_data.get("artist")} — {entry_data.get("song")}"

    youtube_links = entry_data.get("videoUrls")

    youtube_link = None

    if youtube_links:
        raw_link = youtube_links[0]
        video_id = raw_link.split("/")[-1]

        youtube_link = f"youtu.be/watch?v={video_id}"

    return {
        "full_title": f"{entry_data.get("artist")} — {entry_data.get("song")}",
        # "year": entry_data.get("year"),  # TODO: do we need this?
        # "country": entry_data.get("country"),  # TODO: do we need this?
        "artist": entry_data.get("artist"),
        "song": entry_data.get("song"),
        "youtube_link": youtube_link,
    }


def main() -> None:
    countries = load_countries(COUNTRIES_FILE)
    result_raw: dict[str, dict[str, str | None] | str] = {}

    # data/senior/<year>/contestants/<subfolder>/contestant.json
    for year_dir in sorted(p for p in SENIOR_DIR.iterdir() if p.is_dir()):

        if not year_dir.is_dir():
            continue

        year = year_dir.name

        contestants_dir = year_dir / "contestants"

        for contestants_sub in sorted(p for p in contestants_dir.iterdir() if p.is_dir()):
            contestant_file = contestants_sub / "contestant.json"

            if not contestant_file.is_file():
                continue

            with contestant_file.open(encoding="utf-8") as f:
                data = json.load(f)

            code = data.get("country")
            # artist = data.get("artist")
            # song = data.get("song")

            country_name = countries.get(code)

            if country_name is None:
                print(f"Warning: unknown country code '{code}' in {contestant_file}")
                country_name = code

            # special handling of 1956 entries
            if year == "1956":
                if f"{year} {country_name} 1" not in result_raw:
                    result_raw[f"{year} {country_name} 1"] = get_entry_details_dict(data)
                else:
                    result_raw[f"{year} {country_name} 2"] = get_entry_details_dict(data)

                continue

            result_raw[f"{year} {country_name}"] = get_entry_details_dict(data)

    # Sort by year, then country name
    result = OrderedDict(sorted(result_raw.items(), key=lambda item: item[0]))

    with OUTPUT_FILE.open("w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"Wrote {len(result)} entries to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
