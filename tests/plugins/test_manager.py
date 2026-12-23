"""
:filename: sppas.src.plugins.test.test_manager.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test of the plugins manager.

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
import os
import json
import shutil
import tempfile
import zipfile
from unittest import mock

from sppas.core.config import paths
from sppas.core.coreutils import info

import sppas.src.plugins.manager
from sppas.src.plugins.manager import sppasPluginsManager
from sppas.src.plugins.pluginsexc import PluginArchiveFileError
from sppas.src.plugins.pluginsexc import PluginArchiveIOError
from sppas.src.plugins.pluginsexc import PluginConfigFileError
from sppas.src.plugins.pluginsexc import PluginDuplicateError
from sppas.src.plugins.pluginsexc import PluginFolderError
from sppas.src.plugins.pluginsexc import PluginIdError
from sppas.src.plugins.pluginsexc import PluginKeyError
from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
soxplugin = os.path.join(DATA, "soxplugintest.zip")
sample = os.path.join(paths.samples, "samples-eng", "oriana1.wav")

# ---------------------------------------------------------------------------


class TestPluginsManager(unittest.TestCase):

    def setUp(self):
        self.manager = sppasPluginsManager()

    def test_all(self):

        # some plugins are already installed in the package of SPPAS
        plg = 2   # audioseg is now distributed with the release
        self.assertEqual(plg, len(self.manager.get_plugin_ids()))

        # Install a plugin
        soxid = self.manager.install(soxplugin, "SoX")
        self.assertEqual(plg+1, len(self.manager.get_plugin_ids()))

        # Use it!
        output = sample.replace('.wav', '-converted.wav')
        p = self.manager.get_plugin(soxid)
        message = self.manager.run_plugin(soxid, [sample])

        # Delete it...
        self.manager.delete(soxid)
        self.assertEqual(plg, len(self.manager.get_plugin_ids()))

        # Test result of the run
        self.assertGreater(len(message), 0)
        self.assertTrue(os.path.exists(output))
        os.remove(output)

# ---------------------------------------------------------------------------


class PathsForTests:
    """The paths of SPPAS, where the folder of the plugins is the one of a test."""

    plugins = ""

# ---------------------------------------------------------------------------


def write_script(folder: str, name: str, content: str) -> str:
    """Write a script in the folder of a test, and return its name."""
    script = os.path.join(folder, name)
    with open(script, "w", encoding="utf-8") as fp:
        fp.write(content)
    return script

# ---------------------------------------------------------------------------


class TestPluginOnFile(unittest.TestCase):
    """A plugin applied on one file.

    The plugin is installed in a folder of the test. Its command is the
    interpreter which runs the tests: the file it is applied on is a script.

    """

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test_plugins_manager_")
        PathsForTests.plugins = self.folder
        self.paths = mock.patch.object(sppas.src.plugins.manager, "paths", PathsForTests)
        self.paths.start()
        os.mkdir(os.path.join(self.folder, "say"))
        config = {"id": "say", "name": "Say", "descr": "", "icon": "",
                  "commands": {"windows": "$PY", "macos": "$PY", "linux": "$PY"},
                  "options": [{"id": "input", "type": "file", "value": "input", "text": ""}]}
        with open(os.path.join(self.folder, "say", "say.json"), "w", encoding="utf-8") as fp:
            json.dump(config, fp)
        self.manager = sppasPluginsManager()

    def tearDown(self):
        self.paths.stop()
        shutil.rmtree(self.folder, ignore_errors=True)

    # -----------------------------------------------------------------------

    def test_what_the_plugin_said_and_its_code(self):
        """What the plugin wrote on its error output, and the code it returned."""
        script = write_script(self.folder, "speaks.py", "import sys\nsys.stderr.write('hello')\nsys.exit(3)\n")
        self.assertEqual(("hello", 3), self.manager.run_plugin_on_file("say", script))

    # -----------------------------------------------------------------------

    def test_a_plugin_which_says_nothing(self):
        """A plugin which wrote nothing is said to have done its task."""
        script = write_script(self.folder, "silent.py", "pass\n")
        self.assertEqual((info(4015, "plugins"), 0), self.manager.run_plugin_on_file("say", script))

    # -----------------------------------------------------------------------

    def test_a_string_value_is_given_as_it_is(self):
        """A string value is given to the plugin as it is, even a character the shell would interpret."""
        os.mkdir(os.path.join(self.folder, "repeat"))
        config = {"id": "repeat", "name": "Repeat", "descr": "", "icon": "",
                  "commands": {"windows": "$PY", "macos": "$PY", "linux": "$PY"},
                  "options": [{"id": "input", "type": "file", "value": "input", "text": ""},
                              {"id": "-s", "type": "string", "value": "*", "text": ""}]}
        with open(os.path.join(self.folder, "repeat", "repeat.json"), "w", encoding="utf-8") as fp:
            json.dump(config, fp)
        self.manager.append("repeat")
        script = write_script(self.folder, "repeats.py", "import sys\nsys.stderr.write(' '.join(sys.argv[1:]))\n")
        self.assertEqual(("-s *", 0), self.manager.run_plugin_on_file("repeat", script))

    # -----------------------------------------------------------------------

    def test_an_unknown_plugin(self):
        """No plugin has that identifier."""
        script = write_script(self.folder, "silent.py", "pass\n")
        with self.assertRaises(PluginIdError) as raised:
            self.manager.run_plugin_on_file("nobody", script)
        self.assertIn("nobody", str(raised.exception))

    # -----------------------------------------------------------------------

    def test_a_list_of_files_is_applied_file_by_file(self):
        """Applied on a list of files, the plugin says, for each file, what it says applied on that file."""
        speaks = write_script(self.folder, "speaks.py", "import sys\nsys.stderr.write('hello')\nsys.exit(3)\n")
        silent = write_script(self.folder, "silent.py", "pass\n")
        expected = ""
        for script in (speaks, silent):
            expected += info(4010, "plugins").format(filename=script) + "\n"
            expected += self.manager.run_plugin_on_file("say", script)[0] + "\n"
        self.assertEqual(expected, self.manager.run_plugin("say", [speaks, silent]))

# ---------------------------------------------------------------------------


class PluginsTestCase(FolderTestCase):
    """The folder of the plugins is in the temporary folder, and its name has a space.

    The plugin of the tests writes the arguments it receives on its error
    output.

    """

    SCRIPT = "import json, sys\nsys.stderr.write(json.dumps(sys.argv[1:]))\n"

    def setUp(self):
        super(PluginsTestCase, self).setUp()
        self.plugins = self.path_of("my plugins")
        patcher = mock.patch.object(PathsForTests, "plugins", self.plugins)
        patcher.start()
        self.addCleanup(patcher.stop)
        patcher = mock.patch.object(sppas.src.plugins.manager, "paths", PathsForTests)
        patcher.start()
        self.addCleanup(patcher.stop)

    # -----------------------------------------------------------------------

    def config(self, plugin_id, options=()):
        """Return the content of the configuration file of a plugin."""
        command = "$PY PLUGIN_PATH/run.py"
        return json.dumps({"id": plugin_id, "options": options,
                           "commands": {"windows": command, "macos": command, "linux": command}})

    # -----------------------------------------------------------------------

    def add_plugin(self, plugin_id, *options):
        """Write a plugin in the folder of the plugins; its folder has the name of its identifier."""
        os.makedirs(os.path.join(self.plugins, plugin_id))
        self.write(self.config(plugin_id, options), os.path.join("my plugins", plugin_id, "plugin.json"))
        self.write(self.SCRIPT, os.path.join("my plugins", plugin_id, "run.py"))

# ---------------------------------------------------------------------------


class TestPluginsFolder(PluginsTestCase):
    """The plugins which are loaded, installed and deleted."""

    def archive(self, plugin_id="say", name="say.zip"):
        """Write the archive of a plugin, and return its name."""
        with zipfile.ZipFile(self.path_of(name), "w") as archive:
            archive.writestr("plugin.json", self.config(plugin_id))
            archive.writestr("run.py", self.SCRIPT, compress_type=zipfile.ZIP_DEFLATED)
        return self.path_of(name)

    # -----------------------------------------------------------------------

    def test_the_folder_is_created(self):
        manager = sppasPluginsManager()
        self.assertTrue(os.path.isdir(self.plugins))
        self.assertEqual(self.plugins, manager.get_plugins_path())
        self.assertEqual([], manager.get_plugin_ids())

    # -----------------------------------------------------------------------

    def test_the_folder_cannot_be_created(self):
        """The error is in the log, and there is no plugin."""
        self.write("a file", "my plugins")
        with mock.patch("os.path.exists", return_value=False):
            with self.assertLogs(level="ERROR") as logs:
                manager = sppasPluginsManager()
        self.assertIn(self.plugins, logs.output[0])
        self.assertEqual([], manager.get_plugin_ids())

    # -----------------------------------------------------------------------

    def test_load(self):
        """A plugin which can't be loaded does not prevent the others from being loaded."""
        self.add_plugin("one")
        self.add_plugin("two")
        os.mkdir(os.path.join(self.plugins, "empty"))
        self.write("a file", os.path.join("my plugins", "README.txt"))
        with self.assertLogs(level="ERROR") as logs:
            manager = sppasPluginsManager()
        self.assertIn("empty", "".join(logs.output))
        self.assertIn(str(PluginConfigFileError()), "".join(logs.output))
        self.assertNotIn("README", "".join(logs.output))
        self.assertEqual(["one", "two"], sorted(manager.get_plugin_ids()))
        self.assertEqual("one", manager.get_plugin("one").get_key())
        self.assertIsNone(manager.get_plugin("three"))

    # -----------------------------------------------------------------------

    def test_append(self):
        manager = sppasPluginsManager()
        self.add_plugin("one")
        self.assertEqual("one", manager.append("one"))
        with self.assertRaises(PluginKeyError):
            manager.append("one")
        with self.assertRaises(PluginFolderError) as raised:
            manager.append("unknown")
        self.assertIn("unknown", str(raised.exception))

        # The configuration file has to be directly in the folder.
        os.makedirs(os.path.join(self.plugins, "empty", "data"))
        self.write(self.config("two"), os.path.join("my plugins", "empty", "data", "plugin.json"))
        with self.assertRaises(PluginConfigFileError):
            manager.append("empty")
        self.assertEqual(["one"], manager.get_plugin_ids())

    # -----------------------------------------------------------------------

    def test_append_with_windows(self):
        """The separators are doubled in the folder of the plugin."""
        manager = sppasPluginsManager()
        self.add_plugin("one")
        with mock.patch.object(sppas.src.plugins.manager, "sys", mock.Mock(platform="win32")):
            manager.append("one")
        self.assertEqual(os.path.join(self.plugins, "one").replace(os.sep, os.sep + os.sep),
                         manager.get_plugin("one").get_directory())
        self.assertEqual(("[]", 0), manager.run_plugin_on_file("one", self.path_of("audio.wav")))

    # -----------------------------------------------------------------------

    def test_install_and_delete(self):
        manager = sppasPluginsManager()
        self.assertEqual("say", manager.install(self.archive(), "Say it"))
        self.assertEqual(["__init__.py", "plugin.json", "run.py"],
                         sorted(os.listdir(os.path.join(self.plugins, "Say it"))))
        self.assertEqual(["say"], manager.get_plugin_ids())
        self.assertEqual(("[]", 0), manager.run_plugin_on_file("say", self.write("content")))

        manager.delete("say")
        self.assertEqual([], os.listdir(self.plugins))
        self.assertEqual([], manager.get_plugin_ids())
        with self.assertRaises(PluginIdError) as raised:
            manager.delete("say")
        self.assertIn("say", str(raised.exception))

    # -----------------------------------------------------------------------

    def test_install_errors(self):
        """Nothing is added, and nothing is changed in the plugin which is already installed."""
        manager = sppasPluginsManager()
        with self.assertRaises(PluginArchiveFileError):
            manager.install(self.write("not an archive"), "Say")
        self.assertEqual([], os.listdir(self.plugins))

        archive = self.archive()
        manager.install(archive, "Say")
        with self.assertRaises(PluginDuplicateError):
            manager.install(archive, "Say")
        with self.assertRaises(PluginKeyError):
            manager.install(archive, "Other")
        self.assertEqual(["Say"], os.listdir(self.plugins))
        self.assertEqual(["say"], manager.get_plugin_ids())
        self.assertEqual(3, len(os.listdir(os.path.join(self.plugins, "Say"))))

    # -----------------------------------------------------------------------

    def test_install_a_damaged_archive(self):
        """Nothing remains of the plugin, so that a good archive can be installed after."""
        with open(self.archive(), "rb") as fd:
            content = fd.read()
        manager = sppasPluginsManager()

        # A wrong character in a file which is not compressed, then a wrong
        # beginning of the one which is compressed.
        stored = content.replace(b"PLUGIN_PATH", b"PLUGIN-PATH", 1)
        start = content.index(b"run.py") + len(b"run.py")
        compressed = content[:start] + b"\xff" * 5 + content[start + 5:]
        for damaged in (stored, compressed):
            with self.assertRaises(PluginArchiveIOError):
                manager.install(self.write(damaged, "damaged.zip"), "Say")
            self.assertEqual([], os.listdir(self.plugins))

        self.assertEqual("say", manager.install(self.path_of("say.zip"), "Say"))

# ---------------------------------------------------------------------------


class TestPluginArguments(PluginsTestCase):
    """The arguments a plugin receives, when it is applied on a file."""

    def received(self, option, value=None, name="audio.wav"):
        """Return the arguments the plugin received, its options being the input file and the given one.

        They are the same whether the command is executed by a shell or,
        like with Windows, without it.

        """
        self.add_plugin("say", {"id": "input", "type": "file", "value": "input"}, option)
        received = list()
        for system in ("Linux", "Windows"):
            with mock.patch("platform.system", return_value=system):
                manager = sppasPluginsManager()
                if value is not None:
                    manager.get_plugin("say").get_option_from_key(option["id"]).set_value(value)
                said, status = manager.run_plugin_on_file("say", self.path_of(name))
            self.assertEqual(0, status, said)
            received.append(json.loads(said))
        shutil.rmtree(os.path.join(self.plugins, "say"))
        self.assertEqual(received[0], received[1])
        self.assertEqual(self.path_of(name), received[0][0])
        return received[0][1:]

    # -----------------------------------------------------------------------

    def test_names_of_files(self):
        """The name of a file can have any character."""
        for name in ("audio", "l'été", "a b", 'the "best"', "a;b & $HOME (1)", "it's `a` \\ 'test'"):
            filename = name + ".wav"
            self.assertEqual([self.path_of(name + "-new.wav")],
                             self.received({"id": "output", "type": "str", "value": "-new.wav"}, name=filename))
            self.assertEqual(["-i", self.path_of(filename)],
                             self.received({"id": "-i", "type": "file", "value": "input"}, name=filename))

    # -----------------------------------------------------------------------

    def test_types(self):
        for option_type, value, expected in (
                ("str", "l'été d'une ville", ["-o", "l'été d'une ville"]),
                ("str", "$HOME", ["-o", "$HOME"]),
                ("str", "", []),
                ("filename", "l'été.txt", ["-o", "l'été.txt"]),
                ("filepath", "C:\\Windows", ["-o", "C:\\Windows"]),
                ("int", 16, ["-o", "16"]),
                ("float", 0.5, ["-o", "0.5"]),
                ("bool", True, ["-o"]),
                ("bool", False, [])):
            option = {"id": "-o", "type": option_type, "value": value}
            self.assertEqual(expected, self.received(option), option)
            # The same with a value which is set once the plugin is loaded
            option["value"] = ""
            self.assertEqual(expected, self.received(option, value), option)

    # -----------------------------------------------------------------------

    def test_several_arguments(self):
        """The value of "options" is several arguments, and the one of "output" can be empty."""
        self.assertEqual(["-b", "16", "-t", "a b"],
                         self.received({"id": "options", "type": "str", "value": "-b 16 -t 'a b' "}))
        self.assertEqual(["x"], self.received({"id": "options", "type": "str", "value": "x"}))
        self.assertEqual([self.path_of("audio2")], self.received({"id": "output", "type": "str", "value": "2"}))
        self.assertEqual([], self.received({"id": "options", "type": "str", "value": ""}))
        self.assertEqual([], self.received({"id": "output", "type": "str", "value": ""}))

    # -----------------------------------------------------------------------

    def test_the_plugin_is_not_executed(self):
        """What went wrong is said, and there is no code."""
        self.add_plugin("say")
        manager = sppasPluginsManager()
        with mock.patch("subprocess.run", side_effect=OSError("no process")):
            self.assertEqual(("no process", None), manager.run_plugin_on_file("say", self.path_of("audio.wav")))

    # -----------------------------------------------------------------------

    def test_progress(self):
        """The progress has the name of the plugin, then the one of each file and what is done."""
        self.add_plugin("say")
        manager = sppasPluginsManager()
        progress = mock.Mock()
        manager.set_progress(progress)
        manager.run_plugin("say", [self.path_of("a.wav"), self.path_of("b.wav")])
        self.assertEqual([mock.call.set_header("say"), mock.call.update(0, ""),
                          mock.call.set_text("a.wav (1/2)"), mock.call.set_fraction(0.5),
                          mock.call.set_text("b.wav (2/2)"), mock.call.set_fraction(1.0),
                          mock.call.update(1, info(4020, "plugins") + "\n")], progress.mock_calls)

    # -----------------------------------------------------------------------

    def test_run_an_unknown_plugin(self):
        with self.assertRaises(PluginIdError) as raised:
            sppasPluginsManager().run_plugin("nobody", [])
        self.assertIn("nobody", str(raised.exception))
