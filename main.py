from dotenv import load_dotenv

from core.settings import settings
from domain.enums import ResultsInputMode
from operations.make_entries_list import EntriesListGenerator
from operations.results_parse_modes.big_list import BigListResultsParser
from operations.results_parse_modes.year_country_split import (
    YearCountrySplitResultsParser,
)

load_dotenv()

if __name__ == "__main__":
    EntriesListGenerator().run()

    match settings.form_results_input_mode:
        case ResultsInputMode.year_country_split:
            YearCountrySplitResultsParser().run()
        case ResultsInputMode.big_list:
            BigListResultsParser().run()
