"""
:filename: sppas.ui.swapp.app_convert.convert_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What reads the task of a request and answers it.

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

import logging

from sppas.core.config import annots
from sppas.core.coreutils import sppasTypeError

from ..services.process import swappProcessManager

from .convert_model import swappConvertModel
from .convert_record import swappConvertRecord
from .convert_view import swappConvertView

# ---------------------------------------------------------------------------


class swappConvertController:
    """Read the task a request carries, and answer it.

    The record is rebuilt from what the page transmitted, one task is done,
    and what is to be shown is put in the record. It is the only class which
    knows what the page transmits.

    """

    def __init__(self, model: swappConvertModel, view: swappConvertView):
        """Create the controller with what it is given.

        :param model: (swappConvertModel) The model of Convert
        :param view: (swappConvertView) The view of Convert
        :raises: sppasTypeError: One of the given objects is of a wrong type

        """
        if isinstance(model, swappConvertModel) is False:
            raise sppasTypeError(model, "swappConvertModel")
        if isinstance(view, swappConvertView) is False:
            raise sppasTypeError(view, "swappConvertView")

        self.__model = model
        self.__view = view
        self.__record = swappConvertRecord()
        self.__record.conversion.destination = annots.annot_extension

    # -----------------------------------------------------------------------

    def handle(self, data: dict) -> None:
        """Rebuild the record from what a page sent, and do the task it asks.

        :param data: (dict) What a page sent

        """
        _record = swappConvertRecord()
        _record.parse(data)
        self.__set_destination(_record)

        # While the page follows a conversion, it is shown, whatever was
        # asked, and no other one is started.
        _running = swappProcessManager.get_running_name(data)
        if len(_running) > 0:
            _record.show("converting", True)
            _record.show("process", _running)

        elif _record.task == "convert":
            self.__start(_record)

        elif _record.task == "complete":
            self.__complete(_record)

        elif _record.task == "reset":
            # A reset is a reset: the decisions and the batch go together,
            # and the page is the one she arrived at.
            _record = swappConvertRecord()
            _record.conversion.destination = annots.annot_extension

        elif _record.task == "restart":
            # Another batch, into the same format: one converts a batch,
            # then another one, and taking every decision again at each
            # batch is what this treatment saves.
            _kept = _record.conversion
            _record = swappConvertRecord()
            _record.conversion.destination = _kept.destination
            _record.conversion.override = _kept.override
            _record.conversion.heuristic = _kept.heuristic

        self.__record = _record

    # -----------------------------------------------------------------------

    def is_converting(self) -> bool:
        """Return True if the request which was handled started a conversion (bool)."""
        return self.__record.to_be_shown.get("converting", False) is True

    # -----------------------------------------------------------------------

    def say_what_is_missing(self) -> None:
        """Have what is still missing said again: the workspace was said ready."""
        self.__record.show("ready", True)

    # -----------------------------------------------------------------------

    def populate_view(self) -> None:
        """Have the view build its tree from the record.

        What is still missing is said again at every request: the batch is
        read where it stands, and it may have changed since the last one.

        """
        self.__record.show("missing", self.__record.conversion.get_missing(self.__model.get_batch()))
        self.__record.show("formats", self.__model.get_writable_formats())

        self.__view.populate_tree_content(self.__record)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __set_destination(self, record: swappConvertRecord) -> None:
        """Keep the destination if it can be written, the default one otherwise.

        :param record: (swappConvertRecord) The record of the request

        """
        if self.__get_format(record.conversion.destination) is None:
            record.conversion.destination = annots.annot_extension

    # -----------------------------------------------------------------------

    def __start(self, record: swappConvertRecord) -> None:
        """Start the conversion of the batch, when nothing is missing.

        :param record: (swappConvertRecord) The record of the request

        """
        _batch = self.__model.get_batch()
        if len(record.conversion.get_missing(_batch)) > 0:
            return

        _report, _process = self.__model.start(_batch, record.conversion)
        record.report = _report
        record.show("converting", True)
        record.show("process", _process)

    # -----------------------------------------------------------------------

    def __complete(self, record: swappConvertRecord) -> None:
        """Show the results of the conversion, as its report gives them.

        A conversion whose process was interrupted holds fewer results than
        files: the ones which are written are shown, and it is said that it
        stopped.

        :param record: (swappConvertRecord) The record of the request

        """
        try:
            _total, _results, _finished = self.__model.read_report(record.report)
        except ValueError as e:
            logging.error(str(e))
            return

        # The batch is given back with the copy of the files this request
        # carries.
        self.__model.give_back(record.report)
        record.show("results", _results)
        if len(_results) < _total:
            record.show("stopped", True)

        # Where the person is not on the machine which wrote them, each
        # produced file is reached at an address: the page leads to it.
        _addresses = dict()
        _all = list()
        for _result in _results:
            for _produced in _result.produced:
                _address = self.__model.get_address(_produced)
                if len(_address) > 0:
                    _addresses[_produced] = _address
                _all.append(_produced)
        record.show("addresses", _addresses)

        # Ten files are got back in one gesture and not in ten: they are
        # gathered in one archive, which is reached like any of them.
        if len(_addresses) > 0:
            record.show("archive", self.__model.get_address_of_all(_all))

    # -----------------------------------------------------------------------

    def __get_format(self, destination: str):
        """Return the writable format of the given extension.

        :param destination: (str) Extension of a format, its dot included
        :return: (swappFormat) None when no writable format has this extension

        """
        for _format in self.__model.get_writable_formats():
            if _format.extension.lower() == destination.lower():
                return _format

        return None
