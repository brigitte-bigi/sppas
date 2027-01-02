"""
:filename: sppas.src.annotations.Align.aligners.aligner.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Aligners manager.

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

from .basicalign import BasicAligner
from .basealigner import BaseAligner
from .juliusalign import JuliusAligner
from .hvitealign import HviteAligner

# ---------------------------------------------------------------------------

# List of supported aligners.
aligners = (BasicAligner, JuliusAligner, HviteAligner)

# ---------------------------------------------------------------------------


class sppasAligners(object):
    """Manager of the aligners implemented in the package.

    """

    def __init__(self) -> None:
        """Create a sppasAligners to manage the aligners supported by SPPAS."""
        self._aligners = dict()
        for a in aligners:
            self._aligners[a().name()] = a

    # ---------------------------------------------------------------------------

    def get(self) -> dict:
        """Return a dictionary of aligners (key=name, value=class).

        :return: (dict)

        """
        return self._aligners

    # ---------------------------------------------------------------------------

    @staticmethod
    def default_aligner_name() -> str:
        """Return the name of the default aligner.

        :return: (str)

        """
        return BasicAligner().name()

    # ---------------------------------------------------------------------------

    def names(self) -> tuple:
        """Return the list of aligner names.

        :return: (tuple of str)

        """
        return tuple(self._aligners.keys())

    # ---------------------------------------------------------------------------

    def classes(self, aligner_name: str | None = None) -> type | tuple:
        """Return the list of aligner classes.

        :param aligner_name: (str|None) A specific aligner
        :raises: KeyError: Unknown aligner name
        :return: (type|tuple) One class, or all of them if no aligner name is given

        """
        if aligner_name is not None:
            a = self.check(aligner_name)
            return self._aligners[a]

        return tuple(self._aligners.values())

    # ---------------------------------------------------------------------------

    def extensions(self, aligner_name: str | None = None) -> list | dict:
        """Return the list of supported extensions of each aligner.

        :param aligner_name: (str|None) A specific aligner
        :raises: KeyError: Unknown aligner name
        :return: (list|dict) One list, or a dict of list if no aligner name is given

        """
        if aligner_name is not None:
            a = self.check(aligner_name)
            return self._aligners[a]().extensions()

        ext = dict()
        for a in self._aligners:
            ext[a] = self._aligners[a]().extensions()
        return ext

    # ---------------------------------------------------------------------------

    def default_extension(self, aligner_name: str | None = None) -> str | dict:
        """Return the default extension of each aligner.

        :param aligner_name: (str|None) A specific aligner
        :raises: KeyError: Unknown aligner name
        :return: (str|dict) One extension, or a dict of str if no aligner name is given

        """
        if aligner_name is not None:
            a = self.check(aligner_name)
            return self._aligners[a]().outext()

        ext = dict()
        for a in self._aligners:
            ext[a] = self._aligners[a]().outext()
        return ext

    # ---------------------------------------------------------------------------

    def check(self, aligner_name: str) -> str:
        """Check whether the aligner name is known or not.

        :param aligner_name: (str) Name of the aligner.
        :raises: KeyError: Unknown aligner name
        :return: (str) The name in lower case

        """
        a = aligner_name.lower().strip()
        if a not in self._aligners.keys():
            raise KeyError('Unknown aligner name {:s}.'.format(a))

        return a

    # ---------------------------------------------------------------------------

    def instantiate(self, model_dir: str | None = None, aligner_name: str = "basic") -> BaseAligner:
        """Instantiate an aligner to the appropriate system from its name.

        :param model_dir: (str|None) Directory of the acoustic model
        :param aligner_name: (str) Name of the aligner
        :raises: KeyError: Unknown aligner name
        :raises: IOError: The directory of the model does not exist
        :return: (BaseAligner)

        """
        a = self.check(aligner_name)
        return self._aligners[a](model_dir)
