from core.logger import get_logger
from core.settings import settings
from domain.dataclasses import PointsGiven
from operations.results_parse_modes.base import BasicResultsParser

logger = get_logger("BigListResultsParser")


class BigListResultsParser(BasicResultsParser):
    def get_votes_to_give_max(self) -> None:
        self.max_points = settings.list_mode_max_points

    def get_points_from_sheet(self) -> None:
        """Fill out a dict in the form of `{"year country": [vote, vote, ...], }` while iterating over the sheet."""
        self.get_votes_to_give_max()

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

            votes_list_raw: str = self.sheet.cell(
                current_row, settings.first_year_column
            ).value

            # iteration over vote list
            for entry in votes_list_raw.splitlines():
                split_entry_str = entry.split(" ")

                current_vote_year = split_entry_str[0]
                current_vote_country = " ".join(split_entry_str[1:])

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
