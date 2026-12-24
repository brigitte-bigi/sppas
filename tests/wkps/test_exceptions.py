# -*- coding: UTF-8 -*-
"""
:filename: tests.wkps.test_exceptions.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the exceptions of the package wkps.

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

import gettext
import unittest

from sppas.core.config import paths
from sppas.src.wkps import wkpexc
from sppas.src.wkps.fileref import sppasRefAttribute

# ---------------------------------------------------------------------------


class TestExceptions(unittest.TestCase):
    """The type, the number and the message of the exceptions."""

    # name of the exception, its python type, its number and its arguments
    EXPECTED = (
        ("FileOSError", OSError, 9010, ("name1",)),
        ("FileTypeError", TypeError, 9012, ("name1",)),
        ("PathTypeError", TypeError, 9014, ("name1",)),
        ("FileAttributeError", AttributeError, 9020, ("name1", "name2")),
        ("FileRootValueError", ValueError, 9030, ("name1", "name2")),
        ("FilesMatchingValueError", ValueError, 9032, ("name1", "name2")),
        ("FileAddValueError", ValueError, 9034, ("name1",)),
        ("FileRemoveValueError", ValueError, 9036, ("name1",)),
        ("FileLockedError", IOError, 9040, ("name1",)),
        ("FileIdValueError", ValueError, 9060, ()),
        ("AttributeIdValueError", ValueError, 9062, ("name1",)),
        ("AttributeTypeValueError", ValueError, 9064, ("name1", "name2")),
        ("WkpExtensionError", IOError, 9110, ("name1",)),
        ("WkpFileError", IOError, 9120, ("name1",)),
        ("WkpIdValueError", ValueError, 9160, ("name1",)),
        ("WkpExportValueError", ValueError, 9162, ("name1",)),
        ("WkpNameError", ValueError, 9164, ("name1",)),
        ("WkpExportBlankError", IndexError, 9180, ()),
        ("WkpDeleteBlankError", IndexError, 9182, ()),
        ("WkpRenameBlankError", IndexError, 9184, ()),
        ("WkpSaveBlankError", IndexError, 9186, ())
    )

    def test_exceptions(self):
        for name, python_type, number, args in self.EXPECTED:
            with self.subTest(name=name):
                e = getattr(wkpexc, name)(*args)
                self.assertIsInstance(e, python_type)
                self.assertIn(":ERROR {:d}:".format(number), str(e))
                self.assertGreater(len(str(e)), 30)
                for arg in args:
                    self.assertIn(arg, str(e))

    # -----------------------------------------------------------------------

    def test_message_of_identifier(self):
        """The message says which characters are accepted in the identifier of an attribute."""
        with self.assertRaises(wkpexc.AttributeIdValueError) as context:
            sppasRefAttribute("spk-left")
        self.assertIn("spk-left", str(context.exception))
        for lang, expected in (("en", "only letters a-z, A-Z and numbers 0-9"),
                               ("fr", "uniquement des lettres de a à z, sans accent, et des chiffres")):
            message = gettext.translation("wkps", paths.po, [lang]).gettext(":ERROR 9062: ")
            self.assertIn("{ident}", message)
            self.assertIn("2", message)
            self.assertIn("20", message)
            self.assertIn(expected, message)

    # -----------------------------------------------------------------------

    def test_all_are_tested(self):
        defined = [name for name in vars(wkpexc) if name.endswith("Error")]
        self.assertEqual(sorted(defined), sorted(expected[0] for expected in self.EXPECTED))
