"""
:filename: sppas.ui.swapp.app_tailorphon.models.loading_model.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domains Tailoring and Creation: loading a dictionary in the folder of the session.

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
import os
import re

from sppas.core.config import paths
from sppas.core.config import separators
from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasTypeError
from sppas.src.annotations import sppasParam
from sppas.src.resources import sppasDictPron
from sppas.src.resources.resourcesexc import FileFormatError
from sppas.src.resources.resourcesexc import FileIOError
from sppas.src.resources.resourcesexc import FileUnicodeError

from sppas.ui.swapp.services.process import swappProcessProgress

from ..tailorphon_exc import swappRefusedAction
from ..tailorphon_exc import swappRefusedFile
from ..tailorphon_exc import swappTooLargeFile

from .consultation_model import swappConsultationModel
from .corpus_model import swappCorpusModel
from .dictionary_state import swappDictionaryState
from .folder_model import swappFolderModel
from .ipa_model import swappIPAModel

# ---------------------------------------------------------------------------


class swappLoadingModel:
    """Open a dictionary of SPPAS, import one of the user, or create a new one.

    Whatever its origin, a dictionary is loaded in the same way: its file is read,
    and its entries are written in the folder of the session, with its state. The
    original file is never written by the loading. The former dictionary is
    replaced, and its syllables, its history and its last result are deleted.

    The user can also import a phonetized corpus: the dictionary then has the tokens
    of the corpus, with their pronunciations. It is not the one of a file.

    A new dictionary is created empty, or from the fillers of SPPAS, or from the
    dictionary of another language, or by merging the ones of two languages, or
    with what a search found. It has no file yet: its state has the name of the one
    it will be saved in, among the dictionaries of SPPAS.

    A dictionary can be long to read: it is loaded in a process of swapp, which
    gives its progress. If it fails, the former dictionary is still open.

    What the user gives is verified before this process is started: the language, the
    code of a new one, and what SPPAS has to provide. When it can't be accepted, a
    swappRefusedAction is raised with the reason.

    """

    def __init__(self, folder: swappFolderModel):
        """Create the domains Tailoring and Creation.

        :param folder: (swappFolderModel) The access to the folder of the session
        :raises: sppasTypeError: The given folder is not a swappFolderModel

        """
        if isinstance(folder, swappFolderModel) is False:
            raise sppasTypeError(folder, "swappFolderModel")

        self.__folder = folder

    # -----------------------------------------------------------------------

    @staticmethod
    def get_langlist() -> list:
        """Return the languages SPPAS provides a dictionary for.

        They are the languages the phonetization has resources for: none
        until the Setup app of SPPAS has been run.

        :return: (list of str) The codes of the languages

        """
        return swappLoadingModel.__get_parameters().get_langlist(0)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_langresource(language: str) -> str:
        """Return the file of the reference dictionary of a language.

        :param language: (str) The code of the language
        :return: (str) Name of the file, with its path, empty if SPPAS provides none

        """
        _parameters = swappLoadingModel.__get_parameters()

        # The language is given by the page: it may not be one of SPPAS.
        if language not in _parameters.get_langlist(0):
            return ""

        _parameters.set_lang(language, 0)

        return _parameters.get_langresource(0)[0]

    # -----------------------------------------------------------------------

    @staticmethod
    def is_reference(filename: str) -> bool:
        """Return True if a file is the one of a dictionary of SPPAS, whatever the language.

        :param filename: (str) Name of the file, with its path
        :return: (bool)

        """
        if os.path.exists(filename) is False:
            return False

        # The files themselves are compared, and not their names: a path can be written in several ways.
        for _language in swappLoadingModel.get_langlist():
            _reference = swappLoadingModel.get_langresource(_language)
            if os.path.samefile(filename, _reference) is True:
                return True

        return False

    # -----------------------------------------------------------------------

    def can_be_replaced(self) -> bool:
        """Return True if the open dictionary has no change which is not saved.

        :raises: swappRefusedAction: The state of the dictionary cannot be read
        :return: (bool)

        """
        # The folder of the session can be out of date: the dictionary is already lost.
        if self.__folder.has_dictionary() is False:
            return True

        try:
            return self.__folder.read_state().is_saved()
        except sppasIOError as e:
            logging.error("The state of the dictionary could not be read: {}".format(e))
            raise swappRefusedAction("not_read")

    # -----------------------------------------------------------------------

    @staticmethod
    def test_language(language: str, code: str | None) -> None:
        """Raise an exception if a dictionary can't be written for a language.

        :param language: (str) The language of SPPAS, which is not used when there is a code
        :param code: (str|None) The code of a new language, None if it is one of SPPAS
        :raises: swappRefusedAction: The language is missing, or its code is wrong or already used

        """
        _languages = swappLoadingModel.get_langlist()

        if code is None:
            if language not in _languages:
                raise swappRefusedAction("no_language")

            return

        if len(code) == 0:
            raise swappRefusedAction("no_code")

        if re.fullmatch("[A-Za-z0-9_]{1,8}", code) is None:
            raise swappRefusedAction("wrong_code")

        # The code is the name of the file of the dictionary, and some file systems ignore the case.
        for _language in _languages:
            if _language.lower() == code.lower():
                raise swappRefusedAction("language_exists", _language)

    # -----------------------------------------------------------------------

    @staticmethod
    def test_source(source: str, language: str) -> None:
        """Raise an exception if SPPAS does not provide what a dictionary is created from.

        When two languages are merged, it is called for each of them.

        :param source: (str) What the dictionary is created from
        :param language: (str) The language of SPPAS whose dictionary is read, empty if none
        :raises: swappRefusedAction: SPPAS does not provide it, or it is unknown

        """
        # An empty dictionary is created from no file.
        if source == "empty" or len(swappLoadingModel.get_source_file(source, language)) > 0:
            return

        if source in ("language", "two_languages"):
            raise swappRefusedAction("no_reference")

        raise swappRefusedAction("not_performed")

    # -----------------------------------------------------------------------

    @staticmethod
    def get_required_phonemes(source: str) -> list:
        """Return the phonemes which are required to read what is imported.

        :param source: (str) What is imported: "dictionary" if it is in X-SAMPA, "ipa" if it is in IPA, or "corpus"
        :raises: swappRefusedAction: It is unknown, or SPPAS does not provide the phonemes
        :return: (list of dict) Empty for a dictionary in X-SAMPA, and for a phonetized corpus

        """
        if source in ("dictionary", "corpus"):
            return list()

        if source != "ipa":
            raise swappRefusedAction("not_performed")

        _phonemes = swappConsultationModel.get_phonemes()
        if len(_phonemes) == 0:
            raise swappRefusedAction("no_phonemes")

        return _phonemes

    # -----------------------------------------------------------------------

    def tailor(self, source: str, language: str, code: str | None, phonemes: list, imported: bool,
               progress: swappProcessProgress) -> None:
        """Tailor an existing dictionary.

        The dictionary is read, and never written. A dictionary in IPA is
        written in X-SAMPA: it is no longer the one of its file.

        :param source: (str) Name of the file of the dictionary, with its path
        :param language: (str) The language of SPPAS it is written for, empty if it is a new one
        :param code: (str|None) The code of the new language it is written for, None if it is one of SPPAS
        :param phonemes: (list of dict) The phonemes SPPAS provides if the file is in IPA, empty if it is in X-SAMPA
        :param imported: (bool) The file is one of the user, and not one of SPPAS
        :param progress: (swappProcessProgress) The progress of the process of the loading
        :raises: swappRefusedFile: The dictionary is too large
        :raises: sppasIOError: The file cannot be read, or the dictionary cannot be written

        """
        # Without a table of phonemes, the file is already in X-SAMPA. If not, the open dictionary differs
        # from its file as soon as it is loaded: it is not saved.
        _in_xsampa = len(phonemes) == 0
        _state = swappDictionaryState(source, _in_xsampa, language, swappLoadingModel.__get_code(code), imported)
        _dictionary = swappLoadingModel.__read(source, phonemes, progress)

        self.__write(_dictionary, os.path.basename(source), _state, progress)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_corpus_name(corpus: list) -> str:
        """Return what a corpus is known by: its file, or the folder which has all its files.

        :param corpus: (list of str) Names of its files, with their path
        :return: (str) The file or the folder, with its path

        """
        try:
            return os.path.commonpath(corpus)
        # With Windows, the files can be on different drives.
        except ValueError:
            return corpus[0]

    # -----------------------------------------------------------------------

    def tailor_corpus(self, corpus: list, language: str, code: str | None, progress: swappProcessProgress) -> None:
        """Tailor the dictionary of the tokens of a phonetized corpus.

        The files of the corpus are read, and never written. The dictionary is
        not saved: like any imported one, it has no file of its own yet.

        :param corpus: (list of str) Names of the annotated files, with their path
        :param language: (str) The language of SPPAS it is written for, empty if it is a new one
        :param code: (str|None) The code of the new language it is written for, None if it is one of SPPAS
        :param progress: (swappProcessProgress) The progress of the process of the loading
        :raises: swappRefusedFile: A file cannot be read, or the dictionary is too large
        :raises: swappRefusedAction: The corpus has no token with its phonetization
        :raises: sppasIOError: The dictionary cannot be written

        """
        _name = swappLoadingModel.get_corpus_name(corpus)
        _state = swappDictionaryState(_name, False, language, swappLoadingModel.__get_code(code), True)

        _dictionary = sppasDictPron()
        for _token, _pronunciation in swappCorpusModel.get_phonetizations(corpus, progress):
            _dictionary.add_pron(_token, _pronunciation)

        self.__write(_dictionary, os.path.basename(_name), _state, progress)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_source_file(source: str, language: str = "") -> str:
        """Return the file of the resources of SPPAS a dictionary is created from.

        When two languages are merged, it is called for each of them.

        :param source: (str) What the dictionary is created from
        :param language: (str) The language of SPPAS whose dictionary is read, empty if none
        :return: (str) Name of the file, with its path, empty if the resources have none

        """
        if source in ("language", "two_languages"):
            return swappLoadingModel.get_langresource(language)

        _filename = os.path.join(paths.resources, "fillers.dict")
        if source == "fillers" and os.path.isfile(_filename) is True:
            return _filename

        return ""

    # -----------------------------------------------------------------------

    def create(self, filenames: list, found: list, code: str, progress: swappProcessProgress) -> None:
        """Create a dictionary.

        It has the entries of all the files it is created from, and what a
        search found. A spelling which is several times among them is a single
        entry, with all its pronunciations. Without any file, nor anything
        found, the dictionary has no entry.

        It is not saved: its file does not exist yet. This file will stand
        among the dictionaries of SPPAS.

        :param filenames: (list of str) Names of the files it is created from, with their path, can be empty
        :param found: (list of tuple) A token and one of its pronunciations each, can be empty
        :param code: (str) The code of the new language the dictionary is written for
        :param progress: (swappProcessProgress) The progress of the process of the loading
        :raises: swappRefusedFile: The dictionary is too large
        :raises: sppasIOError: A file cannot be read, or the dictionary cannot be written

        """
        # The new file will be in the folder of the dictionaries of SPPAS: it is the folder the parameters
        # of the phonetization give.
        _folder = swappLoadingModel.__get_parameters().get_langresource(0)[0]
        _new_file = os.path.join(_folder, code + ".dict")
        _state = swappDictionaryState(_new_file, False, code=code)

        _dictionary = sppasDictPron()
        for _filename in filenames:
            _entries = swappLoadingModel.__read(_filename, list(), progress)

            # The entries of the first file are not added one by one: they already are a dictionary.
            if len(_dictionary) == 0:
                _dictionary = _entries
            else:
                swappLoadingModel.__merge(_dictionary, _entries)

        for _token, _pronunciation in found:
            _dictionary.add_pron(_token, _pronunciation)

        # A dictionary which is not the copy of a single file is named by the code of its language.
        _name = code
        if len(filenames) == 1:
            _name = os.path.basename(filenames[0])

        self.__write(_dictionary, _name, _state, progress)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __get_parameters() -> sppasParam:
        """Return the parameters of the phonetization: its resources are the dictionaries of SPPAS (sppasParam)."""
        return sppasParam(["phonetize.json"])

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_code(code: str | None) -> str:
        """Return the code of a new language, as the state of the dictionary holds it.

        :param code: (str|None) The code, None if the language is one of SPPAS
        :return: (str) Empty if the language is one of SPPAS

        """
        if code is None:
            return ""

        return code

    # -----------------------------------------------------------------------

    def __write(self, dictionary: sppasDictPron, name: str, state: swappDictionaryState,
                progress: swappProcessProgress) -> None:
        """Write a dictionary in the folder of the session, in place of the former one.

        :param dictionary: (sppasDictPron) The dictionary
        :param name: (str) What the user knows it by: the name of its file, or the code of its language
        :param state: (swappDictionaryState) What is known of the dictionary, beside its entries
        :param progress: (swappProcessProgress) The progress of the process
        :raises: swappRefusedFile: The dictionary is too large
        :raises: sppasIOError: The dictionary cannot be written

        """
        # Writing the dictionary is far shorter than reading it.
        progress.update(90)

        try:
            self.__folder.write_dictionary(dictionary, state)
        # The deposit API only knows that a file is too large: the user has to know which one.
        except swappTooLargeFile:
            raise swappRefusedFile("too_large_dictionary", name)

        # What was related to the former dictionary is deleted only once the new one is written.
        self.__folder.clear()

    # -----------------------------------------------------------------------

    @staticmethod
    def __read(filename: str, phonemes: list, progress: swappProcessProgress) -> sppasDictPron:
        """Return the dictionary of a file, in X-SAMPA.

        :param filename: (str) Name of the file, with its path
        :param phonemes: (list of dict) The phonemes SPPAS provides if the file is in IPA, empty if it is in X-SAMPA
        :param progress: (swappProcessProgress) The progress of the process
        :raises: sppasIOError: The file cannot be read
        :return: (sppasDictPron)

        """
        try:
            if len(phonemes) == 0:
                return sppasDictPron(filename)

            # The file is in IPA: it is read, then its phonemes are replaced.
            _ipa = swappIPAModel(phonemes)
            _dictionary = _ipa.read(filename)
        except (OSError, UnicodeDecodeError, FileFormatError, FileIOError, FileUnicodeError) as e:
            logging.error("The dictionary {} can't be read: {}".format(filename, e))
            raise sppasIOError(filename)

        progress.update(20)

        return _ipa.get_in_xsampa(_dictionary)

    # -----------------------------------------------------------------------

    @staticmethod
    def __merge(dictionary: sppasDictPron, added: sppasDictPron) -> None:
        """Add the entries of a dictionary to another one.

        A spelling they both have is a single entry, with the pronunciations
        of both.

        :param dictionary: (sppasDictPron) The dictionary which is changed
        :param added: (sppasDictPron) The dictionary whose entries are added

        """
        for _token in added:
            for _pronunciation in added.get_pron(_token).split(separators.variants):
                dictionary.add_pron(_token, _pronunciation)
