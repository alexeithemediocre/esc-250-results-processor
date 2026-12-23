from core.logger import get_logger
from core.settings import settings
from domain.enums import ResultsInputMode
from operations.results_parse_modes.big_list import BigListResultsParser
from operations.results_parse_modes.year_country_split import (
    YearCountrySplitResultsParser,
)

logger = get_logger("EntriesListGenerator")

if __name__ == "__main__":
    match settings.form_results_input_mode:
        case ResultsInputMode.year_country_split:
            YearCountrySplitResultsParser().run()
        case ResultsInputMode.big_list:
            BigListResultsParser().run()
