from dataclasses import dataclass

import openpyxl
from openpyxl.worksheet.worksheet import Worksheet

# =============================
# consts
# =============================
# all tables follow a strict format. the first column is always a timestamp column,
# the second one is a nickname column.
# also, openpyxl counts row/col IDs from 1. which is kinda reasonable, but may fry your brain a fair bit
TIMESTAMP_COLUMN = 1
NICKNAME_COLUMN = 2
FIRST_YEAR_COLUMN = 3
FIRST_COUNTRY_COLUMN = 4
REVERSE_PLACEMENTS_ORDER = True


def get_sheet() -> Worksheet:
    wb = openpyxl.load_workbook('./input/results.xlsx')

    # we always take the very first sheet
    sheet = wb.worksheets[0]

    return sheet


def get_last_country_col_idx(sheet) -> int:
    country_col_name = sheet.cell(1, FIRST_COUNTRY_COLUMN).value

    last_country_col_idx = FIRST_COUNTRY_COLUMN

    # when Google Sheets have multiple columns with the same name,
    # they are saved in the Excel export as "Name 2", "Name 3", etc.
    while sheet.cell(1, last_country_col_idx + 2).value and country_col_name in sheet.cell(1, last_country_col_idx + 2).value:
        last_country_col_idx += 2

    return last_country_col_idx


@dataclass
class PointsGiven:
    voter: str
    country: str
    year: str
    points: int


def get_votes_to_give_max(last_country_col_idx: int) -> int:
    """Returns the maximum number of points that can be given to an entry.
    Currently, it assumes that all givable points are evenly distributed."""
    return (last_country_col_idx - FIRST_COUNTRY_COLUMN + 1) // 2


def iterate_sheet_for_points(sheet: Worksheet, last_country_col_idx: int) -> list[PointsGiven]:
    all_votes: list[PointsGiven] = []

    # iterable stuff setup
    current_row = 2

    # iteration over voters
    while sheet.cell(current_row, NICKNAME_COLUMN).value:
        current_voter = sheet.cell(current_row, NICKNAME_COLUMN).value

        if REVERSE_PLACEMENTS_ORDER:
            current_points_to_give = 1
        else:
            current_points_to_give = get_votes_to_give_max(last_country_col_idx)

        # iteration over year/country pairs (i.e. votes)
        for year_idx in range(FIRST_YEAR_COLUMN, last_country_col_idx, 2):
            current_vote_year = sheet.cell(current_row, year_idx).value

            if current_vote_year is None:
                print(f"Warning: empty year cell in row {current_row} column {year_idx}")

                continue

            current_vote_country = sheet.cell(current_row, year_idx + 1).value

            if current_vote_country is None:
                print(f"Warning: empty country cell in row {current_row} column {year_idx + 1}")

                continue

            current_vote_points = current_points_to_give

            vote_obj = PointsGiven(voter=current_voter, country=current_vote_country, year=int(current_vote_year), points=current_vote_points)
            all_votes.append(vote_obj)

            if REVERSE_PLACEMENTS_ORDER:
                current_points_to_give += 1
            else:
                current_points_to_give -= 1

        current_row += 1

    return all_votes


def run_script() -> None:
    res_sheet = get_sheet()

    print(res_sheet)

    # get ID of the column that contains the last country value.
    # this will be the boundary for the sheet iteration step below
    last_country_col_idx = get_last_country_col_idx(res_sheet)

    print(last_country_col_idx)

    # get all detailed votes objs
    votes = iterate_sheet_for_points(res_sheet, last_country_col_idx)

    print(votes)

    # return the current results table
    entries = {}

    for vote in votes:
        entry_key = f"{vote.country} {vote.year}"

        if entry_key in entries:
            entries[entry_key] += vote.points
        else:
            entries[entry_key] = vote.points

    sorted_entries = sorted(entries.items(), key=lambda item: item[1], reverse=True)

    for placement, entry in enumerate(sorted_entries):
        print(f"{placement + 1}\t{entry[0]}: {entry[1]} points")


if __name__ == "__main__":
    run_script()
