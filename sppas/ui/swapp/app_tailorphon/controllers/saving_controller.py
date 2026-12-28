"""
:filename: sppas.ui.swapp.app_tailorphon.controllers.saving_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The actions which write a file for the user.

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

from sppas.core.coreutils import sppasValueError

from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from ..tailorphon_exc import swappExistingFile
from ..tailorphon_exc import swappRefusedAction
from ..tailorphon_exc import swappRefusedFile

from .base_controller import swappBaseController
from .consultation_controller import swappConsultationController

# ---------------------------------------------------------------------------


class swappSavingController(swappBaseController):
    """Save the dictionary, or the result of a search, in a file.

    Locally, the file is written where the user wants, and a dialog says it. A file
    which exists is not replaced, except the one of the dictionary itself. If this
    one is a dictionary of SPPAS, the user is asked first.

    Online, the file is written in the folder of the session, and the user downloads
    it. The link to download a file has to be signed, which is only possible in a
    whole page. That's why the page is requested again, and download() puts back in
    the record what was shown before: the file and the result.

    A result is saved with the texts of its table. This controller does not know
    them: it puts the result in the record, and the main controller gives the table
    back to write_table(), once the view wrote it.

    """

    def download(self) -> None:
        """Override. Put in the record the file to download, and the result it was written with, if any.

        Locally, nothing is downloaded.

        """
        if swapp_settings.served_locally is False:
            self.__show_written(self._record.get_written_file())
        # The dialog of the result was open: it is shown again.
        if self._record.get_task() == "save_result" and len(self._record.get_result_task()) > 0:
            _consultation = swappConsultationController(self._record, self._model)
            _consultation.show_last_result(self._record.get_result_task(), self._record.get_result_given())

    # -----------------------------------------------------------------------

    def write_table(self, table: list) -> None:
        """Write the table of the result the user saves in the file they give.

        :param table: (list of tuple) The names of the columns, then the rows, as the dialog shows them

        """
        self._run(self.__write_table, (table,))

    # -----------------------------------------------------------------------
    # Protected
    # -----------------------------------------------------------------------

    def _is_relevant(self) -> bool:
        """Override. Return True if a dictionary is open (bool)."""
        return self._record.is_open()

    # -----------------------------------------------------------------------

    def _get_failure(self) -> str:
        """Override. Return the reason when the file could not be written (str)."""
        if self._record.get_task() == "save_result":
            return "result_not_saved"
        return "dictionary_not_saved"

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Write the file, put in the record the process which writes it, or show what is asked before.

        :raises: swappRefusedAction: The reason says why nothing is written
        :raises: swappRefusedFile: The file already exists, or it is too large
        :raises: OSError: The file cannot be written

        """
        if self._record.get_task() == "save":
            self.__save()
        elif self._record.get_task() == "save_as":
            self.__save_as()
        else:
            self.__save_result()

    # -----------------------------------------------------------------------

    def _end(self) -> None:
        """Override. Put in the record the file the process wrote, once it is given back.

        :raises: OSError: The file cannot be read

        """
        _filename = self._model.read_result().get_filename()
        self._model.give_back(_filename)
        self.__show_written(_filename)

    # -----------------------------------------------------------------------
    # Private: the actions
    # -----------------------------------------------------------------------

    def __save(self) -> None:
        """Save the dictionary in its file.

        The file it was imported from is never written: the form which asks for
        another one is shown instead.

        """
        # The original file of the user is never replaced.
        if self._model.read_state().is_imported() is True:
            self._record.set_extra("form", "save_as")
        elif self.__can_replace() is True:
            self.__show_written(self._model.save())
            self._dictionary.show_state()

    # -----------------------------------------------------------------------

    def __save_as(self) -> None:
        """Save an imported dictionary in the file the user gives, which is then the one being edited.

        Nothing is done when it already has a file of its own.

        """
        if self._model.read_state().is_imported() is False:
            return
        self.__test_file()
        self.__show_written(self._model.save_as(self._record.get_path(), self._record.get_name()))
        self._dictionary.show_state()

    # -----------------------------------------------------------------------

    def __save_result(self) -> None:
        """Put in the record the result the user sees, to be saved in the file they give.

        The result is the one of the search the dialog transmits, and no other.
        The minimal pairs which were only counted are found again, in a process.

        """
        # The name of the file is verified first: there is no need to read the result if it is wrong.
        self.__test_file()
        _task = self._record.get_result_task()
        _given = self._record.get_result_given()
        _path = self._record.get_path()
        _name = self._record.get_name()
        _result = self._model.read_result()
        if self._model.has_found(_task, _given, _result) is False:
            raise sppasValueError("result", _task)
        if _result.is_counted() is False:
            self._record.set_extra("saving", {"task": _task, "given": _given, "rows": _result.get_rows()})
        elif self._model.accepts_size(_result.get_size()) is True:
            self._start(self._model.export_minimal_pairs,
                        (_task, _given, self._record.get_extras()["columns"], _path, _name),
                        {"name": "save_result", "given": _given}, swappRefusedFile("result_not_saved"))
        else:
            raise swappRefusedAction("too_many_pairs")

    # -----------------------------------------------------------------------
    # Private: what these actions share
    # -----------------------------------------------------------------------

    def __write_table(self, table: list) -> None:
        """Write the table of the result in the file the user gives, and put this file in the record.

        :param table: (list of tuple) The names of the columns, then the rows
        :raises: swappRefusedFile: The file is too large
        :raises: OSError: The file cannot be written

        """
        _filename = self._model.export_result(self._record.get_result_task(), self._record.get_result_given(), table,
                                              self._record.get_path(), self._record.get_name())
        self.__show_written(_filename)

    # -----------------------------------------------------------------------

    def __show_written(self, filename: str) -> None:
        """Put in the record a file which was written for the user, and the address it is downloaded at.

        :param filename: (str) Name of the file, with its path

        """
        self._record.set_extra("written", {"filename": filename, "address": self._model.get_address(filename)})

    # -----------------------------------------------------------------------

    def __can_replace(self) -> bool:
        """Return True if the dictionary can be saved in its file.

        When it is the one of a dictionary of SPPAS, the user is asked first,
        and nothing is saved without a yes. Online, no file is replaced.

        :return: (bool)

        """
        if swapp_settings.served_locally is False or self._record.get_answer() is True:
            return True
        # The user answered no: the question must not be asked again.
        if self._record.get_answer() is False:
            return False
        _filename = self._model.read_state().get_filename()
        if self.__is_reference(_filename) is False:
            return True
        self._record.set_extra("question", {"name": "replace_reference", "filename": _filename})
        return False

    # -----------------------------------------------------------------------

    def __is_reference(self, filename: str) -> bool:
        """Return True if a file is the one of a dictionary of SPPAS, whatever the language.

        :param filename: (str) Name of the file, with its path
        :return: (bool)

        """
        if os.path.exists(filename) is False:
            return False
        # The files themselves are compared, and not their names: a path can be written in several ways.
        for _language in self._model.get_langlist():
            if os.path.samefile(filename, self._model.get_langresource(_language)) is True:
                return True
        return False

    # -----------------------------------------------------------------------

    def __test_file(self) -> None:
        """Raise an exception if nothing can be written in the file the user gave.

        Online, the file is downloaded: only its name is given, and no file of
        the user is replaced.

        :raises: swappRefusedAction: The name or the path is wrong
        :raises: swappExistingFile: Locally, this file already exists

        """
        _name = self._record.get_name()
        # The name must not have a path in it: the file would be written in another folder.
        if _name in ("", os.curdir, os.pardir) or os.path.basename(_name) != _name:
            raise swappRefusedAction("wrong_file_name")
        if swapp_settings.served_locally is False:
            return
        if os.path.isdir(self._record.get_path()) is False:
            raise swappRefusedAction("no_path")
        if os.path.exists(os.path.join(self._record.get_path(), _name)) is True:
            raise swappExistingFile(_name)
