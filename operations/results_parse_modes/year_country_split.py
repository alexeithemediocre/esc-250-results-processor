from core.logger import get_logger
from core.settings import settings
from domain.dataclasses import PointsGiven
from operations.results_parse_modes.base import BasicResultsParser

logger = get_logger("YearCountrySplitResultsParser")


class YearCountrySplitResultsParser(BasicResultsParser):
    # general stuff
    last_country_col_idx: int

    votes_list: list[PointsGiven]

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

    def get_points_from_sheet(self) -> None:
        """Fill out a dict in the form of `{"year country": [vote, vote, ...], }` while iterating over the sheet."""
        # general setup
        self.get_last_country_col_idx()
        self.get_votes_to_give_max()

        if settings.make_simple_entries_list:
            return self.get_points_as_list()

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
                dict_key = f"{int(current_vote_year)} {current_vote_country}"

                if dict_key not in self.votes_per_entry:
                    self.votes_per_entry[dict_key] = []

                self.votes_per_entry[dict_key].append(vote_obj)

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

    def run(self) -> None:
        # for this case, we have to run a rather simple sequence of methods
        if settings.make_simple_entries_list:
            self.get_sheet()
            self.get_db_data()
            self.get_points_from_sheet()

            logger.info(f"Finished getting points from sheet: {self.votes_list}")

            return

        super().run()
