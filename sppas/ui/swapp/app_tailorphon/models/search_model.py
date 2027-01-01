"""
:filename: sppas.ui.swapp.app_tailorphon.models.search_model.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The searches in the dictionary, with what the user gives and what they find.

.. _This file is part of SPPAS: https://sppas.org/
..
    -------------------------------------------------------------------------

     ######   ########   ########      ###      ######
    ##    ##  ##     ##  ##     ##    ## ##    ##    ##     the automatic
    ##        ##     ##  ##     ##   ##   ##   ##            annotation
     ######   ########   ########   ##     ##   ######        and
          ##  ##         ##         #########        ##        analysis
    ##    ##  ##         ##         ##     ##  ##    ##         of speech
     ######   ##         ##         ##     ##   ######

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
    Laboratoire Parole et Langage, Aix-en-Provence, France

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU Affero General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU Affero General Public License for more details.

    You should have received a copy of the GNU Affero General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.

    This banner notice must not be removed.

    -------------------------------------------------------------------------

"""

from __future__ import annotations
import logging

from sppas.core.coreutils import sppasBaseProgress
from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis import sppasDictPronStats

from sppas.ui.swapp.services.process import swappProcessProgress
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from ..tailorphon_exc import swappNoRules
from ..tailorphon_exc import swappNotPerformed
from ..tailorphon_exc import swappSyllablesExpected
from ..tailorphon_exc import swappUnexpectedRequest
from ..tailorphon_exc import swappUnknownToken
from ..tailorphon_exc import swappWrongN
from ..tailorphon_exc import swappWrongRegexp
from ..tailorphon_exc import swappWrongThresholds

from .actions import tailorphon_actions
from .columns import tailorphon_columns
from .consultation_model import swappConsultationModel
from .criteria_params import swappCriteriaParams
from .csv_model import swappCSVModel
from .extract_params import swappExtractParams
from .folder_model import swappFolderModel
from .ngram_params import swappNgramParams
from .result import swappResult
from .search import swappSearch
from .search_params import swappSearchParams
from .threshold_params import swappThresholdParams
from .token_params import swappTokenParams
from .verification_model import swappVerificationModel

# ---------------------------------------------------------------------------


class swappSearchModel:
    """Execute the searches the user asks for, and keep the last result.

    The searches themselves are in swappConsultationModel and in
    swappVerificationModel. They have various parameters, and return various
    data. This class makes them all the same for the controllers, which only have
    to give a swappSearch, which has its task and what the user gave to it:

        - test() verifies that the search can be done with what is given;
        - find() does it at once, and perform() in a long process;
        - the result is a swappResult, with rows of strings, ready for a table;
        - the result is written in the folder of the session, in place of the
          former one: it can then be displayed or saved by another request.

    A result is only exported if it is the one of the search the page shows: the
    user may have done another search in the meantime.

    """

    def __init__(self, folder: swappFolderModel, consultation: swappConsultationModel,
                 verification: swappVerificationModel):
        """Create the searches in the dictionary of the session.

        :param folder: (swappFolderModel) The access to the folder of the session
        :param consultation: (swappConsultationModel) The domain Consultation
        :param verification: (swappVerificationModel) The domain Verification
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(folder, swappFolderModel) is False:
            raise sppasTypeError(folder, "swappFolderModel")

        if isinstance(consultation, swappConsultationModel) is False:
            raise sppasTypeError(consultation, "swappConsultationModel")

        if isinstance(verification, swappVerificationModel) is False:
            raise sppasTypeError(verification, "swappVerificationModel")

        self.__folder = folder
        self.__consultation = consultation
        self.__verification = verification

        # How many minimal pairs are shown at most: the page of a server is sent through the network.
        self.__local_rows_limit = 1000
        self.__online_rows_limit = 100

        # The percent of the progress at the end of each step of a search.
        self.__read_percent = 30
        self.__counted_percent = 60
        self.__found_percent = 90

    # -----------------------------------------------------------------------

    @staticmethod
    def is_long(task: str) -> bool:
        """Return True if a search is done in a process of swapp: a token is looked up at once.

        :param task: (str) The task of a search
        :return: (bool)

        """
        return tailorphon_actions.get(task).is_long()

    # -----------------------------------------------------------------------

    @staticmethod
    def has_pronunciations(task: str) -> bool:
        """Return True if a search finds tokens with their pronunciation: a dictionary can be created with them.

        The first two columns of its rows are a token and its pronunciation.

        :param task: (str) The task of a search
        :return: (bool)

        """
        return tailorphon_actions.get(task) in (
            tailorphon_actions.look_up,
            tailorphon_actions.extract,
            tailorphon_actions.orthographic_neighbors,
            tailorphon_actions.pronunciation_neighbors,
            tailorphon_actions.suspicious_pronunciations
        )

    # -----------------------------------------------------------------------

    def test(self, search: swappSearch) -> None:
        """Raise an exception if a search can't be done with what it is params.

        :param search: (swappSearch) The search
        :raises: swappRefusedAction: Its class says why, and it has no message when the page can't ask for it
        :raises: sppasIOError: The dictionary cannot be read

        """
        _tests = {
            tailorphon_actions.distribution: self.__test_distribution,
            tailorphon_actions.extract: self.__test_extraction,
            tailorphon_actions.remove_tokens: self.__test_criteria,
            tailorphon_actions.suspicious_pronunciations: self.__test_thresholds,
            tailorphon_actions.pronunciation_neighbors: self.__test_token
        }

        # The other searches always can be done.
        _action = tailorphon_actions.get(search.task)
        if _action in _tests:
            _tests[_action](search.params)

    # -----------------------------------------------------------------------

    def read_result(self, search: swappSearch) -> swappResult:
        """Return the last result, which is the one of a search, and no other.

        :param search: (swappSearch) The search
        :raises: sppasValueError: The last result is the one of another search
        :raises: sppasIOError: The result cannot be read
        :return: (swappResult)

        """
        # There is a single result in the folder of the session: another search may have replaced it.
        _result = self.__folder.read_result()
        _found_by = _result.get_search()

        if _found_by is None or search.is_same(_found_by) is False:
            raise sppasValueError("result", search.task)

        return _result

    # -----------------------------------------------------------------------

    def find(self, search: swappSearch) -> swappResult:
        """Do a search at once, and write what it finds.

        :param search: (swappSearch) The search
        :raises: swappTooLargeFile: The result is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be read, or the result cannot be written
        :return: (swappResult)

        """
        # The search expects a progress: this one is not displayed.
        _result = self.__search(search, sppasBaseProgress())
        self.__folder.write_result(_result)

        return _result

    # -----------------------------------------------------------------------

    def perform(self, search: swappSearch, columns: tuple, progress: swappProcessProgress) -> None:
        """Do a search in a long process, and write what it finds.

        When it fails, the last result stays as it was.

        :param search: (swappSearch) The search
        :param columns: (tuple of str) The names of the columns of the file its result can be saved in
        :param progress: (swappProcessProgress) The progress of the process
        :raises: swappRefusedAction: SPPAS has no more the rules the dictionary was syllabified with
        :raises: swappRefusedFile: The result cannot be written
        :raises: sppasIOError: The dictionary cannot be read

        """
        try:
            # Reading the dictionary is a large part of the duration of a search: it is read first, to make
            # the progress go up.
            self.__folder.read_dictionary()
            progress.update(self.__read_percent)

            _result = self.__search(search, progress)
        except sppasValueError as e:
            logging.error("The search {} failed: {}".format(search.task, e))
            raise swappNoRules()

        # The rows are not in the result. The size of their file is computed for the user to know if they
        # can be saved.
        if _result.is_counted() is True:
            _csv = swappCSVModel(columns)
            _size = _csv.get_size(self.__consultation.iter_minimal_pairs())
            _result.set_counted(_result.get_nb_rows(), _size)

        progress.update(self.__found_percent)

        try:
            self.__folder.write_result(_result)
        # When the file is too large, the exception already has its reason: it is not caught.
        except sppasIOError as e:
            logging.error("The result of {} could not be written: {}".format(search.task, e))
            raise swappNotPerformed()

    # -----------------------------------------------------------------------

    def export_result(self, table: list, path: str, name: str) -> str:
        """Write as CSV the table of a result, which read_result() gave.

        :param table: (list of tuple) What the user sees: the names of the columns, then the rows
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :raises: swappRefusedFile: Locally, this file already exists
        :raises: swappTooLargeFile: Online, the file is larger than the server accepts
        :raises: sppasIOError: The file cannot be written
        :return: (str) Name of the written file, with its path

        """
        # The view wrote the names of the columns in the first row of the table.
        return swappCSVModel(table[0]).write(table[1:], self.__folder, path, name)

    # -----------------------------------------------------------------------

    def export_minimal_pairs(self, search: swappSearch, columns: tuple, path: str, name: str,
                             progress: swappProcessProgress) -> None:
        """Write as CSV, in a long process, all the minimal pairs which were only counted.

        They are found again, and the name of the file is added to the last
        result.

        :param search: (swappSearch) The search which counted them
        :param columns: (tuple of str) The names of the columns of the file
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :param progress: (swappProcessProgress) The progress of the process
        :raises: sppasValueError: The last result is another one
        :raises: swappRefusedFile: The file already exists, or is too large
        :raises: sppasIOError: The dictionary or the result cannot be read, or the file cannot be written

        """
        _result = self.read_result(search)

        # Reading the dictionary makes the progress go up before the pairs are searched.
        self.__folder.read_dictionary()
        progress.update(self.__read_percent)

        _csv = swappCSVModel(columns)
        _result.filename = _csv.write(self.__consultation.iter_minimal_pairs(), self.__folder, path, name)
        progress.update(self.__found_percent)

        # The name of the file is written with the result: it is read by the request which follows the end
        # of the process.
        self.__folder.write_result(_result)

    # -----------------------------------------------------------------------
    # Private: what a search is given
    # -----------------------------------------------------------------------

    def __test_distribution(self, params: swappNgramParams) -> None:
        """Raise an exception if a distribution can't be computed.

        The dictionary is read only for a unit which requires that it is
        syllabified.

        :param params: (swappNgramParams) The n of the n-grams, and their unit
        :raises: swappRefusedAction: Its class says why, and it has no message when the page can't ask for it

        """
        # The page only proposes the units which are available: no message is required if none is chosen, or
        # if another one is. The dictionary is not read for the phonemes.
        if params.unit.is_phonemes() is False and params.unit.chosen not in self.__consultation.get_units():
            raise swappUnexpectedRequest()

        if params.n < 1:
            raise swappWrongN()

    # -----------------------------------------------------------------------

    def __test_criteria(self, params: swappCriteriaParams) -> None:
        """Raise an exception if one of the criteria can't be compared.

        :param params: (swappCriteriaParams) The criteria
        :raises: swappRefusedAction: Its class says why, and it has no message when the page can't ask for it

        """
        _criteria = params.criteria

        if _criteria.bears_on(tailorphon_columns.syllables) is True and self.__consultation.is_syllabified() is False:
            raise swappSyllablesExpected()

        try:
            _criteria.test()
        except sppasValueError as e:
            logging.error("A regular expression is not valid: {}".format(e))
            raise swappWrongRegexp()
        # The page only proposes existing columns and functions, and always says how the criteria are combined:
        # no message is required if something else is received.
        except sppasKeyError as e:
            logging.error("The criteria are not the ones of a page: {}".format(e))
            raise swappUnexpectedRequest()

    # -----------------------------------------------------------------------

    def __test_extraction(self, params: swappExtractParams) -> None:
        """Raise an exception if the tokens can't be extracted.

        :param params: (swappExtractParams) The criteria, and which pronunciations are kept
        :raises: swappRefusedAction: Its class says why, and it has no message when the page can't ask for it

        """
        self.__test_criteria(params)

        # The page always sends one of the choices.
        if params.kept_prons.is_chosen() is False:
            raise swappUnexpectedRequest()

    # -----------------------------------------------------------------------

    @staticmethod
    def __test_thresholds(params: swappThresholdParams) -> None:
        """Raise an exception if a threshold is missing.

        :param params: (swappThresholdParams) The thresholds which are a number
        :raises: swappRefusedAction: One of them at least is not a number

        """
        if params.is_complete() is False:
            raise swappWrongThresholds()

    # -----------------------------------------------------------------------

    def __test_token(self, params: swappTokenParams) -> None:
        """Raise an exception if the dictionary does not contain the token.

        :param params: (swappTokenParams) The token
        :raises: swappRefusedAction: The dictionary does not contain it
        :raises: sppasIOError: The dictionary cannot be read

        """
        if params.token not in self.__folder.read_dictionary():
            raise swappUnknownToken(params.token)

    # -----------------------------------------------------------------------
    # Private: what a search finds
    # -----------------------------------------------------------------------

    def __search(self, search: swappSearch, progress: sppasBaseProgress) -> swappResult:
        """Return what a search finds in the dictionary.

        :param search: (swappSearch) The search
        :param progress: (sppasBaseProgress) The progress of the search
        :return: (swappResult)

        """
        _action = tailorphon_actions.get(search.task)

        # The minimal pairs are not always held: they can be only counted.
        if _action is tailorphon_actions.minimal_pairs:
            return self.__search_minimal_pairs(search, progress)

        _searches = {
            tailorphon_actions.look_up: self.__look_up,
            tailorphon_actions.extract: self.__extract,
            tailorphon_actions.remove_tokens: self.__find_tokens,
            tailorphon_actions.distribution: self.__count,
            tailorphon_actions.homophones: self.__get_homophones,
            tailorphon_actions.orthographic_neighbors: self.__get_orthographic_neighbors,
            tailorphon_actions.pronunciation_neighbors: self.__get_pronunciation_neighbors,
            tailorphon_actions.suspicious_pronunciations: self.__get_suspicious_rows
        }
        _rows = _searches[_action](search.params)

        return swappResult(search, _rows)

    # -----------------------------------------------------------------------

    def __look_up(self, params: swappTokenParams) -> list:
        """Return the pronunciations of a token.

        :param params: (swappTokenParams) The token
        :return: (list of tuple)

        """
        return self.__consultation.look_up(params.token)

    # -----------------------------------------------------------------------

    def __get_homophones(self, params: swappSearchParams) -> list:
        """Return the homophones of the dictionary.

        :param params: (swappSearchParams) Nothing
        :return: (list of tuple)

        """
        return self.__consultation.get_homophones()

    # -----------------------------------------------------------------------

    def __get_orthographic_neighbors(self, params: swappTokenParams) -> list:
        """Return the orthographic neighbors of a token.

        :param params: (swappTokenParams) The token
        :return: (list of tuple)

        """
        return self.__consultation.get_orthographic_neighbors(params.token)

    # -----------------------------------------------------------------------

    def __get_pronunciation_neighbors(self, params: swappTokenParams) -> list:
        """Return the neighbors of the pronunciations of a token.

        :param params: (swappTokenParams) The token
        :return: (list of tuple)

        """
        return self.__consultation.get_pronunciation_neighbors(params.token)

    # -----------------------------------------------------------------------

    def __extract(self, params: swappExtractParams) -> list:
        """Return the tokens which meet the criteria, with their pronunciations.

        :param params: (swappExtractParams) The criteria, and which pronunciations are kept
        :return: (list of tuple)

        """
        _extracted = self.__consultation.extract(params.criteria, params.kept_prons.is_all())

        return sppasDictPronStats(_extracted).get_tokens()

    # -----------------------------------------------------------------------

    def __find_tokens(self, params: swappCriteriaParams) -> list:
        """Return the tokens which meet the criteria, without their pronunciations.

        :param params: (swappCriteriaParams) The criteria
        :return: (list of tuple) One token each

        """
        _found = self.__consultation.extract(params.criteria)

        return [(_token,) for _token in _found]

    # -----------------------------------------------------------------------

    def __count(self, params: swappNgramParams) -> list:
        """Return the n-grams, with their number of occurrences.

        :param params: (swappNgramParams) The n of the n-grams, and their unit
        :return: (list of tuple)

        """
        _found = self.__consultation.get_distribution(params.n, params.unit)

        return [(_ngram, str(_occurrences)) for _ngram, _occurrences in _found]

    # -----------------------------------------------------------------------

    def __search_minimal_pairs(self, search: swappSearch, progress: sppasBaseProgress) -> swappResult:
        """Return the minimal pairs, or how many there are when they are too many to be shown.

        They are counted first, and none is held when there are more of them
        than the limit of the server which serves the page.

        :param search: (swappSearch) This search
        :param progress: (sppasBaseProgress) The progress of the search
        :return: (swappResult)

        """
        _limit = self.__online_rows_limit
        if swapp_settings.served_locally is True:
            _limit = self.__local_rows_limit

        # The pairs of a large dictionary may not fit in memory: they are counted first, and they are held
        # only if they are few enough.
        _counted = self.__consultation.get_nb_minimal_pairs()
        progress.update(self.__counted_percent)

        if _counted <= _limit:
            return swappResult(search, self.__consultation.get_minimal_pairs())

        _result = swappResult(search)
        _result.set_counted(_counted)

        return _result

    # -----------------------------------------------------------------------

    def __get_suspicious_rows(self, params: swappThresholdParams) -> list:
        """Return the suspicious pronunciations, and what makes each one suspicious.

        :param params: (swappThresholdParams) The thresholds
        :return: (list of tuple) A token, its pronunciation, its number of phonemes, the number of characters of
            the token, the name of the threshold which is exceeded, and its value each

        """
        _thresholds = params.thresholds
        _rows = list()
        _found = self.__verification.get_suspicious_pronunciations(_thresholds)
        for _token, _pronunciation, _phonemes, _characters, _name in _found:
            _rows.append((_token, _pronunciation, str(_phonemes), str(_characters), _name, str(_thresholds[_name])))

        return _rows
