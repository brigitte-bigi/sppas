"""
:filename: tests.plugins.test_plugin.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the data structure of one plugin.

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

import json
import os
import shlex
import sys
import unittest
from unittest import mock

import sppas.src.plugins.plugin
from sppas.core.coreutils import IOExtensionError
from sppas.core.coreutils import u
from sppas.src.plugins.plugin import sppasPluginParam
from sppas.src.plugins.pluginsexc import CommandExecError
from sppas.src.plugins.pluginsexc import CommandSystemError
from sppas.src.plugins.pluginsexc import OptionKeyError
from sppas.src.plugins.pluginsexc import PluginConfigFileError
from sppas.src.plugins.pluginsexc import PluginOptionConfigFileError
from sppas.src.plugins.pluginsexc import PluginSectionConfigFileError
from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestPluginParam(unittest.TestCase):

    def setUp(self):
        self.param = sppasPluginParam(DATA, "plugin.json")

    def test_getters(self):
        self.assertEqual(self.param.get_key(), "pluginid")
        self.assertEqual(self.param.get_name(), "The Plugin Name")
        self.assertEqual(self.param.get_descr(), "Performs something on some files.")
        self.assertEqual(self.param.get_icon(), "")

        opt = self.param.get_options()
        self.assertEqual(len(opt), 3)

        self.assertEqual(opt[0].get_key(), "-b")
        self.assertEqual(opt[1].get_key(), "--show-progress")
        self.assertEqual(opt[2].get_key(), "-i")
        self.assertEqual(opt[2].get_value(), u('C:\\Windows'))

# ---------------------------------------------------------------------------


class TestPluginConfig(FolderTestCase):
    """The configuration of a plugin, written in the folder of the test."""

    def config(self, **kwargs):
        """Return a configuration, with the given items; the ones which are None are removed."""
        content = {"id": "say", "name": "Say", "descr": "It says.", "icon": "say.png",
                   "commands": {"windows": "$PY", "macos": "$PY", "linux": "$PY"},
                   "options": [{"id": "input", "type": "file", "value": "input"},
                               {"id": "-b", "type": "bool", "value": True, "text": "A choice"},
                               {"id": "-n", "type": "int", "value": 3}]}
        content.update(kwargs)
        return {key: content[key] for key in content if content[key] is not None}

    # -----------------------------------------------------------------------

    def load(self, folder="", **kwargs):
        """Write a configuration in a folder, and return the parameters of the plugin."""
        directory = self.path_of(folder)
        os.makedirs(directory, exist_ok=True)
        self.write(json.dumps(self.config(**kwargs), ensure_ascii=False), os.path.join(folder, "say.json"))
        return sppasPluginParam(directory, "say.json")

    # -----------------------------------------------------------------------

    def command(self, text, folder=""):
        """Return the arguments of the command of a plugin, once it is loaded."""
        param = self.load(folder, commands={"windows": text, "macos": text, "linux": text})
        return shlex.split(param.get_command())

    # -----------------------------------------------------------------------

    def test_getters(self):
        param = self.load()
        self.assertEqual(self.path_of(""), param.get_directory())
        self.assertEqual("say", param.get_key())
        self.assertEqual("Say", param.get_name())
        self.assertEqual("It says.", param.get_descr())
        self.assertEqual("say.png", param.get_icon())
        self.assertEqual(["input", "-b", "-n"], [option.get_key() for option in param.get_options()])
        self.assertEqual(["input", True, 3], [option.get_value() for option in param.get_options()])
        self.assertEqual(["", "A choice", ""], [option.get_text() for option in param.get_options()])

    # -----------------------------------------------------------------------

    def test_optional_items(self):
        """Only the identifier, the commands and the options are required, and the identifier of an option."""
        param = self.load(name=None, descr=None, icon=None)
        self.assertEqual(("", "", ""), (param.get_name(), param.get_descr(), param.get_icon()))
        option = self.load(options=[{"id": "-n"}]).get_option_from_key("-n")
        self.assertEqual(("str", "", ""), (option.get_type(), option.get_value(), option.get_text()))

    # -----------------------------------------------------------------------

    def test_missing_items(self):
        """The error gives the name of what is missing."""
        for name in ("id", "commands", "options"):
            with self.assertRaises(PluginSectionConfigFileError) as raised:
                self.load(**{name: None})
            self.assertIn(name, str(raised.exception))

        with self.assertRaises(PluginOptionConfigFileError) as raised:
            self.load(options=[{"type": "int", "value": 3}])
        self.assertEqual(str(PluginOptionConfigFileError("options", "id")), str(raised.exception))

    # -----------------------------------------------------------------------

    def test_wrong_file(self):
        with self.assertRaises(PluginConfigFileError):
            sppasPluginParam(self.folder, "unknown.json")
        self.write("[plugin]", "say.ini")
        with self.assertRaises(IOExtensionError):
            sppasPluginParam(self.folder, "say.ini")

    # -----------------------------------------------------------------------

    def test_encoding(self):
        """The file is read in UTF-8, whatever the encoding of the system."""
        def system_open(filename, mode="r", encoding="latin-1"):
            return open(filename, mode, encoding=encoding)

        with mock.patch.object(sppas.src.plugins.plugin, "open", system_open, create=True):
            self.assertEqual("Phonèmes", self.load(name="Phonèmes").get_name())

    # -----------------------------------------------------------------------

    def test_options(self):
        param = self.load()
        param.get_option_from_key("-n").set_value("5")
        self.assertEqual(5, param.get_options()[2].get_value())
        with self.assertRaises(OptionKeyError) as raised:
            param.get_option_from_key("-x")
        self.assertIn("-x", str(raised.exception))

        options = param.get_options()[:1]
        param.set_options(options)
        self.assertEqual(options, param.get_options())

    # -----------------------------------------------------------------------

    def test_parse_and_reset(self):
        """Parse again restores what the file has, and only once."""
        param = self.load()
        param.reset()
        self.assertIsNone(param.get_key())
        self.assertEqual(("", "", "", ""),
                         (param.get_name(), param.get_descr(), param.get_icon(), param.get_command()))
        self.assertEqual([], param.get_options())
        param.parse()
        param.parse()
        self.assertEqual("say", param.get_key())
        self.assertEqual(3, len(param.get_options()))

    # -----------------------------------------------------------------------

    def test_command_of_the_system(self):
        commands = {"windows": "$PY -w", "macos": "$PY -m", "linux": "$PY -l"}
        for system, expected in (("Windows", "-w"), ("CYGWIN_NT-10.0", "-w"), ("Darwin", "-m"), ("Linux", "-l")):
            with mock.patch("platform.system", return_value=system):
                command = self.load(commands=commands).get_command()
            self.assertEqual([sys.executable, expected], shlex.split(command))

        for system, name in (("Windows", "windows"), ("Darwin", "macos"), ("Linux", "linux")):
            others = {key: commands[key] for key in commands if key != name}
            with mock.patch("platform.system", return_value=system):
                with self.assertRaises(CommandSystemError) as raised:
                    self.load(commands=others)
            self.assertIn(system.lower(), str(raised.exception))
            self.assertIn(",".join(others), str(raised.exception))

    # -----------------------------------------------------------------------

    def test_unknown_command(self):
        with self.assertRaises(CommandExecError) as raised:
            self.command("not_a_command_of_this_system -i")
        self.assertIn("not_a_command_of_this_system", str(raised.exception))

    # -----------------------------------------------------------------------

    def test_folder_in_the_command(self):
        """The folder of the plugin can have any character, and be between quotes in the command."""
        for folder in ("say", "my plugins", "l'outil", "a (1) & b", "C:\\SPPAS\\my plugins"):
            script = os.path.join(self.path_of(folder), "") + "/run.py"
            for text in ("$PY PLUGIN_PATH/run.py -m PLUGIN_PATH/run.py",
                         '$PY "PLUGIN_PATH/run.py" -m PLUGIN_PATH/run.py'):
                self.assertEqual([sys.executable, script, "-m", script], self.command(text, folder))
        self.assertEqual([sys.executable, self.path_of(os.path.join("my plugins", "run.py"))],
                         self.command("$PY 'PLUGIN_PATHrun.py'", "my plugins"))

    # -----------------------------------------------------------------------

    def test_python_in_the_command(self):
        """The name of the interpreter can have a space, or the separators of Windows."""
        for name in ("my python", "C:\\my python\\python.exe"):
            python = self.path_of(name)
            os.symlink(sys.executable, python)
            with mock.patch.object(sys, "executable", python):
                self.assertEqual([python, "-V"], self.command("$PY -V"))
