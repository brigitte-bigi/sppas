"""
:filename: sppas.tests.config.test_settings.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The test of SPPAS settings.

.. _This file is part of SPPAS: https://sppas.org/
..
    -------------------------------------------------------------------------

     ######  ########  ########     ###     ######
    ##    ## ##     ## ##     ##   ## ##   ##    ##     the automatic
    ##       ##     ## ##     ##  ##   ##  ##            annotation
     ######  ########  ########  ##     ##  ######        and
          ## ##        ##        #########       ##        analysis
    ##    ## ##        ##        ##     ## ##    ##         of speech
     ######  ##        ##        ##     ##  ######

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
import unittest

from sppas.core.config.settings import sppasBaseSettings
from sppas.core.config.settings import sppasPathSettings
from sppas.core.config.settings import sppasGlobalSettings
from sppas.core.config.settings import sppasSymbolSettings
from sppas.core.config.settings import sppasSeparatorSettings
from sppas.core.config.settings import sppasAnnotationsSettings
from sppas.core.config.settings import sppasExtensionsSettings

# ---------------------------------------------------------------------------


class TestBaseSettings(unittest.TestCase):
    def test_init(self):
        settings = sppasBaseSettings()
        self.assertEqual(settings.__dict__, {})

    def test_enter(self):
        with sppasBaseSettings() as settings:
            self.assertEqual(settings.__dict__, {})

    def test_add_attribute(self):
        settings = sppasBaseSettings()
        settings.__dict__['key'] = 'value'
        self.assertEqual(settings.key, 'value')
        settings.new_key = 'new_value'
        self.assertEqual(settings.new_key, 'new_value')

# ---------------------------------------------------------------------------


class TestPathSettings(unittest.TestCase):
    def test_init(self):
        settings = sppasPathSettings()
        self.assertEqual(len(settings.__dict__), 21)
        self.assertEqual(settings._is_frozen, True)

    def test_enter(self):
        with sppasPathSettings() as settings:
            self.assertEqual(len(settings.__dict__), 21)

    def test_immutable(self):
        settings = sppasPathSettings()
        with self.assertRaises(AttributeError):
            settings.key = 'value'
        with self.assertRaises(AttributeError):
            del settings._is_frozen

    def test_set_resources(self):
        """The resources and the samples are modified, and the other paths still can't be."""
        settings = sppasPathSettings()
        folder = os.path.dirname(os.path.abspath(__file__))
        settings.set_resources(folder)
        self.assertEqual(settings.resources, folder)
        self.assertEqual(settings.samples, os.path.join(folder, "samples"))

        settings.resources = settings.basedir
        self.assertEqual(settings.get_resources(), settings.basedir)
        self.assertEqual(settings.get_samples(), os.path.join(settings.basedir, "samples"))

        with self.assertRaises(TypeError):
            settings.set_resources(None)
        with self.assertRaises(IOError):
            settings.set_resources(os.path.join(folder, "missing"))
        self.assertEqual(settings.resources, settings.basedir)
        with self.assertRaises(AttributeError):
            settings.samples = folder
        with self.assertRaises(AttributeError):
            settings.sppas = folder
        self.assertEqual(len(settings.__dict__), 21)

# ---------------------------------------------------------------------------


class TestGlobalSettings(unittest.TestCase):
    def test_init(self):
        settings = sppasGlobalSettings()
        self.assertEqual(settings.__name__, "sppas")
        self.assertEqual(len(settings.__dict__), 14)
        self.assertEqual(settings._is_frozen, True)

    def test_enter(self):
        with sppasGlobalSettings() as settings:
            self.assertEqual(len(settings.__dict__), 14)

    def test_immutable(self):
        settings = sppasGlobalSettings()
        with self.assertRaises(AttributeError):
            settings.key = 'value'
        with self.assertRaises(AttributeError):
            del settings.__name__

# ---------------------------------------------------------------------------


class TestSymbolSettings(unittest.TestCase):
    def test_init(self):
        settings = sppasSymbolSettings()
        self.assertEqual(settings.unk, "dummy")
        self.assertEqual(len(settings.__dict__), 5)
        self.assertEqual(settings._is_frozen, True)

    def test_enter(self):
        with sppasSymbolSettings() as settings:
            self.assertEqual(len(settings.__dict__), 5)

    def test_immutable(self):
        settings = sppasSymbolSettings()
        with self.assertRaises(AttributeError):
            settings.key = 'value'
        with self.assertRaises(AttributeError):
            del settings.unk

# ---------------------------------------------------------------------------


class TestSeparatorSettings(unittest.TestCase):
    def test_init(self):
        settings = sppasSeparatorSettings()
        print(settings.__dict__)
        self.assertEqual(settings.phonemes, "-")
        self.assertEqual(settings.syllables, ".")
        self.assertEqual(settings.variants, "|")
        self.assertEqual(settings._is_frozen, True)
        self.assertEqual(len(settings.__dict__), 4)

    def test_enter(self):
        with sppasSeparatorSettings() as settings:
            self.assertEqual(len(settings.__dict__), 4)

    def test_immutable(self):
        settings = sppasSeparatorSettings()
        with self.assertRaises(AttributeError):
            settings.key = 'value'
        with self.assertRaises(AttributeError):
            del settings.phonemes

# ---------------------------------------------------------------------------


class TestAnnotationSettings(unittest.TestCase):
    def test_init(self):
        settings = sppasAnnotationsSettings()
        print(settings.__dict__)
        self.assertEqual(settings.ok, 0)
        self.assertEqual(settings._is_frozen, True)
        self.assertEqual(len(settings.__dict__), 15)

    def test_enter(self):
        with sppasAnnotationsSettings() as settings:
            self.assertEqual(len(settings.__dict__), 15)

    def test_immutable(self):
        settings = sppasAnnotationsSettings()
        with self.assertRaises(AttributeError):
            settings.key = 'value'
        with self.assertRaises(AttributeError):
            del settings.ok

# ---------------------------------------------------------------------------


class TestExtensionsSettings(unittest.TestCase):
    def test_init(self):
        settings = sppasExtensionsSettings()
        print(settings.__dict__)
        self.assertEqual(settings.audio_extension, ".wav")
        self.assertEqual(settings._is_frozen, True)
        self.assertEqual(len(settings.__dict__), 8)

    def test_enter(self):
        with sppasExtensionsSettings() as settings:
            self.assertEqual(len(settings.__dict__), 8)

    def test_immutable(self):
        settings = sppasExtensionsSettings()
        with self.assertRaises(AttributeError):
            settings.key = 'value'
        with self.assertRaises(AttributeError):
            del settings.audio_extension
