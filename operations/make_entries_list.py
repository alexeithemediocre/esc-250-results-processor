"""This script requires https://github.com/EurovisionAPI/dataset repo to be cloned on your machine!"""

import json
from collections import OrderedDict
from pathlib import Path

from core.logger import get_logger
from core.settings import settings

# esc-dataset must be one folder above this project
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_DIR.parent / settings.esc_dataset_folder_name
DATA_DIR = DATASET_DIR / "data"
SENIOR_DIR = DATA_DIR / "senior"
COUNTRIES_FILE = DATA_DIR / "countries.json"
OUTPUT_FILE = PROJECT_DIR / "json_results/entries_list.json"

logger = get_logger("EntriesListGenerator")


class EntriesListGenerator:
    """Class for generating a list of entries with details, pulled from https://github.com/EurovisionAPI/dataset dataset."""

    @staticmethod
    def load_countries(path: Path) -> dict[str, str]:
        """Load the country code -> country name mapping."""
        with path.open(encoding="utf-8") as f:
            raw = json.load(f)

        mapping: dict[str, str] = {}

        for code, value in raw.items():
            mapping[code] = value

        # country names overrides
        if settings.country.is_macedonia_short:
            mapping["MK"] = "Macedonia"

        if settings.country.is_russia_lowercase:
            mapping["RU"] = "russia"

        if settings.country.is_belarus_lowercase:
            mapping["BY"] = "belarus"

        return mapping

    @staticmethod
    def get_entry_details_dict(
        entry_data: dict, country_name: str, year: str
    ) -> dict[str, str | None] | str:
        if settings.make_simple_entries_list:
            return f"{entry_data.get('artist')} — {entry_data.get('song')}"

        youtube_links = entry_data.get("videoUrls")

        youtube_link = None

        if youtube_links:
            raw_link = youtube_links[0]
            video_id = raw_link.split("/")[-1]

            youtube_link = f"https://youtu.be/{video_id}"

        return {
            "full_title": f"{entry_data.get('artist')} — {entry_data.get('song')}",
            "country_code": entry_data.get("country", "").lower(),
            "country_name": country_name,
            "year": year,
            "artist": entry_data.get("artist"),
            "song": entry_data.get("song"),
            "youtube_link": youtube_link,
        }

    def run(self) -> None:
        if not settings.run_entries_list_generator:
            return

        countries = self.load_countries(COUNTRIES_FILE)
        result_raw: dict[str, dict[str, str | None] | str] = {}

        # data/senior/<year>/contestants/<subfolder>/contestant.json
        for year_dir in sorted(p for p in SENIOR_DIR.iterdir() if p.is_dir()):
            if not year_dir.is_dir():
                continue

            year = year_dir.name

            contestants_dir = year_dir / "contestants"

            for contestants_sub in sorted(
                p for p in contestants_dir.iterdir() if p.is_dir()
            ):
                contestant_file = contestants_sub / "contestant.json"

                if not contestant_file.is_file():
                    continue

                with contestant_file.open(encoding="utf-8") as f:
                    data = json.load(f)

                code = data.get("country")

                country_name = countries.get(code)

                if country_name is None:
                    logger.warning(
                        f"Warning: unknown country code '{code}' in {contestant_file}"
                    )
                    country_name = code

                # special handling of 1956 entries
                if year == "1956":
                    if f"{year} {country_name} 1" not in result_raw:
                        result_raw[f"{year} {country_name} 1"] = (
                            self.get_entry_details_dict(data, country_name, year)
                        )
                    else:
                        result_raw[f"{year} {country_name} 2"] = (
                            self.get_entry_details_dict(data, country_name, year)
                        )

                    continue

                result_raw[f"{year} {country_name}"] = self.get_entry_details_dict(
                    data, country_name, year
                )

        # sort by year, then country name
        result = OrderedDict(sorted(result_raw.items(), key=lambda item: item[0]))

        with OUTPUT_FILE.open("w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        logger.info(f"Wrote {len(result)} entries to {OUTPUT_FILE}")


if __name__ == "__main__":
    EntriesListGenerator().run()
