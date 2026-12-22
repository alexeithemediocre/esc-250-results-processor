import json
import pprint
from dataclasses import dataclass

import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Alignment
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
REVERSE_PLACEMENTS_ORDER = False
MODE = "list"
LIST_MODE_MAX_POINTS = 25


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
    year: int
    points: int


def get_votes_to_give_max(last_country_col_idx: int) -> int:
    """Returns the maximum number of points that can be given to an entry.
    Currently, it assumes that all givable points are evenly distributed."""
    return (last_country_col_idx - NICKNAME_COLUMN) // 2


def iterate_sheet_for_points_list(sheet: Worksheet, last_country_col_idx: int) -> tuple[list[PointsGiven], list[str]]:
    all_votes: list[PointsGiven] = []
    voters_list: list[str] = []

    # iterable stuff setup
    current_row = 2

    # iteration over voters
    while sheet.cell(current_row, NICKNAME_COLUMN).value:
        current_voter = sheet.cell(current_row, NICKNAME_COLUMN).value
        voters_list.append(current_voter)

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

    return all_votes, voters_list


def iterate_sheet_for_points_per_entry(sheet: Worksheet, last_country_col_idx: int) -> dict[str, list[PointsGiven]]:
    """Fill out a dict in the form of `{"year country": [vote, vote, ...], }` while iterating over the sheet."""
    votes_per_entry: dict[str, list[PointsGiven]] = {}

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
            dict_key = f"{int(current_vote_year)} {current_vote_country}"

            if not dict_key in votes_per_entry:
                votes_per_entry[dict_key] = []

            votes_per_entry[dict_key].append(vote_obj)

            if REVERSE_PLACEMENTS_ORDER:
                current_points_to_give += 1
            else:
                current_points_to_give -= 1

        current_row += 1

    return votes_per_entry


def iterate_sheet_for_points_per_entry_in_votes_list(sheet: Worksheet) -> tuple[
    dict[str, list[PointsGiven]], list[str]]:
    """Fill out a dict in the form of `{"year country": [vote, vote, ...], }` while iterating over the sheet."""
    votes_per_entry: dict[str, list[PointsGiven]] = {}
    voters: list[str] = []

    # iterable stuff setup
    current_row = 2

    # iteration over voters
    while sheet.cell(current_row, NICKNAME_COLUMN).value:
        current_voter = sheet.cell(current_row, NICKNAME_COLUMN).value
        voters.append(current_voter)

        if REVERSE_PLACEMENTS_ORDER:
            current_points_to_give = 1
        else:
            current_points_to_give = LIST_MODE_MAX_POINTS

        votes_list_raw: str = sheet.cell(current_row, FIRST_YEAR_COLUMN).value

        # iteration over vote list
        for entry in votes_list_raw.splitlines():
            split_entry_str = entry.split(" ")

            current_vote_year = split_entry_str[0]
            current_vote_country = " ".join(split_entry_str[1:])

            current_vote_points = current_points_to_give

            vote_obj = PointsGiven(voter=current_voter, country=current_vote_country, year=int(current_vote_year), points=current_vote_points)
            dict_key = f"{int(current_vote_year)} {current_vote_country}"

            if not dict_key in votes_per_entry:
                votes_per_entry[dict_key] = []

            votes_per_entry[dict_key].append(vote_obj)

            if REVERSE_PLACEMENTS_ORDER:
                current_points_to_give += 1
            else:
                current_points_to_give -= 1

        current_row += 1

    return votes_per_entry, voters


def fill_out_entry_stats(votes_per_entry: dict[str, list[PointsGiven]]) -> tuple[
    dict[int, list[str]], dict[str, dict[int, int]]]:
    """we go through every entry and fill out its voting stats into some dict/dataclass? total number of points goes to a separate dict, like {413: ["year country", "year country", ...]}. max amount of points to be retrieved as max(points_to_entries.keys())"""
    points_to_entries: dict[int, list[str]] = {}
    entry_voting_stats: dict[str, dict[int, int]] = {}

    for entry, votes in votes_per_entry.items():
        total_points = 0

        if not entry in entry_voting_stats:
            entry_voting_stats[entry] = {}

        for vote in votes:
            total_points += vote.points

            if not vote.points in entry_voting_stats[entry]:
                entry_voting_stats[entry][vote.points] = 0

            entry_voting_stats[entry][vote.points] += 1

        if not total_points in points_to_entries:
            points_to_entries[total_points] = []

        points_to_entries[total_points].append(entry)

    print(points_to_entries)
    print(entry_voting_stats)

    return points_to_entries, entry_voting_stats


def get_sorted_results_list(points_to_entries: dict[int, list[str]], entry_voting_stats: dict[str, dict[int, int]], max_points_for_entry: int) -> list[str]:
    max_points_obtained = max(points_to_entries.keys())
    ranked_entries = []

    for points_amount in reversed(range(0, max_points_obtained + 1)):
        if not points_amount in points_to_entries:
            continue

        # if this amount of points is held only by 1 entry — do not tiebreak anything and move on
        if len(points_to_entries[points_amount]) == 1:
            ranked_entries.append(points_to_entries[points_amount][0])

            continue

        def tiebreak_key(entry: str) -> tuple:
            stats = entry_voting_stats[entry]

            # 1) total amount of votes received
            key: list = [-sum(stats.values())]

            # 2..X) amount of votes of `max_points_for_entry` points, then `max_points_for_entry - 1`, ... down to 1 point
            for points in reversed(range(0, max_points_for_entry + 1)):
                key.append(-stats.get(points, 0))

            # X+1) alphabetical order of the entry string
            key.append(entry)

            return tuple(key)

        # negated counts make "more votes" sort first, the entry name is sorted A -> Z
        ranked_entries.extend(sorted(points_to_entries[points_amount], key=tiebreak_key))

    print(ranked_entries)

    return ranked_entries


def make_results_table(voters_list: list[str], entries_by_placement: list[str], votes: dict[str, list[PointsGiven]], last_country_col_idx: int) -> None:
    wb = Workbook()
    ws = wb.active

    # make header row
    header_row = ["Place", "Entry", *voters_list, "Total", "Voters", "Max points"]

    ws.append(header_row)

    # format header row a bit
    for col_idx in range(3, len(voters_list) + 3):
        ws.cell(row=1, column=col_idx).alignment = Alignment(text_rotation=90)

    for placement, entry in enumerate(entries_by_placement):
        all_entry_votes = votes[entry]
        entry_votes_user_to_points = {vote.voter: vote.points for vote in all_entry_votes}

        row_data = [placement + 1, entry]

        for voter in voters_list:
            if voter in entry_votes_user_to_points:
                row_data.append(entry_votes_user_to_points[voter])
            else:
                row_data.append("")

        row_data.extend([sum(entry_votes_user_to_points.values()), len(all_entry_votes), len([x for x in all_entry_votes if x.points == get_votes_to_give_max(last_country_col_idx)])])

        ws.append(row_data)

    # freeze rows
    cell = ws["C2"]
    ws.freeze_panes = cell

    wb.save("./json_results/results_table.xlsx")


markdown_mask = "{placement}. :flag_{country_code}: **{entry}** || [{full_title}]({youtube_link}) *({points} {POINTS_WORD})*\n"
POINTS_WORD_SINGULAR = "point"
POINTS_WORD_PLURAL = "points"


def run_script() -> None:
    # prepare sheet data
    res_sheet = get_sheet()

    # prepare entry DB data
    entry_details_json = json.loads(open("./json_results/entries_list.json", "r").read())

    # prepare total markdown string
    final_markdown = ""

    # get ID of the column that contains the last country value.
    # this will be the boundary for the sheet iteration step below
    last_country_col_idx = get_last_country_col_idx(res_sheet)

    # TODO add good log message here
    print(last_country_col_idx)

    # get all detailed votes objs
    votes, voters = iterate_sheet_for_points_list(res_sheet, last_country_col_idx)

    # print(votes)
    #
    # # return the current results table
    # entries = {}
    #
    # for vote in votes:
    #     entry_key = f"{vote.country} {vote.year}"
    #
    #     if entry_key in entries:
    #         entries[entry_key] += vote.points
    #     else:
    #         entries[entry_key] = vote.points
    #
    # sorted_entries = sorted(entries.items(), key=lambda item: item[1], reverse=True)
    #
    # for placement, entry in enumerate(sorted_entries):
    #     print(f"{placement + 1}\t{entry[0]}: {entry[1]} points")

    # get all detailed votes objs
    votes = iterate_sheet_for_points_per_entry(res_sheet, last_country_col_idx)

    pprint.pprint(votes)

    points_to_entries, entry_voting_stats = fill_out_entry_stats(votes)

    entries_by_placement = get_sorted_results_list(points_to_entries, entry_voting_stats, get_votes_to_give_max(last_country_col_idx))

    for placement, entry in enumerate(entries_by_placement):
        print(f"{placement + 1}\t{entry}: {sum([k*v for k, v in entry_voting_stats[entry].items()])} points")

        # generate markdown for each entry
        db_entry = entry_details_json[entry]

        final_markdown += markdown_mask.format(
            placement=placement + 1,
            country_code=db_entry["country_code"],
            entry=entry,
            full_title=db_entry["full_title"],
            youtube_link=db_entry["youtube_link"],
            points=sum([k*v for k, v in entry_voting_stats[entry].items()]),
            POINTS_WORD=POINTS_WORD_SINGULAR if sum([k*v for k, v in entry_voting_stats[entry].items()]) == 1 else POINTS_WORD_PLURAL,
        )

    print(final_markdown)

    file = open("./json_results/results_markdown.txt", "w")
    file.write(final_markdown)
    file.close()

    make_results_table(voters, entries_by_placement, votes, last_country_col_idx)


def run_script_v2() -> None:
    # prepare sheet data
    res_sheet = get_sheet()

    # prepare entry DB data
    entry_details_json = json.loads(open("./json_results/entries_list.json", "r").read())

    # prepare total markdown string
    final_markdown = ""

    # get all detailed votes objs
    votes, voters = iterate_sheet_for_points_per_entry_in_votes_list(res_sheet)

    pprint.pprint(votes)

    points_to_entries, entry_voting_stats = fill_out_entry_stats(votes)

    entries_by_placement = get_sorted_results_list(points_to_entries, entry_voting_stats, LIST_MODE_MAX_POINTS,)

    for placement, entry in enumerate(entries_by_placement):
        print(f"{placement + 1}\t{entry}: {sum([k*v for k, v in entry_voting_stats[entry].items()])} points")

        # generate markdown for each entry
        db_entry = entry_details_json[entry]

        final_markdown += markdown_mask.format(
            placement=placement + 1,
            country_code=db_entry["country_code"],
            entry=entry,
            full_title=db_entry["full_title"],
            youtube_link=db_entry["youtube_link"],
            points=sum([k*v for k, v in entry_voting_stats[entry].items()]),
            POINTS_WORD=POINTS_WORD_SINGULAR if sum([k*v for k, v in entry_voting_stats[entry].items()]) == 1 else POINTS_WORD_PLURAL,
        )

    print(final_markdown)

    file = open("./json_results/results_markdown.txt", "w")
    file.write(final_markdown)
    file.close()

    make_results_table(voters, entries_by_placement, votes, 52)


if __name__ == "__main__":
    if MODE == "individual":
        run_script()
    else:
        run_script_v2()
