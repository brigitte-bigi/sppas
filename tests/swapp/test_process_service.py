# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_process_service.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the service of the long processes of swapp.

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

    The numbers are the ones of the tests of the dossier of the service:
    sppas/ui/swapp/services/process/process.html. The files of the processes
    are written in a temporary folder.

"""

import json
import os
import re
import tempfile
import threading
import time
import unittest
from unittest import mock

from whakerpy.htmlmaker import HTMLNode

from sppas.core.config import cfg
from sppas.core.config import paths
from sppas.core.coreutils import sppasBaseProgress
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.app_convert.convert_maker import swappConvertResponseRecipe
from sppas.ui.swapp.app_dashboard.dashboard_maker import swappDashboardResponseRecipe
from sppas.ui.swapp.app_test import tests_page_process
from sppas.ui.swapp.app_test.tests_model import swappTestsModel
from sppas.ui.swapp.app_test.tests_page_process import swappTestProcessResponseRecipe
from sppas.ui.swapp.pages.configuration_maker import swappConfigurationResponseRecipe
from sppas.ui.swapp.pages.configuration_maker import MSG_DURATIONS_REFUSED
from sppas.ui.swapp.pages.configuration_maker import MSG_SAVED
from sppas.ui.swapp.services.process import process_dialog
from sppas.ui.swapp.services.process import process_file
from sppas.ui.swapp.services.process import swappProcess
from sppas.ui.swapp.services.process import swappProcessFile
from sppas.ui.swapp.services.process import swappProcessManager
from sppas.ui.swapp.services.process import swappProcessSettings
from sppas.ui.swapp.services.process import PROCESS_FIELD
from sppas.ui.swapp.services.process import PROGRESS_EVENT

# ---------------------------------------------------------------------------

LABEL = "The conversion"
FORM_ID = "form_for_tests"
NOT_A_PROCESS = ("", "/tmp/sppas_process_x.json", "../sppas_process_x.json",
                 "sppas_convert_x.json", "sppas_process_x.txt")

# ---------------------------------------------------------------------------


class ProcessTestCase(unittest.TestCase):
    """The files of the processes are in a temporary folder, and what is performed waits to be told to end."""

    def setUp(self):
        _folder = tempfile.TemporaryDirectory()
        self.addCleanup(_folder.cleanup)
        _logs = mock.patch.dict(paths.__dict__, {"logs": _folder.name})
        _logs.start()
        self.addCleanup(_logs.stop)
        self.folder = _folder.name
        self.__settings = {name: getattr(swapp_settings, name) for name in
                           ("process_question_interval", "process_moment_interval", "process_interrupted_after")}
        self.addCleanup(self.__restore)
        self.to_end = threading.Event()
        self.started = list()

    # -----------------------------------------------------------------------

    def tearDown(self):
        self.to_end.set()
        for _process in self.started:
            self.wait_for_the_end(_process)

    # -----------------------------------------------------------------------

    def __restore(self):
        for name, value in self.__settings.items():
            swapp_settings.set(name, value)

    # -----------------------------------------------------------------------

    def perform(self, progress=None):
        """What a process performs: it says where it stands, then waits to be told to end."""
        progress.set_header("Step")
        progress.set_text("File 1 of 2")
        progress.set_fraction(50)
        self.to_end.wait(10.)

    # -----------------------------------------------------------------------

    def start(self, target=None):
        """Start a process, which has said where it stands (swappProcess)."""
        if target is None:
            target = self.perform
        _process = swappProcess.start(target, ())
        self.started.append(_process)
        if target == self.perform:
            self.wait_until(lambda: _process.read()[0] == 50)
        return _process

    # -----------------------------------------------------------------------

    def wait_until(self, condition, seconds=10.):
        """Wait until the condition is true, and fail if it does not become true."""
        _end = time.time() + seconds
        while condition() is False:
            if time.time() > _end:
                self.fail("What was waited for did not happen.")
            time.sleep(0.01)

    # -----------------------------------------------------------------------

    def wait_for_the_end(self, process):
        """Wait until the process has ended."""
        self.wait_until(lambda: process.read()[3] is True)

    # -----------------------------------------------------------------------

    def write_moment(self, seconds, finished=False):
        """Write the file of a process whose moment is as old as the given seconds, and return its name."""
        _name = swappProcessFile.create().get_name()
        with open(os.path.join(self.folder, _name), "w", encoding="utf-8") as fp:
            json.dump({"percent": 30, "header": "Step", "text": "", "finished": finished,
                       "moment": time.time() - seconds}, fp)
        return _name

    # -----------------------------------------------------------------------

    @staticmethod
    def dialog_of(process, label=LABEL):
        """Return the dialog of the process (swappProgressDialog)."""
        return swappProcessManager("main", FORM_ID).container(process.get_name(), label)

# ---------------------------------------------------------------------------


class TestProcessFile(ProcessTestCase):
    """swappProcessFile: the file in which it is written where a process stands."""

    def test_te1_the_name_is_judged(self):
        """TE1. A name with a path, of another pattern or of another extension, is refused."""
        for name in NOT_A_PROCESS:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    swappProcessFile(name)

    # -----------------------------------------------------------------------

    def test_te2_names_of_the_same_moment(self):
        """TE2. Files made at the same moment have different names."""
        _names = list()
        _barrier = threading.Barrier(12)

        def _create():
            _barrier.wait()
            _names.append(swappProcessFile.create().get_name())

        _threads = [threading.Thread(target=_create) for _i in range(12)]
        for _thread in _threads:
            _thread.start()
        for _thread in _threads:
            _thread.join()
        self.assertEqual(12, len(set(_names)))
        self.assertEqual(sorted(_names), sorted(os.listdir(self.folder)))

    # -----------------------------------------------------------------------

    def test_te3_never_half_written(self):
        """TE3. A file read again and again while it is written is never half written."""
        _file = swappProcessFile.create()
        _text = "x" * 20000

        def _write():
            for _percent in range(100):
                _file.write(_percent, "Step", _text, False)

        _thread = threading.Thread(target=_write)
        _file.write(0, "Step", _text, False)
        _thread.start()
        _reader = swappProcessFile(_file.get_name())
        while _thread.is_alive() is True:
            _percent, _header, _read, _finished = _reader.read()
            self.assertEqual(("Step", _text, False), (_header, _read, _finished))
        _thread.join()
        self.assertEqual(99, _reader.read()[0])

    # -----------------------------------------------------------------------

    def test_nothing_was_written(self):
        """A process nothing was written for has ended, and has no moment."""
        _file = swappProcessFile("sppas_process_none.json")
        self.assertEqual((100, "", "", True), _file.read())
        self.assertEqual(0., _file.get_moment())

    # -----------------------------------------------------------------------

    def test_the_moment_only(self):
        """Writing the moment leaves the rest unchanged, and nothing is written once the process has ended."""
        _file = swappProcessFile.create()
        _file.write(20, "Step", "text", False)
        _before = _file.get_moment()
        time.sleep(0.02)
        _file.write_moment()
        self.assertGreater(_file.get_moment(), _before)
        self.assertEqual((20, "Step", "text", False), _file.read())

        _file.write(100, "Step", "text", True)
        _before = _file.get_moment()
        time.sleep(0.02)
        _file.write_moment()
        self.assertEqual(_before, _file.get_moment())

    # -----------------------------------------------------------------------

    def test_te22_a_file_which_cannot_be_replaced(self):
        """TE22. Refused once, the writing is done again; refused always, the file holds what it held."""
        _file = swappProcessFile.create()
        with mock.patch.object(process_file.os, "replace", side_effect=self.__refuse_once(os.replace)):
            _file.write(10, "Step", "", False)
        self.assertEqual(10, _file.read()[0])

        with mock.patch.object(process_file.os, "replace", side_effect=PermissionError("used")), \
                mock.patch.object(swappProcessFile, "PAUSE", 0.):
            _file.write(20, "Step", "", False)
            _file.write_moment()
        self.assertEqual(10, _file.read()[0])

    # -----------------------------------------------------------------------

    @staticmethod
    def __refuse_once(replace):
        """Return a function which replaces a file, except the first time it is called."""
        _calls = list()

        def _replace(source, destination):
            _calls.append(source)
            if len(_calls) == 1:
                raise PermissionError("used")
            replace(source, destination)

        return _replace

# ---------------------------------------------------------------------------


class TestProcess(ProcessTestCase):
    """swappProcess, and the progress what it performs is given."""

    def test_te4_te5_start_and_follow(self):
        """TE4, TE5. The process is given back while it goes, and is read by whoever has its name."""
        _process = self.start()
        _other = swappProcess(_process.get_name())
        self.assertEqual((50, "Step", "File 1 of 2", False), _other.read())
        self.assertTrue(_other.is_running())
        self.to_end.set()
        self.wait_for_the_end(_other)
        self.assertEqual((100, "Step", "File 1 of 2", True), _other.read())

    # -----------------------------------------------------------------------

    def test_te5_a_progress_of_the_api(self):
        """TE5. What performs the process is given a progress of the API, after its arguments."""
        _given = list()

        def _target(*args, progress=None):
            _given.append((args, progress))

        self.started.append(swappProcess.start(_target, ("a", 2)))
        self.wait_for_the_end(self.started[0])
        self.assertEqual(("a", 2), _given[0][0])
        self.assertIsInstance(_given[0][1], sppasBaseProgress)

    # -----------------------------------------------------------------------

    def test_te6_a_hundred_is_not_the_end(self):
        """TE6. A percent of one hundred does not end the process."""
        def _target(progress=None):
            progress.update(100, "Completed.")
            self.to_end.wait(10.)

        _process = self.start(_target)
        self.wait_until(lambda: _process.read()[0] == 100)
        self.assertFalse(_process.read()[3])
        self.assertTrue(_process.is_running())

    # -----------------------------------------------------------------------

    def test_te7_what_raises_ends_the_process(self):
        """TE7. What raises ends the process, and is written in the log."""
        def _target(progress=None):
            progress.set_header("Failing")
            raise RuntimeError("on purpose")

        with self.assertLogs(level="ERROR") as _logged:
            _process = self.start(_target)
            self.wait_for_the_end(_process)
        self.assertIn("on purpose", " ".join(_logged.output))
        self.assertEqual((100, "Failing", "", True), _process.read())

    # -----------------------------------------------------------------------

    def test_te8_whether_it_goes(self):
        """TE8. One which goes is said to go; an ended one, one never started and a wrong name are not."""
        _process = self.start()
        _name = _process.get_name()
        self.assertEqual(_name, swappProcessManager.get_running_name({PROCESS_FIELD: _name}))
        self.to_end.set()
        self.wait_for_the_end(_process)
        self.assertFalse(_process.is_running())
        for _other in (_name, "sppas_process_none.json", "../" + _name, ""):
            with self.subTest(name=_other):
                self.assertEqual("", swappProcessManager.get_running_name({PROCESS_FIELD: _other}))
        self.assertEqual("", swappProcessManager.get_running_name(dict()))

    # -----------------------------------------------------------------------

    def test_te18_a_process_without_progress(self):
        """TE18. A process which gives no progress for longer than the interruption delay is not interrupted."""
        with mock.patch.object(swappProcessSettings, "get_moment_interval", return_value=0.05), \
                mock.patch.object(swappProcessSettings, "get_interrupted_after", return_value=0.6):
            _process = self.start()
            _end = time.time() + 1.5
            while time.time() < _end:
                self.assertFalse(_process.is_interrupted())
                self.assertTrue(_process.is_running())
                time.sleep(0.05)
            self.to_end.set()
            self.wait_for_the_end(_process)

    # -----------------------------------------------------------------------

    def test_te19_te20_interrupted(self):
        """TE19, TE20. A moment which is too old is the one of an interruption, except once the process has ended."""
        swapp_settings.set("process_interrupted_after", 60)
        _interrupted = swappProcess(self.write_moment(61))
        self.assertTrue(_interrupted.is_interrupted())
        self.assertFalse(_interrupted.is_running())
        _goes = swappProcess(self.write_moment(50))
        self.assertFalse(_goes.is_interrupted())
        self.assertTrue(_goes.is_running())
        _ended = swappProcess(self.write_moment(100000, finished=True))
        self.assertFalse(_ended.is_interrupted())
        self.assertFalse(_ended.is_running())

    # -----------------------------------------------------------------------

    def test_te22_the_process_goes_on(self):
        """TE22. A file which can never be replaced does not stop what is performed."""
        _performed = threading.Event()

        def _target(progress=None):
            progress.set_header("Step")
            progress.update(10, "text")
            _performed.set()

        with mock.patch.object(process_file.os, "replace", side_effect=PermissionError("used")), \
                mock.patch.object(swappProcessFile, "PAUSE", 0.):
            swappProcess.start(_target, ())
            self.assertTrue(_performed.wait(10.))
            time.sleep(0.1)

# ---------------------------------------------------------------------------


class TestSettings(ProcessTestCase):
    """swappProcessSettings, and the durations of Configuration."""

    def test_default_values(self):
        """The default values are 1, 5 and 180 seconds."""
        swapp_settings_class = type(swapp_settings)
        with mock.patch.object(swapp_settings_class, "load"), \
                mock.patch.object(swapp_settings_class, "set_relative_path"):
            _default = swapp_settings_class()
        self.assertEqual((1, 5, 180), (_default.process_question_interval, _default.process_moment_interval,
                                       _default.process_interrupted_after))

    # -----------------------------------------------------------------------

    def test_te21_the_shortest_delay(self):
        """TE21. An interruption delay shorter than three times the interval of the moments is not used."""
        swapp_settings.set("process_moment_interval", 20)
        swapp_settings.set("process_interrupted_after", 30)
        self.assertEqual(60, swappProcessSettings.get_interrupted_after())
        swapp_settings.set("process_interrupted_after", 61)
        self.assertEqual(61, swappProcessSettings.get_interrupted_after())

    # -----------------------------------------------------------------------

    @staticmethod
    def __save(question, moment, interrupted, locally=True):
        """Post the Configuration page, and return the page and whether the settings were saved."""
        _events = {"event_bake": "handle_configuration_save", "configuration_process_question": question,
                   "configuration_process_moment": moment, "configuration_process_interrupted": interrupted}
        with mock.patch.object(swapp_settings, "served_locally", locally), \
                mock.patch.object(cfg, "set_interoperability"), \
                mock.patch.object(cfg, "save"), \
                mock.patch.object(type(swapp_settings), "save") as _save:
            _page = swappConfigurationResponseRecipe().bake(_events)
        return _page, _save.called

    # -----------------------------------------------------------------------

    def test_saved_in_configuration(self):
        """The durations chosen in Configuration are saved, used, and shown again."""
        _page, _saved = self.__save("3", "15", "600")
        self.assertTrue(_saved)
        self.assertIn(MSG_SAVED, _page)
        self.assertEqual((3, 15, 600), (swappProcessSettings.get_question_interval(),
                                        swappProcessSettings.get_moment_interval(),
                                        swappProcessSettings.get_interrupted_after()))
        for _field, _value in (("question", "3"), ("moment", "15"), ("interrupted", "600")):
            _input = re.search(r'<input[^>]*id="configuration_process_' + _field + '"[^>]*>', _page).group()
            self.assertIn('value="' + _value + '"', _input)
            self.assertIn('for="configuration_process_' + _field + '"', _page)

    # -----------------------------------------------------------------------

    def test_refused_in_configuration(self):
        """A duration which is not a whole number of seconds is refused, and none is changed."""
        _before = swapp_settings.serialize()
        for _wrong in ("0", "-1", "1.5", "", "abc"):
            with self.subTest(wrong=_wrong):
                _page, _saved = self.__save("3", "15", _wrong)
                self.assertFalse(_saved)
                self.assertIn(MSG_DURATIONS_REFUSED, _page)
                self.assertEqual(_before, swapp_settings.serialize())

    # -----------------------------------------------------------------------

    def test_configuration_on_the_web_service(self):
        """Served by the web service, a post changes no duration."""
        _before = swapp_settings.serialize()
        _page, _saved = self.__save("3", "15", "600", locally=False)
        self.assertFalse(_saved)
        self.assertEqual(_before, swapp_settings.serialize())

# ---------------------------------------------------------------------------


class TestAnswer(ProcessTestCase):
    """What the base of the responses answers to the page which follows a process."""

    def ask(self, recipe, name):
        """Ask where a process stands, and return what is answered and its status."""
        with mock.patch.object(recipe, "_process_events") as _app:
            recipe.bake({"event_name": PROGRESS_EVENT, PROCESS_FIELD: name}, {"Accept": "application/json"})
        _app.assert_not_called()
        return json.loads(json.dumps(recipe._data)), recipe._status.code

    # -----------------------------------------------------------------------

    def test_te9_the_base_answers(self):
        """TE9. The status is 202 while the process goes, 200 once it has ended, and the app is asked nothing."""
        _process = self.start()
        _recipes = (swappConvertResponseRecipe(), swappDashboardResponseRecipe())
        for _recipe in _recipes:
            self.assertEqual(({"percent": 50, "header": "Step", "text": "File 1 of 2", "finished": False,
                               "interrupted": False}, 202), self.ask(_recipe, _process.get_name()))
        self.to_end.set()
        self.wait_for_the_end(_process)
        for _recipe in _recipes:
            _answer, _status = self.ask(_recipe, _process.get_name())
            self.assertEqual((100, True, False, 200), (_answer["percent"], _answer["finished"],
                                                       _answer["interrupted"], _status))

    # -----------------------------------------------------------------------

    def test_te10_a_wrong_name(self):
        """TE10. A name which is not the one of a process is answered as ended."""
        _recipe = swappConvertResponseRecipe()
        for _name in NOT_A_PROCESS + ("sppas_process_none.json", ):
            with self.subTest(name=_name):
                _answer, _status = self.ask(_recipe, _name)
                self.assertEqual({"percent": 100, "header": "", "text": "", "finished": True,
                                  "interrupted": False}, _answer)
                self.assertEqual(200, _status)

    # -----------------------------------------------------------------------

    def test_te19_an_interrupted_process(self):
        """TE19. An interrupted process is answered as such, where it stood."""
        _name = self.write_moment(swappProcessSettings.get_interrupted_after() + 10)
        _answer, _status = self.ask(swappConvertResponseRecipe(), _name)
        self.assertEqual({"percent": 30, "header": "Step", "text": "", "finished": False,
                          "interrupted": True}, _answer)
        self.assertEqual(200, _status)

    # -----------------------------------------------------------------------

    def test_is_a_task(self):
        """Only the event of the progress is a task."""
        self.assertTrue(swappProcessManager.is_a_task({"event_name": PROGRESS_EVENT}))
        self.assertFalse(swappProcessManager.is_a_task({"event_name": "other"}))
        self.assertFalse(swappProcessManager.is_a_task(dict()))

# ---------------------------------------------------------------------------


class TestDialog(ProcessTestCase):
    """swappProgressDialog: the dialog of the progress."""

    def test_te11_the_names(self):
        """TE11. The header names the dialog: the label, as long as the process has none; the label names the bar."""
        _file = swappProcessFile.create()
        _page = self.dialog_of(_file).serialize()
        self.assertIn('aria-labelledby="progress_header"', _page)
        self.assertRegex(_page, r'<h3 id="progress_header">\s*' + LABEL)
        self.assertIn('aria-label="' + LABEL + '"', re.search(r"<progress[^>]*>", _page).group())

        _file.write(10, "Step", "", False)
        _page = self.dialog_of(_file).serialize()
        self.assertRegex(_page, r'<h3 id="progress_header">\s*Step')
        self.assertIn('aria-label="' + LABEL + '"', re.search(r"<progress[^>]*>", _page).group())

    # -----------------------------------------------------------------------

    def test_te12_where_it_stands(self):
        """TE12. The dialog of a process which goes already shows where it stands."""
        _page = self.dialog_of(self.start()).serialize()
        self.assertIn('value="50"', re.search(r"<progress[^>]*>", _page).group())
        self.assertIn("Step", _page)
        self.assertIn("File 1 of 2", _page)

    # -----------------------------------------------------------------------

    def test_te13_nothing_closes_it(self):
        """TE13. The dialog is written closed, and holds no button."""
        _page = self.dialog_of(swappProcessFile.create()).serialize()
        self.assertNotIn("<button", _page)
        self.assertNotIn("<a ", _page)
        self.assertIsNone(re.search(r"<dialog[^>]* open", _page))

    # -----------------------------------------------------------------------

    def test_te14_the_place_of_the_app(self):
        """TE14. What an app appends is in the dialog, under the progress."""
        _dialog = self.dialog_of(swappProcessFile.create())
        _place = _dialog.get_place()
        _place.append_child(HTMLNode(_place.identifier, None, "p", value="What is already done."))
        _page = _dialog.serialize()
        self.assertLess(_page.index("percent_progress"), _page.index("What is already done."))

    # -----------------------------------------------------------------------

    def test_te15_the_name_of_the_process(self):
        """TE15. The name of the process is a field of the form of the app, if it has one."""
        _file = swappProcessFile.create()
        _field = re.search(r'<input[^>]*name="' + PROCESS_FIELD + '"[^>]*>', self.dialog_of(_file).serialize()).group()
        self.assertIn('value="' + _file.get_name() + '"', _field)
        self.assertIn('form="' + FORM_ID + '"', _field)
        _page = swappProcessManager("main", "").container(_file.get_name(), LABEL).serialize()
        self.assertNotIn("form=", _page)

    # -----------------------------------------------------------------------

    def test_te16_the_durations(self):
        """TE16. The dialog carries the durations of Configuration."""
        _file = swappProcessFile.create()
        for _question, _delay in ((1, 180), (4, 300)):
            swapp_settings.set("process_question_interval", _question)
            swapp_settings.set("process_interrupted_after", _delay)
            _page = self.dialog_of(_file).serialize()
            self.assertIn('data-question-interval="{:d}"'.format(_question), _page)
            self.assertIn('data-interrupted-after="{:d}"'.format(_delay), _page)

    # -----------------------------------------------------------------------

    def test_te23_the_sentences(self):
        """TE23. The two sentences are in the dialog, hidden."""
        _page = self.dialog_of(swappProcessFile.create()).serialize()
        for _class, _sentence in (("process-interrupted", process_dialog.MSG_INTERRUPTED),
                                  ("process-not-answering", process_dialog.MSG_NOT_ANSWERING)):
            self.assertRegex(_page, '<p class="' + _class + r'" hidden>\s*' + re.escape(_sentence))

    # -----------------------------------------------------------------------

    def test_what_is_said_is_text(self):
        """What the process says is shown as it is, and is never read as HTML."""
        _file = swappProcessFile.create()
        _file.write(10, "a <b> & c", 'f<i>"1"', False)
        _page = self.dialog_of(_file).serialize()
        self.assertIn("a &lt;b&gt; &amp; c", _page)
        self.assertNotIn("<i>", _page)

# ---------------------------------------------------------------------------


class TestPageOfTheService(ProcessTestCase):
    """The page test_process.html of app_test, on which the service is tried alone."""

    def setUp(self):
        super().setUp()
        # A step of the process lasts less than the one of the page.
        _sleep = time.sleep
        _time = mock.patch.object(tests_page_process, "time", mock.Mock(sleep=lambda seconds: _sleep(0.05)))
        _time.start()
        self.addCleanup(_time.stop)

    # -----------------------------------------------------------------------

    @staticmethod
    def answered(task, name=""):
        """Return what the page answers to its script."""
        _events = {"test_process_task": task}
        if len(name) > 0:
            _events[PROCESS_FIELD] = name
        _recipe = swappTestProcessResponseRecipe()
        _recipe.bake(_events, {})
        return json.loads(_recipe.get_data())

    # -----------------------------------------------------------------------

    def start_task(self, task):
        """Start a process as the page does, and return it with the dialog which is answered."""
        _answered = self.answered(task)
        self.assertIn('id="progress_dialog"', _answered["progress"])
        _field = re.search(r'<input[^>]*name="' + PROCESS_FIELD + '"[^>]*>', _answered["progress"]).group()
        self.assertIn('form="test_process_form"', _field)
        _process = swappProcess(re.search(r'value="([^"]+)"', _field).group(1))
        return _process, _answered["progress"]

    # -----------------------------------------------------------------------

    def test_the_page_is_declared(self):
        """The app of the tests knows the page, which is asked for without any process."""
        self.assertIn(swappTestProcessResponseRecipe, swappTestsModel().tests())
        _page = swappTestProcessResponseRecipe().bake({}, {})
        for _task in ("completed", "failed", "interrupted"):
            self.assertIn('value="' + _task + '"', _page)
        self.assertIn(tests_page_process.MSG_NO_PROCESS, _page)
        self.assertNotIn('id="progress_dialog"', _page)
        self.assertEqual([], os.listdir(self.folder))

    # -----------------------------------------------------------------------

    def test_a_process_which_ends(self):
        """What the app receives at the end is what the process said last, whether it failed or not."""
        for _task, _text in (("completed", "Step 10 of 10"), ("failed", "Step 3 of 10")):
            with self.subTest(task=_task):
                _process, _dialog = self.start_task(_task)
                self.wait_for_the_end(_process)
                _result = self.answered("result", _process.get_name())["result"]
                self.assertIn(tests_page_process.MSG_HAS_ENDED, _result)
                self.assertIn(_text, _result)

    # -----------------------------------------------------------------------

    def test_a_process_which_is_interrupted(self):
        """The steps which are done are in the dialog, then the result says that it was interrupted."""
        _process, _dialog = self.start_task("interrupted")
        self.assertEqual(3, _dialog.count("is done."))
        self.assertTrue(_process.is_running())
        self.assertEqual(3, self.answered("done", _process.get_name())["done"].count("is done."))

        # The page asked for with the name of a process which goes shows it,
        # and no other process is started.
        _page = swappTestProcessResponseRecipe().bake({"test_process_task": "completed",
                                                       PROCESS_FIELD: _process.get_name()}, {})
        self.assertIn('value="' + _process.get_name() + '"', _page)
        self.assertEqual(1, len(os.listdir(self.folder)))

        _later = time.time() + swappProcessSettings.get_interrupted_after() + 1
        with mock.patch("sppas.ui.swapp.services.process.process.time.time", return_value=_later):
            self.assertTrue(_process.is_interrupted())
            _answered = self.answered("result", _process.get_name())
        self.assertEqual(["result"], list(_answered))
        self.assertIn(tests_page_process.MSG_WAS_INTERRUPTED, _answered["result"])
        self.assertIn("Step 3 of 10", _answered["result"])

    # -----------------------------------------------------------------------

    def test_the_duration_of_configuration(self):
        """The page says after how long an interruption is said, as Configuration holds it."""
        swapp_settings.set("process_interrupted_after", 77)
        self.assertEqual(2, swappTestProcessResponseRecipe().bake({}, {}).count("after 77 seconds"))
