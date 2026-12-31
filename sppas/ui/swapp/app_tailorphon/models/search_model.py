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

    Copyright (C) 2011-2026  Brigitte Bigi, CNRS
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

from ..tailorphon_exc import swappRefusedAction
from ..tailorphon_exc import swappRefusedFile

from .action_names import action_names
from .actions import tailorphon_actions
from .columns import tailorphon_columns
from .consultation_model import swappConsultationModel
from .criteria import swappCriteria
from .csv_model import swappCSVModel
from .folder_model import swappFolderModel
from .result import swappResult
from .verification_model import swappVerificationModel

# ---------------------------------------------------------------------------


class swappSearchModel:
    """Execute the searches the user asks for, and keep the last result.

    The searches themselves are in swappConsultationModel and in
    swappVerificationModel. They have various parameters, and return various
    data. This class makes them all the same for the controllers, which only have
    to give the name of a search and what the user gave to it:

        - test() verifies that the search can be done with what is given;
        - find() does it at once, and perform() in a long process;
        - the result is a swappResult, with rows of strings, ready for a table;
        - the result is written in the folder of the session, in place of the
          former one: it can then be displayed or saved by another request.

    What the user gave is a dictionary of strings, as the page transmits them. It
    may have more than what the search needs: only its own parameters are kept.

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

    def test(self, task: str, given: dict) -> None:
        """Raise an exception if a search can't be done with what it is given.

        :param task: (str) The task of a search
        :param given: (dict) What the user gave
        :raises: swappRefusedAction: Its reason says why, and is empty when the page can't ask for it
        :raises: sppasIOError: The dictionary cannot be read

        """
        # What is not useful to the search is ignored.
        _given = swappSearchModel.__get_given(task, given)
        _tests = {
            tailorphon_actions.distribution: self.__test_distribution,
            tailorphon_actions.extract: self.__test_criteria,
            tailorphon_actions.remove_tokens: self.__test_criteria,
            tailorphon_actions.suspicious_pronunciations: self.__test_thresholds,
            tailorphon_actions.pronunciation_neighbors: self.__test_token
        }

        # The other searches always can be done.
        _action = tailorphon_actions.get(task)
        if _action in _tests:
            _tests[_action](_given)

    # -----------------------------------------------------------------------

    def read_result(self, task: str, given: dict) -> swappResult:
        """Return the last result, which is the one of a search, and no other.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave
        :raises: sppasValueError: The last result is the one of another search
        :raises: sppasIOError: The result cannot be read
        :return: (swappResult)

        """
        # There is a single result in the folder of the session: another search may have replaced it.
        _result = self.__folder.read_result()
        _given = swappSearchModel.__get_given(task, given)

        if _result.get_task() != task or _result.get_given() != _given:
            raise sppasValueError("result", task)

        return _result

    # -----------------------------------------------------------------------

    def find(self, task: str, given: dict) -> swappResult:
        """Do a search at once, and write what it finds.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave
        :raises: swappTooLargeFile: The result is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be read, or the result cannot be written
        :return: (swappResult)

        """
        # The search expects a progress: this one is not displayed.
        _result = self.__search(task, given, sppasBaseProgress())
        self.__folder.write_result(_result)

        return _result

    # -----------------------------------------------------------------------

    def perform(self, task: str, given: dict, columns: tuple, progress: swappProcessProgress) -> None:
        """Do a search in a long process, and write what it finds.

        When it fails, the last result stays as it was.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave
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
            progress.update(30)

            _result = self.__search(task, given, progress)
        except sppasValueError as e:
            logging.error("The search {} failed: {}".format(task, e))
            raise swappRefusedAction("no_rules")

        # The rows are not in the result. The size of their file is computed for the user to know if they
        # can be saved.
        if _result.is_counted() is True:
            _csv = swappCSVModel(columns)
            _size = _csv.get_size(self.__consultation.iter_minimal_pairs())
            _result.set_counted(_result.get_nb_rows(), _size)

        progress.update(90)

        try:
            self.__folder.write_result(_result)
        # When the file is too large, the exception already has its reason: it is not caught.
        except sppasIOError as e:
            logging.error("The result of {} could not be written: {}".format(task, e))
            raise swappRefusedFile("not_performed")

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

    def export_minimal_pairs(self, task: str, given: dict, columns: tuple, path: str, name: str,
                             progress: swappProcessProgress) -> None:
        """Write as CSV, in a long process, all the minimal pairs which were only counted.

        They are found again, and the name of the file is added to the last
        result.

        :param task: (str) The task of the search which counted them
        :param given: (dict) What the user gave
        :param columns: (tuple of str) The names of the columns of the file
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :param progress: (swappProcessProgress) The progress of the process
        :raises: sppasValueError: The last result is another one
        :raises: swappRefusedFile: The file already exists, or is too large
        :raises: sppasIOError: The dictionary or the result cannot be read, or the file cannot be written

        """
        _result = self.read_result(task, given)

        # Reading the dictionary makes the progress go up before the pairs are searched.
        self.__folder.read_dictionary()
        progress.update(30)

        _csv = swappCSVModel(columns)
        _result.filename = _csv.write(self.__consultation.iter_minimal_pairs(), self.__folder, path, name)
        progress.update(90)

        # The name of the file is written with the result: it is read by the request which follows the end
        # of the process.
        self.__folder.write_result(_result)

    # -----------------------------------------------------------------------
    # Private: what a search is given
    # -----------------------------------------------------------------------

    @staticmethod
    def __get_given(task: str, given: dict) -> dict:
        """Return what a search takes of what the user gave.

        :param task: (str) The task of a search
        :param given: (dict) What the user gave
        :raises: sppasKeyError: The task is not the one of a search
        :return: (dict) The strings the search is given, by their name

        """
        _action = tailorphon_actions.get(task)
        if _action.get_kind() != action_names.search:
            raise sppasKeyError("search", task)

        _readers = {
            action_names.token: swappSearchModel.__read_token,
            action_names.criteria: swappSearchModel.__read_criteria,
            action_names.ngrams: swappSearchModel.__read_ngrams,
            action_names.thresholds: swappSearchModel.__read_thresholds
        }
        _taken = dict()
        for _name in _action.get_given():
            _taken.update(_readers[_name](given))

        # A removed token is removed with all its pronunciations: only the extraction has this choice.
        if _action is tailorphon_actions.extract:
            _taken["kept"] = given.get("kept", "")

        return _taken

    # -----------------------------------------------------------------------

    @staticmethod
    def __read_token(given: dict) -> dict:
        """Return the token the user gave.

        :param given: (dict) What the user gave
        :return: (dict)

        """
        return {"token": given.get("token", "")}

    # -----------------------------------------------------------------------

    @staticmethod
    def __read_criteria(given: dict) -> dict:
        """Return the criteria the user gave.

        :param given: (dict) What the user gave
        :return: (dict)

        """
        # The criteria are parsed then serialized again, to remove everything else.
        return swappCriteria.parse(given).serialize()

    # -----------------------------------------------------------------------

    @staticmethod
    def __read_ngrams(given: dict) -> dict:
        """Return the n of the n-grams the user gave, and their unit.

        :param given: (dict) What the user gave
        :return: (dict)

        """
        # A text which is not a number becomes 0, which is refused when the search is tested.
        _n = 0

        if given.get("n", "").isdecimal() is True:
            _n = int(given["n"])

        return {"n": str(_n), "unit": given.get("unit", "")}

    # -----------------------------------------------------------------------

    @staticmethod
    def __read_thresholds(given: dict) -> dict:
        """Return the thresholds the user gave, as strings, without those which are not a number.

        :param given: (dict) What the user gave
        :return: (dict)

        """
        _thresholds = swappSearchModel.__get_thresholds(given)
        _written = dict()
        for _name in _thresholds:
            _written[_name] = str(_thresholds[_name])

        return _written

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_thresholds(given: dict) -> dict:
        """Return the thresholds the user gave, without those which are not a number.

        :param given: (dict) What the user gave
        :return: (dict) key=threshold, value=float

        """
        _thresholds = dict()
        for _name in swappVerificationModel.get_default_thresholds():
            try:
                _thresholds[_name] = float(given.get(_name, ""))
            except ValueError:
                continue

        return _thresholds

    # -----------------------------------------------------------------------

    def __test_distribution(self, given: dict) -> None:
        """Raise an exception if a distribution can't be computed.

        The dictionary is read only for a unit which requires that it is
        syllabified.

        :param given: (dict) The n of the n-grams, and their unit
        :raises: swappRefusedAction: Its reason says why, and is empty when the page can't ask for it

        """
        # The page only proposes the units which are available: no message is required if another one is
        # received.
        if given["unit"] != "phonemes" and given["unit"] not in self.__consultation.get_units():
            raise swappRefusedAction("")

        if int(given["n"]) < 1:
            raise swappRefusedAction("wrong_n")

    # -----------------------------------------------------------------------

    def __test_criteria(self, given: dict) -> None:
        """Raise an exception if one of the criteria can't be compared.

        :param given: (dict) The criteria, and which pronunciations are kept by an extraction
        :raises: swappRefusedAction: Its reason says why, and is empty when the page can't ask for it

        """
        # The page only sends "and" or "or": no message is required if something else is received.
        try:
            _criteria = swappCriteria.parse(given)
        except sppasValueError as e:
            logging.error("The criteria are not the ones of a page: {}".format(e))
            raise swappRefusedAction("")

        if _criteria.bears_on(tailorphon_columns.syllables) is True and self.__consultation.is_syllabified() is False:
            raise swappRefusedAction("syllables_expected")

        try:
            _criteria.test()
        except sppasValueError as e:
            logging.error("A regular expression is not valid: {}".format(e))
            raise swappRefusedAction("wrong_regexp")
        # The page only proposes existing columns and functions: no message is required if another one is
        # received.
        except sppasKeyError as e:
            logging.error("The criteria are not the ones of a page: {}".format(e))
            raise swappRefusedAction("")

        # The page only proposes these two choices, too.
        if "kept" in given and given["kept"] not in ("matching", "all"):
            raise swappRefusedAction("")

    # -----------------------------------------------------------------------

    def __test_thresholds(self, given: dict) -> None:
        """Raise an exception if a threshold is missing.

        :param given: (dict) The thresholds which are a number
        :raises: swappRefusedAction: One of them at least is not a number

        """
        if len(given) < len(self.__verification.get_default_thresholds()):
            raise swappRefusedAction("wrong_thresholds")

    # -----------------------------------------------------------------------

    def __test_token(self, given: dict) -> None:
        """Raise an exception if the dictionary does not contain the token.

        :param given: (dict) The token
        :raises: swappRefusedAction: The dictionary does not contain it
        :raises: sppasIOError: The dictionary cannot be read

        """
        if given["token"] not in self.__folder.read_dictionary():
            raise swappRefusedAction("unknown_token", given["token"])

    # -----------------------------------------------------------------------
    # Private: what a search finds
    # -----------------------------------------------------------------------

    def __search(self, task: str, given: dict, progress: sppasBaseProgress) -> swappResult:
        """Return what a search finds in the dictionary.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave
        :param progress: (sppasBaseProgress) The progress of the search
        :return: (swappResult)

        """
        _action = tailorphon_actions.get(task)
        _given = swappSearchModel.__get_given(task, given)

        # The minimal pairs are not always held: they can be only counted.
        if _action is tailorphon_actions.minimal_pairs:
            return self.__search_minimal_pairs(task, progress)

        # What does each search, and what it is given.
        _token = (_given.get("token", ""),)
        _searches = {
            tailorphon_actions.look_up: (self.__consultation.look_up, _token),
            tailorphon_actions.extract: (self.__extract, (_given,)),
            tailorphon_actions.remove_tokens: (self.__find_tokens, (_given,)),
            tailorphon_actions.distribution: (self.__count, (_given,)),
            tailorphon_actions.homophones: (self.__consultation.get_homophones, tuple()),
            tailorphon_actions.orthographic_neighbors: (self.__consultation.get_orthographic_neighbors, _token),
            tailorphon_actions.pronunciation_neighbors: (self.__consultation.get_pronunciation_neighbors, _token),
            tailorphon_actions.suspicious_pronunciations: (self.__get_suspicious_rows, (_given,))
        }
        _operation, _parameters = _searches[_action]
        _rows = _operation(*_parameters)

        return swappResult(task, _given, _rows)

    # -----------------------------------------------------------------------

    def __extract(self, given: dict) -> list:
        """Return the tokens which meet the criteria, with their pronunciations.

        :param given: (dict) The criteria, and which pronunciations are kept
        :return: (list of tuple)

        """
        _criteria = swappCriteria.parse(given)
        _all_kept = given["kept"] == "all"
        _extracted = self.__consultation.extract(_criteria, _all_kept)

        return sppasDictPronStats(_extracted).get_tokens()

    # -----------------------------------------------------------------------

    def __find_tokens(self, given: dict) -> list:
        """Return the tokens which meet the criteria, without their pronunciations.

        :param given: (dict) The criteria
        :return: (list of tuple) One token each

        """
        _criteria = swappCriteria.parse(given)
        _found = self.__consultation.extract(_criteria)

        return [(_token,) for _token in _found]

    # -----------------------------------------------------------------------

    def __count(self, given: dict) -> list:
        """Return the n-grams, with their number of occurrences.

        :param given: (dict) The n of the n-grams, and their unit
        :return: (list of tuple)

        """
        _n = int(given["n"])
        _found = self.__consultation.get_distribution(_n, given["unit"])

        return [(_ngram, str(_occurrences)) for _ngram, _occurrences in _found]

    # -----------------------------------------------------------------------

    def __search_minimal_pairs(self, task: str, progress: sppasBaseProgress) -> swappResult:
        """Return the minimal pairs, or how many there are when they are too many to be shown.

        They are counted first, and none is held when there are more than
        1,000 of them locally, or than 100 online.

        :param task: (str) The task of this search
        :param progress: (sppasBaseProgress) The progress of the search
        :return: (swappResult)

        """
        _limit = 100

        if swapp_settings.served_locally is True:
            _limit = 1000

        # The pairs of a large dictionary may not fit in memory: they are counted first, and they are held
        # only if they are few enough.
        _counted = self.__consultation.get_nb_minimal_pairs()
        progress.update(60)

        if _counted <= _limit:
            return swappResult(task, dict(), self.__consultation.get_minimal_pairs())

        _result = swappResult(task)
        _result.set_counted(_counted)

        return _result

    # -----------------------------------------------------------------------

    def __get_suspicious_rows(self, given: dict) -> list:
        """Return the suspicious pronunciations, and what makes each one suspicious.

        :param given: (dict) The thresholds, as strings
        :return: (list of tuple) A token, its pronunciation, its number of phonemes, the number of characters of
            the token, the name of the threshold which is exceeded, and its value each

        """
        _thresholds = swappSearchModel.__get_thresholds(given)
        _rows = list()
        _found = self.__verification.get_suspicious_pronunciations(_thresholds)
        for _token, _pronunciation, _phonemes, _characters, _name in _found:
            _rows.append((_token, _pronunciation, str(_phonemes), str(_characters), _name, str(_thresholds[_name])))

        return _rows
