# What can this script do
This script can generate results of Top-X ESC votings from a single-sheet Excel file and save them as a detailed voting Excel sheet, as well as provide a list of Markdown strings for posting in messengers (e.g. Discord, Telegram). Tiebreaks calculation is included in the process, with tiebreak rules being "Points > Total voters > amount of points from min to max > year > country name".

# How to run
1) Install Python ≥ 3.14 and `uv` dependency manager.
2) Clone https://github.com/EurovisionAPI/dataset repo in a folder that contains the folder with the current repository.
3) In this repo, install the necessary dependencies (uses `uv.lock` and creates `.venv` if needed):
   ```bash
   uv sync --locked
   ```
4) Create folders `json_results` and `input` in the root of this repo.
5) Add your single-sheet Excel file to the `input` folder. The name of this file can be togged with `form_results_file_name` setting.
6) Copy `.env.example` and rename this copy to `.env`. Set the settings as preferable, see "Settings" section below for details.
7) Run the script:
   ```bash
   python main.py
   ```

# Settings
- `log_level` — log level. Default value is `10`. For details on possible values, check out `logging` Python library documentation.

## Entries list generator settings
- `esc_dataset_folder_name` — folder name for ESC dataset from https://github.com/EurovisionAPI/dataset repo. Default value is `esc-dataset`.
- `make_simple_entries_list` — if True, then only entries with `name` and `country` fields will be included in the results. Default value is `False`.
- `markdown_mask` — Markdown mask for results. Default value is `"{placement}. {country_code} **{entry}** || [{full_title}]({youtube_link}) *({points} {POINTS_WORD})*\n"`. **Note**: you must make a mask that will use all the keywords mentioned in the example, otherwise the mask will fail to work.
- `points_word_singular` — singular form of the word used after the number of points in Markdown output. Default value is `"point"`.
- `points_word_plural` — plural form of the word used after the number of points in Markdown output. Default value is `"points"`.

## Results parser settings
- `form_results_input_mode` — input mode for form results. Can be one of the following values: `year_country_split` (tables that have separate columns for year and country for each placement) or `big_list` (form responses table has only 1 column with a list of users' voted entries). Default value is `year_country_split`.
- `form_results_file_name` — name of the file with form results. Default value is `results.xlsx`.
- `timestamp_column` — number of the column with timestamp in form results. Default value is `1`.
- `nickname_column` — number of the column with nickname in form results. Default value is `2`.
- `first_year_column` — number of the column with first year in form results. Default value is `3`.
- `first_country_column` — number of the column with first country in form results. Default value is `4`.
- `reverse_placements_order` — if True, then points per user will be given out from the lowest (1) to the biggest (max). If False, then points per user will be given out from the biggest (max) to the lowest (1). Default value is `False`.
- `swap_year_country_in_markdown` — if True, then year and country will be swapped in Markdown output. `True` sets this sequence as "Country YEAR" in Markdown results, `False` as "YEAR Country". Default value is `True`.
- `use_emoji_in_markdown` — if True, then emojis will be used in Markdown output under `country_code` template spot. Default value is `True`.
- `list_mode_max_points` — maximum number of points that can be given out when using `big_list` form results mode. Default value is `25`.

## County naming toggles
- `country.is_macedonia_short` — if True, then Macedonia will be named as "Macedonia" (not "North Macedonia") in Markdown output. Default value is `True`.
- `country.is_belarus_lowercase` — if True, then Belarus will be named as "belarus" in Markdown output. No default value is set for this setting.
- `country.is_russia_lowercase` — if True, then russia will be named as "russia" in Markdown output. No default value is set for this setting.

# Note on 1956 entries
Due to 1956 contest being a bit special, you need to name entries with "1" or "2" postfix. To see which exact entry of a country has "1" or "2" postfix, you need to look at `./json_results/entries_list.json` file that is generated on the first successful run of the script.
