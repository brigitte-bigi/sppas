"""
:filename: sppas.ui.swapp.app_convert.convert_model.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The façade of the model of Convert.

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

import os

from sppas.core.coreutils import sppasLogFile
from sppas.src.wkps import sppasWorkspace
from sppas.src.wkps import States

from ..services.files import swappFilesManager
from ..services.process import swappProcess

from .models.convert_formats import swappModelFormats
from .models.convert_conversion import swappModelConversion
from .models.convert_conversion import swappConversionReport
from .models.convert_conversion import REPORT_PATTERN
from .models.convert_conversion import REPORT_EXTENSION
from .models.convert_provision import swappModelProvision
from .convert_record import swappConversion

# ---------------------------------------------------------------------------


class swappConvertModel:
    """The façade of the model of Convert.

    It holds the knowledge of the formats, the conversion of the files, and
    the access to the provision of files, and it is the only interface the
    controller expects.

    """

    def __init__(self, manager: swappFilesManager):
        """Create the model of Convert.

        :param manager: (swappFilesManager) What the response holds of the provision of files
        :raises: sppasTypeError: The given manager is not a swappFilesManager

        """
        self.__formats = swappModelFormats()
        self.__conversion = swappModelConversion()
        self.__provision = swappModelProvision(manager)

    # -----------------------------------------------------------------------

    def get_address(self, filename: str) -> str:
        """Return the address a produced file is reached at.

        :param filename: (str) Name of the produced file, with its path
        :return: (str) Empty when the file is reached at no address

        """
        return self.__provision.get_address(filename)

    # -----------------------------------------------------------------------

    def get_address_of_all(self, filenames: list) -> str:
        """Return the address of one archive holding the produced files.

        :param filenames: (list of str) Names of the files, with their path
        :return: (str) Empty when no archive is to be made

        """
        return self.__provision.get_address_of_all(filenames)

    # -----------------------------------------------------------------------

    def get_writable_formats(self) -> list:
        """Return the formats which can be written, with what each of them holds.

        :return: (list of swappFormat)

        """
        return self.__formats.get_writable_formats()

    # -----------------------------------------------------------------------

    def get_batch(self):
        """Return the batch: the workspace the provision of files hands.

        :return: (sppasWorkspace) Can hold no file at all

        """
        return self.__provision.get_batch()

    # -----------------------------------------------------------------------

    def start(self, batch, conversion: swappConversion) -> tuple:
        """Start the conversion of the batch on the server, as a process.

        The report is written before the conversion starts, with no file
        treated yet: it is what the results are read in. The files of the
        batch are locked by the request which starts it. Where the
        conversion stands is the process's, and it is read in its file.

        :param batch: (sppasWorkspace) The workspace the provision of files handed
        :param conversion: (swappConversion) What was decided
        :return: (tuple) The name of the report, and the name of the process, without their path

        """
        _filenames = list()
        for _file in batch.get_filename_from_state(States().CHECKED):
            _filenames.append(_file.get_id())

        _report = swappConversionReport(os.path.basename(sppasLogFile(pattern=REPORT_PATTERN, extension=REPORT_EXTENSION).get_filename()))
        _report.write(len(_filenames), list())
        self.__provision.lock(_filenames)
        _process = swappProcess.start(self.convert, (batch, conversion, _report))
        return _report.name, _process.get_name()

    # -----------------------------------------------------------------------

    @staticmethod
    def read_report(name: str) -> tuple:
        """Return where a conversion stands, as its report says it.

        :param name: (str) Name of the report, without its path
        :raises: ValueError: The name is not the one of a report of Convert
        :return: (tuple) Number of files, the results written, and whether the batch was treated

        """
        return swappConversionReport(name).read()

    # -----------------------------------------------------------------------

    def convert(self, batch, conversion: swappConversion, report=None, progress=None) -> list:
        """Convert the batch.

        What was written is added to the batch. When a report is given, it
        is written as the files have their result, and finished once the
        batch has been treated: the request which asks for the results gives
        the batch back with it. When a progress is given, it is set as the
        files have their result.

        :param batch: (sppasWorkspace) The workspace the provision of files handed
        :param conversion: (swappConversion) What was decided
        :param report: (swappConversionReport|None) The report of the conversion
        :param progress: (sppasBaseProgress|None) The progress of the process of the conversion
        :return: (list of swappFileResult) One result per file, in the order of the batch

        """
        _filenames = list()
        for _file in batch.get_filename_from_state(States().CHECKED):
            _filenames.append(_file.get_id())

        _general_options = dict()
        _general_options["override"] = conversion.override
        _general_options["heuristic"] = conversion.heuristic

        _results = self.__conversion.convert(batch, conversion.destination, dict(), _general_options, report,
                                             progress)
        if report is not None:
            report.write(len(_filenames), _results, finished=True)

        return _results

    # -----------------------------------------------------------------------

    def give_back(self, name: str) -> None:
        """Give the batch of a conversion back to the provision of files, as its report says it.

        The files which have their result are released, what was produced is
        given back, and that the batch has been treated is said. It is done
        by the request which asks for the results: the copy of the files it
        works on is the one that request carries.

        :param name: (str) Name of the report, without its path
        :raises: ValueError: The name is not the one of a report of Convert

        """
        _total, _results, _finished = swappConversionReport(name).read()
        _filenames = list()
        _produced = sppasWorkspace()
        for _result in _results:
            _filenames.append(_result.file)
            for _filename in _result.produced:
                if os.path.isfile(_filename) is True:
                    _produced.add_file(_filename)
        self.__provision.release(_filenames)
        self.__provision.produced(_produced)
        self.__provision.finished()
