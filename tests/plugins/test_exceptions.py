# -*- coding: UTF-8 -*-
"""
:filename: tests.plugins.test_exceptions.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the exceptions of the package plugins.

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

import unittest

from sppas.src.plugins.pluginsexc import CommandExecError
from sppas.src.plugins.pluginsexc import CommandSystemError
from sppas.src.plugins.pluginsexc import OptionKeyError
from sppas.src.plugins.pluginsexc import PluginArchiveFileError
from sppas.src.plugins.pluginsexc import PluginArchiveIOError
from sppas.src.plugins.pluginsexc import PluginConfigFileError
from sppas.src.plugins.pluginsexc import PluginDuplicateError
from sppas.src.plugins.pluginsexc import PluginFolderError
from sppas.src.plugins.pluginsexc import PluginIdError
from sppas.src.plugins.pluginsexc import PluginKeyError
from sppas.src.plugins.pluginsexc import PluginOptionConfigFileError
from sppas.src.plugins.pluginsexc import PluginSectionConfigFileError

# ---------------------------------------------------------------------------


class TestPluginsExceptions(unittest.TestCase):
    """The type of an exception is the one of a Python error, and its message has a number."""

    def check(self, error_class, python_class, number, *args):
        """Raise the error, and check its type and its message."""
        with self.assertRaises(python_class) as raised:
            raise error_class(*args)
        self.assertIn(":ERROR {:d}: ".format(number), str(raised.exception))
        for arg in args:
            self.assertIn(arg, str(raised.exception))
        self.assertNotIn("{", str(raised.exception))

    # -----------------------------------------------------------------------

    def test_messages(self):
        for error_class, python_class, number in (
                (PluginConfigFileError, IOError, 4010),
                (PluginArchiveFileError, Exception, 4020),
                (PluginArchiveIOError, IOError, 4024),
                (PluginDuplicateError, IOError, 4030),
                (PluginKeyError, KeyError, 4060)):
            self.check(error_class, python_class, number)
            self.assertIn("plugin", str(error_class()).lower())

    # -----------------------------------------------------------------------

    def test_messages_with_what_was_wrong(self):
        for error_class, python_class, number in (
                (PluginSectionConfigFileError, ValueError, 4014),
                (PluginIdError, ValueError, 4040),
                (PluginFolderError, IOError, 4050),
                (CommandExecError, OSError, 4070),
                (CommandSystemError, OSError, 4075),
                (OptionKeyError, KeyError, 4080)):
            self.check(error_class, python_class, number, "given_value")
        self.check(PluginOptionConfigFileError, ValueError, 4016, "a_section", "an_option")

    # -----------------------------------------------------------------------

    def test_supported_systems(self):
        """The systems for which the plugin has a command are in the message."""
        self.assertIn("windows,linux", str(CommandSystemError("darwin", ["windows", "linux"])))
