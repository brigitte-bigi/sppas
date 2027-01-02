# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.Align.models.acm.acmbaseio.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Base object for readers and writers of acoustic models.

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

from .acmodel import sppasAcModel

from ..modelsexc import ModelsDataTypeError

# ----------------------------------------------------------------------------


class sppasBaseIO(sppasAcModel):
    """Base object for readers and writers of acm.

    """

    @staticmethod
    def detect(filename: str) -> bool:
        """Return True if the reader supports the given folder.

        :param filename: (str) Name of the folder of an acoustic model
        :return: (bool) Always False for this base class

        """
        return False

    # -----------------------------------------------------------------------

    def __init__(self, name: str | None = None) -> None:
        """Initialize a new Acoustic Model reader-writer instance.

        :param name: (str|None) Name of the acoustic model.

        """
        super(sppasBaseIO, self).__init__(name)
        self._is_ascii = True
        self._is_binary = False

    # -----------------------------------------------------------------------
    # Getters
    # -----------------------------------------------------------------------

    def is_ascii(self) -> bool:
        """Return True if it supports to read/write ASCII files.

        :return: (bool)

        """
        return self._is_ascii

    # -----------------------------------------------------------------------

    def is_binary(self) -> bool:
        """Return True if it supports to read and write binary files.

        :return: (bool)

        """
        return self._is_binary

    # -----------------------------------------------------------------------
    # Setters
    # -----------------------------------------------------------------------

    def set(self, other: sppasAcModel) -> None:
        """Set self with other content.

        :param other: (sppasAcModel) The model to get the content
        :raises: ModelsDataTypeError: The other object is not an acoustic model

        """
        try:
            self._name = other.get_name()
            self._macros = other.get_macros()
            self._hmms = other.get_hmms()
            self._tiedlist = other.get_tiedlist()
            self._repllist = other.get_repllist()
        except AttributeError:
            raise ModelsDataTypeError("acoustic model",
                                      "sppasAcModel",
                                      type(other))

    # -----------------------------------------------------------------------

    def read(self, folder: str) -> None:
        """Read a folder content and fill the Acoustic Model.

        :param folder: (str) Name of the folder to read
        :raises: NotImplementedError: The method is not overridden

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def write(self, folder: str) -> None:
        """Write the Acoustic Model into a folder.

        :param folder: (str) Name of the folder to write
        :raises: NotImplementedError: The method is not overridden

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    @staticmethod
    def write_hmm_proto(proto_size: int, proto_filename: str) -> None:
        """Write a `proto` file. The proto is based on a 5-states HMM.

        :param proto_size: (int) Number of mean and variance values.
        It's commonly either 25 or 39, it depends on the MFCC parameters.
        :param proto_filename: (str) Full name of the prototype to write.
        :raises: NotImplementedError: The method is not overridden

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def read_phonesrepl(self, filename: str) -> None:
        """Read a replacement table of phone names from a file.

        :param filename: (str) Name of the file, ignored if it can't be read

        """
        try:
            self._repllist.load_from_ascii(filename)
            # Some HACK...
            # because '+' and '-' are the biphones/triphones delimiters,
            # they can't be used as phone name.
            self._repllist.remove('+')
            self._repllist.remove('-')
        except Exception:
            pass

    # -----------------------------------------------------------------------

    def read_tiedlist(self, filename: str) -> None:
        """Read a tiedlist from a file.

        :param filename: (str) Name of the file, ignored if it can't be read

        """
        try:
            self._tiedlist.read(filename)
        except:
            pass
