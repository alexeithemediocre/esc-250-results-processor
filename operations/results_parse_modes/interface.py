from abc import abstractmethod, ABC

from openpyxl.worksheet.worksheet import Worksheet

from domain.dataclasses import PointsGiven


class IResultsParser(ABC):
    sheet: Worksheet
    entry_details_json: dict

    votes_per_entry: dict[str, list[PointsGiven]]
    voters: list[str]
    points_to_entries: dict[int, list[str]]
    entry_voting_stats: dict[str, dict[int, int]]
    ranked_entries: list[str]
    max_points: int

    result_markdown: str

    @abstractmethod
    def run(self) -> None:
        raise NotImplementedError("You must implement this method.")

    @abstractmethod
    def get_sheet(self) -> None:
        raise NotImplementedError("You must implement this method.")

    @abstractmethod
    def get_db_data(self) -> None:
        raise NotImplementedError("You must implement this method.")

    @abstractmethod
    def get_votes_to_give_max(self) -> None:
        """Returns the maximum number of points that can be given to an entry.
        Currently, it assumes that all givable points are evenly distributed."""
        raise NotImplementedError("You must implement this method.")

    @abstractmethod
    def get_points_from_sheet(self) -> None:
        raise NotImplementedError("You must implement this method.")

    @abstractmethod
    def fill_out_entry_stats(self) -> None:
        """we go through every entry and fill out its voting stats into some dict/dataclass? total number of points goes to a separate dict, like {413: ["year country", "year country", ...]}. max amount of points to be retrieved as max(points_to_entries.keys())"""
        raise NotImplementedError("You must implement this method.")

    @abstractmethod
    def get_sorted_results_list(self) -> None:
        raise NotImplementedError("You must implement this method.")

    @abstractmethod
    def make_markdown_file(self) -> None:
        raise NotImplementedError("You must implement this method.")

    @abstractmethod
    def make_results_table(self) -> None:
        raise NotImplementedError("You must implement this method.")
