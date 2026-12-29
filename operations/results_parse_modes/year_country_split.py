import countryflag

from core.logger import get_logger
from core.settings import settings
from domain.dataclasses import PointsGiven
from operations.results_parse_modes.base import BasicResultsParser

logger = get_logger("YearCountrySplitResultsParser")


class YearCountrySplitResultsParser(BasicResultsParser):
    # general stuff
    last_country_col_idx: int

    votes_list: list[PointsGiven]
    votes_per_user: dict[str, list[PointsGiven]]

    def get_last_country_col_idx(self) -> None:
        country_col_name = self.sheet.cell(1, settings.first_country_column).value

        self.last_country_col_idx = settings.first_country_column

        # when Google Sheets have multiple columns with the same name,
        # they are saved in the Excel export as "Name 2", "Name 3", etc.
        while (
            self.sheet.cell(1, self.last_country_col_idx + 2).value
            and country_col_name
            in self.sheet.cell(1, self.last_country_col_idx + 2).value
        ):
            self.last_country_col_idx += 2

    def get_votes_to_give_max(self) -> None:
        self.max_points = (self.last_country_col_idx - settings.nickname_column) // 2

    def get_points_from_sheet(self, give_points_per_user_mode: bool = False) -> None:
        """Fill out a dict in the form of `{"year country": [vote, vote, ...], }` while iterating over the sheet."""
        # general setup
        self.get_last_country_col_idx()
        self.get_votes_to_give_max()

        if settings.make_simple_entries_list:
            return self.get_points_as_list()

        if give_points_per_user_mode:
            self.votes_per_user = {}
            target_dict = self.votes_per_user
        else:
            target_dict = self.votes_per_entry

        # iterable stuff setup
        current_row = 2

        # iteration over voters
        while self.sheet.cell(current_row, settings.nickname_column).value:
            current_voter = self.sheet.cell(current_row, settings.nickname_column).value
            self.voters.append(current_voter)

            if settings.reverse_placements_order:
                current_points_to_give = 1
            else:
                current_points_to_give = self.max_points

            # iteration over year/country pairs (i.e. votes)
            for year_idx in range(
                settings.first_year_column, self.last_country_col_idx, 2
            ):
                current_vote_year = self.sheet.cell(current_row, year_idx).value

                if current_vote_year is None:
                    logger.warning(
                        f"Warning: empty year cell in row {current_row} column {year_idx}"
                    )

                    continue

                current_vote_country = self.sheet.cell(current_row, year_idx + 1).value

                if current_vote_country is None:
                    logger.warning(
                        f"Warning: empty country cell in row {current_row} column {year_idx + 1}"
                    )

                    continue

                current_vote_points = current_points_to_give

                vote_obj = PointsGiven(
                    voter=current_voter,
                    country=current_vote_country,
                    year=int(current_vote_year),
                    points=current_vote_points,
                )

                if give_points_per_user_mode:
                    dict_key = str(current_voter)
                else:
                    dict_key = f"{int(current_vote_year)} {current_vote_country}"

                if dict_key not in target_dict:
                    target_dict[dict_key] = []

                target_dict[dict_key].append(vote_obj)

                if settings.reverse_placements_order:
                    current_points_to_give += 1
                else:
                    current_points_to_give -= 1

            current_row += 1

    def get_points_as_list(self) -> None:
        self.votes_list = []

        # iterable stuff setup
        current_row = 2

        # iteration over voters
        while self.sheet.cell(current_row, settings.nickname_column).value:
            current_voter = self.sheet.cell(current_row, settings.nickname_column).value
            self.voters.append(current_voter)

            if settings.reverse_placements_order:
                current_points_to_give = 1
            else:
                current_points_to_give = self.max_points

            # iteration over year/country pairs (i.e. votes)
            for year_idx in range(
                settings.first_year_column, self.last_country_col_idx, 2
            ):
                current_vote_year = self.sheet.cell(current_row, year_idx).value

                if current_vote_year is None:
                    logger.warning(
                        f"Warning: empty year cell in row {current_row} column {year_idx}"
                    )

                    continue

                current_vote_country = self.sheet.cell(current_row, year_idx + 1).value

                if current_vote_country is None:
                    logger.warning(
                        f"Warning: empty country cell in row {current_row} column {year_idx + 1}"
                    )

                    continue

                current_vote_points = current_points_to_give

                vote_obj = PointsGiven(
                    voter=current_voter,
                    country=current_vote_country,
                    year=int(current_vote_year),
                    points=current_vote_points,
                )
                self.votes_list.append(vote_obj)

                if settings.reverse_placements_order:
                    current_points_to_give += 1
                else:
                    current_points_to_give -= 1

            current_row += 1

    def make_markdown_file_with_votes_per_user_only(self) -> None:
        # resetting all the previous input
        self.result_markdown = ""

        for username, votes in self.votes_per_user.items():
            sorted_votes = sorted(votes, key=lambda x: x.points, reverse=True)

            # this is done for detecting duplicate votes within a single user's votes
            entries_per_user_set = set(
                [f"{vote.year} {vote.country}" for vote in sorted_votes]
            )

            logger.debug(
                f"User {username} has {len(sorted_votes)} votes and {len(entries_per_user_set)} unique ones"
            )
            logger.error(
                f"This user has duplicate votes: {len(sorted_votes) - len(entries_per_user_set)}"
            )

            self.result_markdown += f"# Votes of user {username}:\n"

            for placement, vote in enumerate(sorted_votes):
                # generate markdown for each entry
                db_entry_key = f"{vote.year} {vote.country}"

                if settings.country.is_macedonia_short:
                    db_entry_key = db_entry_key.replace("North Macedonia", "Macedonia")
                if settings.country.is_belarus_lowercase:
                    db_entry_key = db_entry_key.replace("Belarus", "belarus")
                if settings.country.is_russia_lowercase:
                    db_entry_key = db_entry_key.replace("Russia", "russia")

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
                    points=vote.points,
                    POINTS_WORD=(
                        settings.points_word_singular
                        if vote.points == 1
                        else settings.points_word_plural
                    ),
                )

            self.result_markdown += "\n\n"

        logger.debug(f"Result markdown: {self.result_markdown}")

        file = open("./json_results/results_markdown_per_user.txt", "w")
        file.write(self.result_markdown)
        file.close()

    def run(self) -> None:
        # for this case, we have to run a rather simple sequence of methods
        if settings.make_simple_entries_list:
            self.get_sheet()
            self.get_db_data()
            self.get_points_from_sheet()

            logger.info(f"Finished getting points from sheet: {self.votes_list}")

            return

        super().run()

        if settings.give_points_per_user_only:
            self.get_points_from_sheet(give_points_per_user_mode=True)
            self.make_markdown_file_with_votes_per_user_only()

            logger.info("Finished writing markdown file with votes per user only")

            return
