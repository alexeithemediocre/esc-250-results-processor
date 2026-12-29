import logging

from dotenv import load_dotenv
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

from domain.enums import ResultsInputMode

load_dotenv()


class CountrySettings(BaseModel):
    is_belarus_lowercase: bool
    is_russia_lowercase: bool

    is_macedonia_short: bool = True


class Settings(BaseSettings):
    # for details check README.md in project root

    model_config = SettingsConfigDict(
        env_nested_delimiter="__",
        extra="ignore",
    )

    log_level: int = logging.DEBUG

    # entries list generator settings
    run_entries_list_generator: bool = True
    esc_dataset_folder_name: str = "esc-dataset"
    make_simple_entries_list: bool = False
    markdown_mask: str = "{placement}. {country_code} **{entry}** || [{full_title}]({youtube_link}) *({points} {POINTS_WORD})*\n"
    points_word_singular: str = "point"
    points_word_plural: str = "points"

    # results parser settings
    form_results_input_mode: ResultsInputMode = ResultsInputMode.year_country_split
    form_results_file_name: str = "results.xlsx"

    # all tables follow a strict format. the first column is always a timestamp column,
    # the second one is a nickname column.
    # also, openpyxl counts row/col IDs from 1. which is kinda reasonable, but may fry your brain a fair bit
    timestamp_column: int = 1
    nickname_column: int = 2
    first_year_column: int = 3
    first_country_column: int = 4

    reverse_placements_order: bool = False
    # True -> "Country YEAR"; False -> "YEAR Country"
    swap_year_country_in_markdown: bool = True
    use_emoji_in_markdown: bool = True

    give_points_per_user_only: bool = False

    list_mode_max_points: int = 25

    country: CountrySettings


settings = Settings()
