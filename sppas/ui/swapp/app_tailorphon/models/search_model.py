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
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis import sppasDictPronStats

from sppas.ui.swapp.services.process import swappProcessProgress
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from ..tailorphon_exc import swappRefusedAction
from ..tailorphon_exc import swappRefusedFile
from ..tailorphon_exc import swappUnknownToken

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

        """
        self.__folder = folder
        self.__consultation = consultation
        self.__verification = verification

    # -----------------------------------------------------------------------

    @staticmethod
    def get_tasks() -> list:
        """Return the tasks of the searches (list of str)."""
        return ["look_up", "extract", "distribution", "homophones", "minimal_pairs", "orthographic_neighbors",
                "pronunciation_neighbors", "suspicious_pronunciations"]

    # -----------------------------------------------------------------------

    @staticmethod
    def is_long(task: str) -> bool:
        """Return True if a search is done in a process of swapp: a token is looked up at once.

        :param task: (str) The task of a search
        :return: (bool)

        """
        return task != "look_up"

    # -----------------------------------------------------------------------

    def test(self, task: str, given: dict) -> None:
        """Raise an exception if a search can't be done with what it is given.

        :param task: (str) The task of a search
        :param given: (dict) What the user gave
        :raises: swappRefusedAction: Its reason says why, and is empty when the page can't ask for it
        :raises: IOError: The dictionary cannot be read

        """
        # What is not useful to the search is ignored. The other searches always can be done.
        _given = swappSearchModel.__get_given(task, given)
        if task == "distribution":
            self.__test_distribution(int(_given["n"]), _given["unit"])
        elif task == "extract":
            self.__test_criteria(swappCriteria.parse(_given))
            # The page only proposes these two choices: no message is required if another one is received.
            if _given["kept"] not in ("matching", "all"):
                raise swappRefusedAction("")
        # The thresholds which are not a number are not in what is given: one of them at least is missing.
        elif task == "suspicious_pronunciations" and len(_given) < len(self.__verification.get_default_thresholds()):
            raise swappRefusedAction("wrong_thresholds")
        elif task == "pronunciation_neighbors" and _given["token"] not in self.__folder.read_dictionary():
            raise swappUnknownToken(_given["token"])

    # -----------------------------------------------------------------------

    @staticmethod
    def has_found(task: str, given: dict, result: swappResult) -> bool:
        """Return True if a result is the one of a search, which was given the same things.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave
        :param result: (swappResult) A result
        :return: (bool)

        """
        return result.get_task() == task and result.get_given() == swappSearchModel.__get_given(task, given)

    # -----------------------------------------------------------------------

    def find(self, task: str, given: dict) -> swappResult:
        """Do a search at once, and write what it finds.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave
        :raises: IOError: The dictionary cannot be read, or the result cannot be written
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
        :raises: IOError: The dictionary cannot be read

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
            _result.set_counted(_result.get_nb_rows(), _csv.get_size(self.__consultation.iter_minimal_pairs()))
        progress.update(90)
        try:
            self.__folder.write_result(_result)
        # The reason is already known: the file is too large.
        except swappRefusedFile:
            raise
        except OSError as e:
            logging.error("The result of {} could not be written: {}".format(task, e))
            raise swappRefusedFile("not_performed")

    # -----------------------------------------------------------------------

    def export_result(self, task: str, given: dict, table: list, path: str, name: str) -> str:
        """Write as CSV the table of the last result, which is the one of the given search, and no other.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave
        :param table: (list of tuple) What the user sees: the names of the columns, then the rows
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :raises: sppasValueError: The last result is another one
        :raises: swappExistingFile: Locally, this file already exists
        :raises: OSError: The result cannot be read, or the file cannot be written
        :return: (str) Name of the written file, with its path

        """
        if swappSearchModel.has_found(task, given, self.__folder.read_result()) is False:
            raise sppasValueError("result", task)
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
        :raises: OSError: The dictionary or the result cannot be read, or the file cannot be written

        """
        _result = self.__folder.read_result()
        if swappSearchModel.has_found(task, given, _result) is False:
            raise sppasValueError("result", task)
        # Reading the dictionary makes the progress go up before the pairs are searched.
        self.__folder.read_dictionary()
        progress.update(30)
        _csv = swappCSVModel(columns)
        _result.set_filename(_csv.write(self.__consultation.iter_minimal_pairs(), self.__folder, path, name))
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
        if task not in swappSearchModel.get_tasks():
            raise sppasKeyError("search", task)
        if task in ("homophones", "minimal_pairs"):
            return dict()
        if task == "extract":
            # The criteria are parsed then serialized again, to remove everything else.
            _kept = {"kept": given.get("kept", "")}
            _kept.update(swappCriteria.parse(given).serialize())
            return _kept
        if task == "distribution":
            # A text which is not a number becomes 0, which is refused when the search is tested.
            _n = 0
            if given.get("n", "").isdecimal() is True:
                _n = int(given["n"])
            return {"n": str(_n), "unit": given.get("unit", "")}
        if task == "suspicious_pronunciations":
            return {_name: str(_value) for _name, _value in swappSearchModel.__get_thresholds(given).items()}
        # All the other searches are the ones of a token.
        return {"token": given.get("token", "")}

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

    def __test_distribution(self, n: int, unit: str) -> None:
        """Raise an exception if a distribution can't be computed.

        The dictionary is read only for a unit which requires that it is
        syllabified.

        :param n: (int) The n of the n-grams
        :param unit: (str) Their unit
        :raises: swappRefusedAction: Its reason says why, and is empty when the page can't ask for it

        """
        # The page only proposes the units which are available: no message is required if another one is
        # received.
        if unit != "phonemes" and unit not in self.__consultation.get_units():
            raise swappRefusedAction("")
        if n < 1:
            raise swappRefusedAction("wrong_n")

    # -----------------------------------------------------------------------

    def __test_criteria(self, criteria: swappCriteria) -> None:
        """Raise an exception if one of the criteria can't be compared.

        :param criteria: (swappCriteria) The criteria
        :raises: swappRefusedAction: Its reason says why, and is empty when the page can't ask for it

        """
        if criteria.bears_on("syllables") is True and self.__consultation.is_syllabified() is False:
            raise swappRefusedAction("syllables_expected")
        try:
            criteria.test()
        except sppasValueError as e:
            logging.error("A regular expression is not valid: {}".format(e))
            raise swappRefusedAction("wrong_regexp")
        # The page only proposes existing columns and functions: no message is required if another one is
        # received.
        except sppasKeyError as e:
            logging.error("The criteria are not the ones of a page: {}".format(e))
            raise swappRefusedAction("")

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
        _given = swappSearchModel.__get_given(task, given)
        if task == "look_up":
            _rows = self.__consultation.look_up(_given["token"])
        elif task == "extract":
            _extracted = self.__consultation.extract(swappCriteria.parse(_given), _given["kept"] == "all")
            _rows = sppasDictPronStats(_extracted).get_tokens()
        elif task == "distribution":
            _found = self.__consultation.get_distribution(int(_given["n"]), _given["unit"])
            _rows = [(_ngram, str(_occurrences)) for _ngram, _occurrences in _found]
        elif task == "homophones":
            _rows = self.__consultation.get_homophones()
        elif task == "minimal_pairs":
            return self.__search_minimal_pairs(progress)
        elif task == "orthographic_neighbors":
            _rows = self.__consultation.get_orthographic_neighbors(_given["token"])
        elif task == "pronunciation_neighbors":
            _rows = self.__consultation.get_pronunciation_neighbors(_given["token"])
        else:
            _rows = self.__get_suspicious_rows(swappSearchModel.__get_thresholds(_given))
        return swappResult(task, _given, _rows)

    # -----------------------------------------------------------------------

    def __search_minimal_pairs(self, progress: sppasBaseProgress) -> swappResult:
        """Return the minimal pairs, or how many there are when they are too many to be shown.

        They are counted first, and none is held when there are more than
        1,000 of them locally, or than 100 online.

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
            return swappResult("minimal_pairs", dict(), self.__consultation.get_minimal_pairs())
        _result = swappResult("minimal_pairs")
        _result.set_counted(_counted)
        return _result

    # -----------------------------------------------------------------------

    def __get_suspicious_rows(self, thresholds: dict) -> list:
        """Return the suspicious pronunciations, and what makes each one suspicious.

        :param thresholds: (dict) key=threshold, value=float
        :return: (list of tuple) A token, its pronunciation, its number of phonemes, the number of characters of
            the token, the name of the threshold which is exceeded, and its value each

        """
        _rows = list()
        _found = self.__verification.get_suspicious_pronunciations(thresholds)
        for _token, _pronunciation, _phonemes, _characters, _name in _found:
            _rows.append((_token, _pronunciation, str(_phonemes), str(_characters), _name, str(thresholds[_name])))
        return _rows
