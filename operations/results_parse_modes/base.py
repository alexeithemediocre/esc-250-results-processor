import json
import pprint

import countryflag
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Alignment

from core.logger import get_logger
from core.settings import settings
from operations.results_parse_modes.interface import IResultsParser

logger = get_logger("BasicResultsParser")


class BasicResultsParser(IResultsParser):
    def __init__(self) -> None:
        self.votes_per_entry = {}
        self.voters = []
        self.points_to_entries = {}
        self.entry_voting_stats = {}
        self.ranked_entries = []

        self.result_markdown = ""

    def run(self) -> None:
        self.get_sheet()
        self.get_db_data()
        self.get_points_from_sheet()

        logger.debug(f"All votes: {pprint.pformat(self.votes_per_entry)}")

        self.fill_out_entry_stats()
        self.get_sorted_results_list()
        self.make_markdown_file()
        self.make_results_table()

    def get_sheet(self) -> None:
        wb = openpyxl.load_workbook(f"./input/{settings.form_results_file_name}")

        # we always take the very first sheet
        self.sheet = wb.worksheets[0]

    def get_db_data(self) -> None:
        self.entry_details_json = json.loads(
            open("./json_results/entries_list.json", "r").read()
        )

    def fill_out_entry_stats(self) -> None:
        for entry, votes in self.votes_per_entry.items():
            total_points = 0

            if entry not in self.entry_voting_stats:
                self.entry_voting_stats[entry] = {}

            for vote in votes:
                total_points += vote.points

                if vote.points not in self.entry_voting_stats[entry]:
                    self.entry_voting_stats[entry][vote.points] = 0

                self.entry_voting_stats[entry][vote.points] += 1

            if total_points not in self.points_to_entries:
                self.points_to_entries[total_points] = []

            self.points_to_entries[total_points].append(entry)

        logger.debug(f"Points to entries: {self.points_to_entries}")
        logger.debug(f"Entry voting stats: {self.entry_voting_stats}")

    def get_sorted_results_list(self) -> None:
        max_points_obtained = max(self.points_to_entries.keys())

        for points_amount in reversed(range(0, max_points_obtained + 1)):
            if points_amount not in self.points_to_entries:
                continue

            # if this amount of points is held only by 1 entry — do not tiebreak anything and move on
            if len(self.points_to_entries[points_amount]) == 1:
                self.ranked_entries.append(self.points_to_entries[points_amount][0])

                continue

            def tiebreak_key(entry: str) -> tuple:
                stats = self.entry_voting_stats[entry]

                # 1) total amount of votes received
                key: list = [-sum(stats.values())]

                # 2..X) amount of votes of `max_points` points, then `max_points - 1`, ... down to 1 point
                for points in reversed(range(0, self.max_points + 1)):
                    key.append(-stats.get(points, 0))

                # X+1) alphabetical order of the entry string
                key.append(entry)

                return tuple(key)

            # negated counts make "more votes" sort first, the entry name is sorted A -> Z
            self.ranked_entries.extend(
                sorted(
                    self.points_to_entries[points_amount],
                    key=tiebreak_key,
                )
            )

        logger.debug(f"Ranked entries: {self.ranked_entries}")

    def make_markdown_file(self) -> None:
        for placement, entry in enumerate(self.ranked_entries):
            logger.debug(
                f"{placement + 1}\t{entry}: {sum([k * v for k, v in self.entry_voting_stats[entry].items()])} points"
            )

            # generate markdown for each entry
            db_entry_key = entry

            if settings.country.is_macedonia_short:
                db_entry_key = entry.replace("North Macedonia", "Macedonia")
            if settings.country.is_belarus_lowercase:
                db_entry_key = entry.replace("Belarus", "belarus")
            if settings.country.is_russia_lowercase:
                db_entry_key = entry.replace("Russia", "russia")

            db_entry = self.entry_details_json[db_entry_key]

            markdown_year_country_string = db_entry_key

            if settings.swap_year_country_in_markdown:
                db_entry_key_split = db_entry_key.split(" ")

                markdown_year_country_string = (
                    f"{' '.join(db_entry_key_split[1:])} {db_entry_key_split[0]}"
                )

            country_code_str = db_entry["country_code"]

            if settings.use_emoji_in_markdown:
                # special handling for Serbia & Montenegro
                if country_code_str == "cs":
                    country_code_str = (
                        f"{countryflag.getflag('rs')} {countryflag.getflag('me')}"
                    )
                # special handling for Yugoslavia
                elif country_code_str == "yu":
                    country_code_str = "🏳"
                else:
                    country_code_str = countryflag.getflag(db_entry["country_code"])

            self.result_markdown += settings.markdown_mask.format(
                placement=placement + 1,
                country_code=country_code_str,
                entry=markdown_year_country_string,
                full_title=db_entry["full_title"],
                youtube_link=db_entry["youtube_link"],
                points=sum([k * v for k, v in self.entry_voting_stats[entry].items()]),
                POINTS_WORD=(
                    settings.points_word_singular
                    if sum([k * v for k, v in self.entry_voting_stats[entry].items()])
                    == 1
                    else settings.points_word_plural
                ),
            )

        logger.debug(f"Result markdown: {self.result_markdown}")

        file = open("./json_results/results_markdown.txt", "w")
        file.write(self.result_markdown)
        file.close()

    def make_results_table(self) -> None:
        wb = Workbook()
        ws = wb.active

        # make header row
        header_row = ["Place", "Entry", *self.voters, "Total", "Voters", "Max points"]

        ws.append(header_row)

        # format header row a bit
        for col_idx in range(3, len(self.voters) + 3):
            ws.cell(row=1, column=col_idx).alignment = Alignment(text_rotation=90)

        for placement, entry in enumerate(self.ranked_entries):
            all_entry_votes = self.votes_per_entry[entry]
            entry_votes_user_to_points = {
                vote.voter: vote.points for vote in all_entry_votes
            }

            row_data = [placement + 1, entry]

            for voter in self.voters:
                if voter in entry_votes_user_to_points:
                    row_data.append(entry_votes_user_to_points[voter])
                else:
                    row_data.append("")

            row_data.extend(
                [
                    sum(entry_votes_user_to_points.values()),
                    len(all_entry_votes),
                    len([x for x in all_entry_votes if x.points == self.max_points]),
                ]
            )

            ws.append(row_data)

        # freeze rows
        cell = ws["C2"]
        ws.freeze_panes = cell

        wb.save("./json_results/results_table.xlsx")
