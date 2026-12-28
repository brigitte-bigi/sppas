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
import os

from sppas.core.config import paths
from sppas.src.annotations import sppasParam
from sppas.src.resources import sppasDictPron

from sppas.ui.swapp.services.process import swappProcessProgress

from ..tailorphon_exc import swappRefusedFile
from ..tailorphon_exc import swappTooLargeFile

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

    A new dictionary is created empty, or from the fillers of SPPAS, or from the
    dictionary of another language. It has no file yet: its state has the name of
    the one it will be saved in, among the dictionaries of SPPAS.

    A dictionary can be long to read: it is loaded in a process of swapp, which
    gives its progress. If it fails, the former dictionary is still open.

    """

    def __init__(self, folder: swappFolderModel):
        """Create the domains Tailoring and Creation.

        :param folder: (swappFolderModel) The access to the folder of the session

        """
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
        :raises: IOError: The file cannot be read, or the dictionary cannot be written

        """
        # Without a table of phonemes, the file is already in X-SAMPA. If not, the open dictionary differs
        # from its file as soon as it is loaded: it is not saved.
        _in_xsampa = len(phonemes) == 0
        _state = swappDictionaryState(source, _in_xsampa, language, swappLoadingModel.__get_code(code), imported)
        self.__load(source, source, phonemes, _state, progress)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_source_file(source: str, language: str = "") -> str:
        """Return the file of the resources of SPPAS a dictionary is created from.

        :param source: (str) What the dictionary is created from
        :param language: (str) The language of SPPAS whose dictionary is copied, empty if none
        :return: (str) Name of the file, with its path, empty if the resources have none

        """
        if source == "language":
            return swappLoadingModel.get_langresource(language)
        _filename = os.path.join(paths.resources, "fillers.dict")
        if source == "fillers" and os.path.isfile(_filename) is True:
            return _filename
        return ""

    # -----------------------------------------------------------------------

    def create(self, source: str, language: str, code: str, progress: swappProcessProgress) -> None:
        """Create a dictionary.

        It is not saved: its file does not exist yet. This file will stand
        among the dictionaries of SPPAS.

        :param source: (str) What the dictionary is created from
        :param language: (str) The language of SPPAS whose dictionary is copied, empty if none
        :param code: (str) The code of the new language the dictionary is written for
        :param progress: (swappProcessProgress) The progress of the process of the loading
        :raises: swappRefusedFile: The dictionary is too large
        :raises: IOError: The file cannot be read, or the dictionary cannot be written

        """
        _filename = swappLoadingModel.get_source_file(source, language)
        # The new file will be in the folder of the dictionaries of SPPAS: it is the folder the parameters
        # of the phonetization give.
        _folder = swappLoadingModel.__get_parameters().get_langresource(0)[0]
        _state = swappDictionaryState(os.path.join(_folder, code + ".dict"), False, code=code)
        # An empty dictionary is read from no file: it is named by the code of its language.
        _name = _filename
        if len(_filename) == 0:
            _name = code
        self.__load(_name, _filename, list(), _state, progress)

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

    def __load(self, name: str, filename: str, phonemes: list, state: swappDictionaryState,
               progress: swappProcessProgress) -> None:
        """Load a dictionary.

        :param name: (str) What is loaded: the name of its file, with its path, or the code of its language
        :param filename: (str) Name of the file which is read, with its path, empty for a dictionary with no entry
        :param phonemes: (list of dict) The phonemes SPPAS provides if the file is in IPA, empty if it is in X-SAMPA
        :param state: (swappDictionaryState) What is known of the dictionary, beside its entries
        :param progress: (swappProcessProgress) The progress of the process
        :raises: swappRefusedFile: The dictionary is too large
        :raises: IOError: The file cannot be read, or the dictionary cannot be written

        """
        _dictionary = swappLoadingModel.__read(filename, phonemes, progress)
        # Writing the dictionary is far shorter than reading it.
        progress.update(90)
        try:
            self.__folder.write_dictionary(_dictionary, state)
        # The deposit API only knows that a file is too large: the user has to know which one.
        except swappTooLargeFile:
            raise swappRefusedFile("too_large_dictionary", os.path.basename(name))
        # What was related to the former dictionary is deleted only once the new one is written.
        self.__folder.clear()

    # -----------------------------------------------------------------------

    @staticmethod
    def __read(filename: str, phonemes: list, progress: swappProcessProgress) -> sppasDictPron:
        """Return the dictionary of a file, in X-SAMPA.

        :param filename: (str) Name of the file, with its path, empty for a dictionary with no entry
        :param phonemes: (list of dict) The phonemes SPPAS provides if the file is in IPA, empty if it is in X-SAMPA
        :param progress: (swappProcessProgress) The progress of the process
        :raises: IOError: The file cannot be read
        :return: (sppasDictPron)

        """
        if len(filename) == 0:
            return sppasDictPron()
        if len(phonemes) == 0:
            return sppasDictPron(filename)
        # The file is in IPA: it is read, then its phonemes are replaced.
        _ipa = swappIPAModel(phonemes)
        _dictionary = _ipa.read(filename)
        progress.update(20)
        return _ipa.get_in_xsampa(_dictionary)
