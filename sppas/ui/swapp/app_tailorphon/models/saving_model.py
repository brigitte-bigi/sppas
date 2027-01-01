"""
:filename: sppas.ui.swapp.app_tailorphon.models.saving_model.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Saving and exporting of the Tailorphon application.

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
import os
import tempfile

from sppas.core.config import paths
from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasTypeError
from sppas.src.resources import sppasDictPron
from sppas.src.resources import sppasVocabulary

from sppas.ui.swapp.services.process import swappProcessProgress
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from ..tailorphon_exc import swappExistingFile
from ..tailorphon_exc import swappNoIPA
from ..tailorphon_exc import swappNotPerformed
from ..tailorphon_exc import swappRefusedFile
from ..tailorphon_exc import swappWrongFileName
from ..tailorphon_exc import swappWrongPath

from .encoding import swappEncoding
from .folder_model import swappFolderModel
from .ipa_model import swappIPAModel
from .result import swappResult

# ---------------------------------------------------------------------------


class swappSavingModel:
    """Save the dictionary for the user.

    The changes of the user are in the folder of the session: this class writes
    them in the file of the dictionary. Locally, it is written directly in this
    file. Online, the server has no access to the files of the user: the file is
    made in the folder of the session, to be downloaded.

    The file of an imported dictionary is never written, so that the original of
    the user is not altered, and a created dictionary has no file: save_as() saves
    them in a new one, which is then the one of the dictionary.

    The dictionary can also be exported, in X-SAMPA or in IPA, and its lexicon can be
    created: the dictionary of the session, its file and its state stay as they were.

    """

    def __init__(self, folder: swappFolderModel):
        """Create the domain Saving and exporting.

        :param folder: (swappFolderModel) The access to the folder of the session
        :raises: sppasTypeError: The given folder is not a swappFolderModel

        """
        if isinstance(folder, swappFolderModel) is False:
            raise sppasTypeError(folder, "swappFolderModel")

        self.__folder = folder

        # The percent of the progress at the end of each step of an export.
        self.__read_percent = 30
        self.__written_percent = 90

    # -----------------------------------------------------------------------

    @staticmethod
    def test_file(path: str, name: str) -> None:
        """Raise an exception if nothing can be written in the file the user gives.

        Online, the file is downloaded: only its name is given, and no file of
        the user is replaced.

        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :raises: swappRefusedAction: The name or the path is wrong
        :raises: swappRefusedFile: Locally, this file already exists

        """
        # The name must not have a path in it: the file would be written in another folder.
        if name in ("", os.curdir, os.pardir) or os.path.basename(name) != name:
            raise swappWrongFileName()

        if swapp_settings.served_locally is False:
            return

        if os.path.isdir(path) is False:
            raise swappWrongPath()

        if os.path.exists(os.path.join(path, name)) is True:
            raise swappExistingFile(name)

    # -----------------------------------------------------------------------

    @staticmethod
    def test_encoding(encoding: swappEncoding, phonemes: list) -> None:
        """Raise an exception if the dictionary can't be exported in an encoding.

        :param encoding: (swappEncoding) How the phonemes are written
        :param phonemes: (list of dict) The phonemes SPPAS provides, empty if they are missing
        :raises: swappRefusedAction: No encoding is chosen, or the phonemes it requires are missing

        """
        if encoding.is_chosen() is False:
            raise swappNotPerformed()

        if encoding.is_ipa() is True and len(phonemes) == 0:
            raise swappNoIPA()

    # -----------------------------------------------------------------------

    def write_file(self, dictionary: sppasDictPron, filename: str) -> str:
        """Write a dictionary for the user, in the HTK-ASCII format.

        Locally, it is written in the given file. Online, it is put in the folder
        of the session under the name of this file, to be downloaded.

        :param dictionary: (sppasDictPron) The dictionary
        :param filename: (str) Name of the file, with its path, which is not used online
        :raises: sppasTypeError: The given dictionary is not a sppasDictPron
        :raises: swappTooLargeFile: Online, the file is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be written
        :return: (str) Name of the written file, with its path

        """
        if isinstance(dictionary, sppasDictPron) is False:
            raise sppasTypeError(dictionary, "sppasDictPron")

        return self.__write_for_user(swappSavingModel.__write_dictionary, dictionary, filename)

    # -----------------------------------------------------------------------

    def get_default_file(self) -> tuple:
        """Return the file which is proposed for a dictionary the user created.

        It is among the dictionaries of SPPAS, under the code of its language.
        Nothing is proposed for a dictionary which was opened or imported.

        :raises: sppasIOError: The state of the dictionary cannot be read
        :return: (tuple of str) The folder of the file, and its name; both are empty if nothing is proposed

        """
        _state = self.__folder.read_state()
        if len(_state.get_filename()) > 0:
            return "", ""

        return os.path.join(paths.resources, "dict"), _state.get_language() + ".dict"

    # -----------------------------------------------------------------------

    def save(self) -> str:
        """Save the dictionary: in the file being edited, locally, or in a file to be downloaded, online.

        It is then the one of its file. The file it was imported from is never
        written, and a created dictionary has none: save_as() gives them one.
        Online, a created dictionary is downloaded under the code of its language.

        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be read, or cannot be written, or has no file to be saved in
        :return: (str) Name of the written file, with its path

        """
        _state = self.__folder.read_state()
        _filename = _state.get_filename()
        if swapp_settings.served_locally is False and len(_filename) == 0:
            _filename = os.path.join(*self.get_default_file())

        if _state.is_imported() is True or len(_filename) == 0:
            raise sppasIOError(_filename)

        _dictionary = self.__folder.read_dictionary()
        _written = self.write_file(_dictionary, _filename)

        # The state is written again: the dictionary has no longer unsaved changes.
        _saved = _state.get_saved_in(_filename)
        self.__folder.write_dictionary(_dictionary, _saved)

        return _written

    # -----------------------------------------------------------------------

    def save_as(self, path: str, name: str) -> str:
        """Save an imported or a created dictionary in a new file, which is then the one being edited.

        :param path: (str) The folder of the file
        :param name: (str) The name of the file, without its path
        :raises: swappRefusedAction: The name or the path is wrong
        :raises: swappRefusedFile: This file already exists
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be read, or cannot be written
        :return: (str) Name of the written file, with its path

        """
        swappSavingModel.test_file(path, name)

        _filename = os.path.abspath(os.path.join(path, name))
        _state = self.__folder.read_state()
        _dictionary = self.__folder.read_dictionary()
        self.write_file(_dictionary, _filename)

        # From now on, the dictionary is the one of the new file, and save() writes in it.
        self.__folder.write_dictionary(_dictionary, _state.get_saved_in(_filename))

        return _filename

    # -----------------------------------------------------------------------

    def export(self, path: str, name: str, encoding: swappEncoding, phonemes: list,
               progress: swappProcessProgress) -> None:
        """Export the dictionary in a file, in a long process.

        The name of the file is written in the folder of the session, as the
        last result.

        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :param encoding: (swappEncoding) How the phonemes are written
        :param phonemes: (list of dict) The phonemes SPPAS provides, which are not used in X-SAMPA
        :param progress: (swappProcessProgress) The progress of the process
        :raises: swappTooLargeFile: Online, the file is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be read, or the file cannot be written

        """
        _dictionary = self.__folder.read_dictionary()
        progress.update(self.__read_percent)

        _filename = os.path.abspath(os.path.join(path, name))

        if encoding.is_ipa() is True:
            _ipa = swappIPAModel(phonemes)
            _written = self.__write_for_user(_ipa.write, _dictionary, _filename)
        else:
            _written = self.write_file(_dictionary, _filename)

        progress.update(self.__written_percent)

        # The request which follows the end of the process reads the name of the file in the result.
        _result = swappResult()
        _result.filename = _written
        self.__folder.write_result(_result)

    # -----------------------------------------------------------------------

    def has_lexicon(self) -> bool:
        """Return True if SPPAS has a lexicon under the code of the language of the dictionary.

        :raises: sppasIOError: The state of the dictionary cannot be read
        :return: (bool)

        """
        return os.path.exists(self.__get_lexicon_filename())

    # -----------------------------------------------------------------------

    def create_lexicon(self) -> str:
        """Create the lexicon: the spellings of the entries of the dictionary.

        Locally, it is written where the lexicons of SPPAS are, in place of the
        one of the same name. Online, it is put in the folder of the session, to
        be downloaded.

        :raises: swappTooLargeFile: Online, the file is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be read, or the lexicon cannot be written
        :return: (str) Name of the written file, with its path

        """
        # Without this option, the spellings are changed to lower case.
        _lexicon = sppasVocabulary(case_sensitive=True)
        for _token in self.__folder.read_dictionary():
            _lexicon.add(_token)

        return self.__write_for_user(swappSavingModel.__write_lexicon, _lexicon, self.__get_lexicon_filename())

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __get_lexicon_filename(self) -> str:
        """Return the file of the lexicon of the language of the dictionary, among the ones of SPPAS.

        :raises: sppasIOError: The state of the dictionary cannot be read
        :return: (str) Name of the file, with its path; it may not exist

        """
        _language = self.__folder.read_state().get_language()

        return os.path.join(paths.resources, "vocab", _language + ".vocab")

    # -----------------------------------------------------------------------

    def __write_for_user(self, write, written: sppasDictPron | sppasVocabulary, filename: str) -> str:
        """Write a file for the user: where it is given, locally, or in the folder of the session, online.

        :param write: (callable) What writes it, which is given what is written and the name of the file
        :param written: (sppasDictPron|sppasVocabulary) What is written
        :param filename: (str) Name of the file, with its path, which is not used online
        :raises: swappTooLargeFile: Online, the file is larger than the server accepts
        :raises: sppasIOError: The file cannot be written
        :return: (str) Name of the written file, with its path

        """
        try:
            if swapp_settings.served_locally is True:
                write(written, filename)
                return filename

            # The file is made under its own name, then it is put in the folder of the session.
            with tempfile.TemporaryDirectory() as _made:
                _made_file = os.path.join(_made, os.path.basename(filename))
                write(written, _made_file)

                return self.__folder.put_file(_made_file)

        # When the file is too large, the exception already has its reason.
        except swappRefusedFile:
            raise
        except OSError as e:
            logging.error("The file {} can't be written: {}".format(filename, e))
            raise sppasIOError(filename)

    # -----------------------------------------------------------------------

    @staticmethod
    def __write_lexicon(lexicon: sppasVocabulary, filename: str) -> None:
        """Write a lexicon in a file, whole, or not at all.

        :param lexicon: (sppasVocabulary) The lexicon
        :param filename: (str) Name of the file, with its path
        :raises: sppasIOError: The lexicon cannot be written

        """
        if lexicon.save(filename) is False:
            raise sppasIOError(filename)

    # -----------------------------------------------------------------------

    @staticmethod
    def __write_dictionary(dictionary: sppasDictPron, filename: str) -> None:
        """Write a dictionary in a file, in the HTK-ASCII format, whole, or not at all.

        :param dictionary: (sppasDictPron) The dictionary
        :param filename: (str) Name of the file, with its path
        :raises: sppasIOError: The dictionary cannot be written

        """
        if dictionary.save_as_ascii(filename) is False:
            raise sppasIOError(filename)
