# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.app_test.tests_page_process.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The page which tests the service of the long processes.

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


"""

from __future__ import annotations
import html
import logging
import time

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.core.config import sg
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.swapp_base.swapp_response import swappBaseResponse
from sppas.ui.swapp.services.process import swappProcess
from sppas.ui.swapp.services.process import swappProcessFile
from sppas.ui.swapp.services.process import swappProcessManager
from sppas.ui.swapp.services.process import swappProcessProgress
from sppas.ui.swapp.services.process import swappProcessSettings
from sppas.ui.swapp.services.process import swappProgressDialog
from sppas.ui.swapp.services.process import PROCESS_FIELD

from .tests_view import swappTestsBaseView

# ---------------------------------------------------------------------------

MSG_TITLE = "Test of the service of the long processes"
MSG_START = "Start a process"
MSG_COMPLETED = "A process which reaches its end"
MSG_COMPLETED_SAYS = "It has {:d} steps of {:d} second. The dialog is closed at the end."
MSG_FAILED = "A process which fails"
MSG_FAILED_SAYS = ("It fails after its step {:d}. The dialog is closed, as at the end, and the error is "
                   "written in the log.")
MSG_INTERRUPTED = "A process which is interrupted"
MSG_INTERRUPTED_SAYS = ("Nothing performs it any more after its step {:d}. The page says it after {:d} seconds: "
                        "this duration is set in Configuration.")
MSG_NOT_ANSWERING = "SPPAS does not answer any more"
MSG_NOT_ANSWERING_SAYS = ("Start one of the processes, and stop SPPAS while the dialog is shown. The page says it "
                          "after {:d} seconds too.")
MSG_RESULT = "What the app receives"
MSG_NO_PROCESS = "No process was started."
MSG_HAS_ENDED = "The process has ended."
MSG_WAS_INTERRUPTED = "The process was interrupted."
MSG_LAST_TEXT = "The last text of its progress: {:s}"
MSG_LABEL = "The process of the test"
MSG_FIRST_HALF = "First half of the steps"
MSG_SECOND_HALF = "Second half of the steps"
MSG_STEP = "Step {:d} of {:d}"
MSG_STEP_DONE = "Step {:d} is done."

ID_FORM = "test_process_form"
ID_RESULT = "test_process_result"
ID_DONE = "test_process_done"

# The task of a request of this page, and its values.
FIELD_TASK = "test_process_task"
TASK_COMPLETED = "completed"
TASK_FAILED = "failed"
TASK_INTERRUPTED = "interrupted"
TASK_DONE = "done"
TASK_RESULT = "result"

# How many steps the process has, how long each one lasts, in seconds, and
# the last one of the process which fails and of the one which is interrupted.
NB_STEPS = 10
STEP_DURATION = 1
LAST_STEP = 3

JS_VALUE = (
    "import { OnLoadManager, LinkController } from "
    f"'/{swapp_settings.wexa_statics}js/wexa.js';"
    "\nimport SwappManager from "
    f"'/{swapp_settings.js}swapp_manager.js';"
    "\nimport SwappProgressDialog from "
    f"'/{swapp_settings.js}swapp_progress_dialog.js';"
    f"\nconst ID_FORM = '{ID_FORM}';"
    f"\nconst ID_RESULT = '{ID_RESULT}';"
    f"\nconst ID_DONE = '{ID_DONE}';"
    f"\nconst FIELD_TASK = '{FIELD_TASK}';"
    f"\nconst TASK_DONE = '{TASK_DONE}';"
    f"\nconst TASK_RESULT = '{TASK_RESULT}';"
    """

const manager = new SwappManager();
const progress = new SwappProgressDialog();

// Send a task with the fields of the form, the name of the process included.
async function post(task) {
    const fields = Object.fromEntries(new FormData(document.getElementById(ID_FORM)));
    fields[FIELD_TASK] = task;
    return manager.postEvents(fields);
}

// Put in the page what the server answered to a task.
async function replace(task, id) {
    const answered = await post(task);
    if (answered !== undefined) {
        document.getElementById(id).outerHTML = answered[task];
    }
    return true;
}

// Follow the process: its result is asked for at its end, and when it was interrupted.
async function follow() {
    const showResult = () => replace(TASK_RESULT, ID_RESULT);
    const ended = await progress.follow(showResult, () => replace(TASK_DONE, ID_DONE), showResult);
    if (ended === true) {
        document.getElementById(ID_RESULT).focus();
    }
}

OnLoadManager.addLoadFunction(() => {
    new LinkController().handleLinksWithParameters(["home_button"]);
    document.getElementById(ID_FORM).addEventListener('submit', async (event) => {
        event.preventDefault();
        const answered = await post(event.submitter.value);
        if (answered !== undefined && progress.place(answered['progress']) === true) {
            follow();
        }
    });
    if (progress.isShown() === true) {
        follow();
    }
});

"""
)

# ---------------------------------------------------------------------------


class swappTestProcessResponseRecipe(swappBaseResponse):
    """Bake the page which tests the service of the long processes.

    The page does what an app does with the service: it starts a process,
    appends the dialog of its progress with what is already done, and shows
    what the process gave once it has ended, or was interrupted.

    """

    def __init__(self, name="TestProcess", tree=None,
                 title=sg.__name__ + " Test of the long processes"):
        """Create the recipe of the page.

        :param name: (str) Name of the body main content

        """
        self.__task = ""
        # The process the page follows, or whose result is shown.
        self.__process_name = ""
        super(swappTestProcessResponseRecipe, self).__init__(name, tree, title)

    # -----------------------------------------------------------------------

    @classmethod
    def page(cls) -> str:
        """Return the name of the page."""
        return "test_process.html"

    # -----------------------------------------------------------------------

    @staticmethod
    def name() -> str:
        """Return the name of the test."""
        return "The service of the long processes"

    # -----------------------------------------------------------------------

    @staticmethod
    def description() -> str:
        """Return a short description of the test."""
        return ("The modal dialog of the progress, and what happens when a process ends, fails or is "
                "interrupted, and when SPPAS does not answer any more.")

    # -----------------------------------------------------------------------

    @classmethod
    def form_id(cls) -> str:
        """Override. Return the identifier of the form of the page."""
        return ID_FORM

    # -----------------------------------------------------------------------

    def create(self) -> None:
        """Override. Create the fixed content of the page."""
        super().create()

        _view = swappTestsBaseView(self._htree, MSG_TITLE, JS_VALUE)
        _view.append_back_link_button(self._htree.body_nav)

    # -----------------------------------------------------------------------

    def _process_events(self, events: dict, **kwargs) -> bool:
        """Override. Answer the events of a request.

        While the process the page names goes, no other one is started.

        :param events: (dict) key=event_name, value=event_value
        :return: (bool) True when the whole page has to be baked again

        """
        logging.debug(" >>>>> Page {} -- Process events: {} <<<<<< "
                      "".format(swappTestProcessResponseRecipe.page(), events))
        self._status.code = 200
        self.__task = events.get(FIELD_TASK, "")
        self.__process_name = events.get(PROCESS_FIELD, "")

        if len(swappProcessManager.get_running_name(events)) == 0:
            if self.__task in (TASK_COMPLETED, TASK_FAILED):
                _last_step = NB_STEPS
                if self.__task == TASK_FAILED:
                    _last_step = LAST_STEP
                _process = swappProcess.start(swappTestProcessResponseRecipe.__perform, (_last_step, ))
                self.__process_name = _process.get_name()
            elif self.__task == TASK_INTERRUPTED:
                self.__process_name = swappTestProcessResponseRecipe.__create_interrupted()

        return True

    # -----------------------------------------------------------------------

    def _bake(self) -> None:
        """Override. Create the content of the page.

        Whoever asks for data is answered the part of the page of its task.

        """
        self.comment("Body content")
        _main = self._htree.body_main
        _main.clear_children()
        self.__append_form(_main)

        _state = swappProcessManager(_main.identifier, ID_FORM).answer({PROCESS_FIELD: self.__process_name})
        _is_going = _state["finished"] is False and _state["interrupted"] is False

        _result = self.__create_result(_main, _state, _is_going)
        _main.append_child(_result)
        self._data = {TASK_RESULT: _result.serialize()}

        if _is_going is True:
            _dialog = self.__create_dialog(_main)
            _done = swappTestProcessResponseRecipe.__create_done(_dialog.get_place(), _state["percent"])
            _dialog.get_place().append_child(_done)
            _main.append_child(_dialog)
            self._data = {"progress": _dialog.serialize(), TASK_DONE: _done.serialize()}
        elif self.__task == TASK_DONE:
            _done = swappTestProcessResponseRecipe.__create_done(_main, _state["percent"])
            self._data = {TASK_DONE: _done.serialize()}

    # -----------------------------------------------------------------------
    # Private: the page
    # -----------------------------------------------------------------------

    def __append_form(self, parent: HTMLNode) -> None:
        """Append the form which starts a process, with what each one does.

        :param parent: (HTMLNode)

        """
        _delay = swappProcessSettings.get_interrupted_after()
        _form = TagNode(parent.identifier, None, "form", attributes={"id": ID_FORM, "method": "post"})
        parent.append_child(_form)
        _form.append_child(HTMLNode(_form.identifier, None, "h2", value=MSG_START))
        for _task, _text, _says in (
                (TASK_COMPLETED, MSG_COMPLETED, MSG_COMPLETED_SAYS.format(NB_STEPS, STEP_DURATION)),
                (TASK_FAILED, MSG_FAILED, MSG_FAILED_SAYS.format(LAST_STEP)),
                (TASK_INTERRUPTED, MSG_INTERRUPTED, MSG_INTERRUPTED_SAYS.format(LAST_STEP, _delay))):
            _form.append_child(HTMLNode(_form.identifier, None, "button", value=_text,
                                        attributes={"type": "submit", "name": FIELD_TASK, "value": _task,
                                                    "class": "action-button"}))
            _form.append_child(HTMLNode(_form.identifier, None, "p", value=_says))

        parent.append_child(HTMLNode(parent.identifier, None, "h2", value=MSG_NOT_ANSWERING))
        parent.append_child(HTMLNode(parent.identifier, None, "p", value=MSG_NOT_ANSWERING_SAYS.format(_delay)))

    # -----------------------------------------------------------------------

    def __create_dialog(self, parent: HTMLNode) -> swappProgressDialog:
        """Return the dialog of the progress of the process.

        :param parent: (HTMLNode)
        :return: (swappProgressDialog)

        """
        return swappProcessManager(parent.identifier, ID_FORM).container(self.__process_name, MSG_LABEL)

    # -----------------------------------------------------------------------

    def __create_result(self, parent: HTMLNode, state: dict, is_going: bool) -> TagNode:
        """Return what the app receives of the process.

        :param parent: (HTMLNode)
        :param state: (dict) Where the process stands, as the service answers it
        :param is_going: (bool) The process goes: it gave nothing yet
        :return: (TagNode)

        """
        _section = TagNode(parent.identifier, None, "section",
                           attributes={"id": ID_RESULT, "aria-label": MSG_RESULT, "tabindex": "-1"})
        _section.append_child(HTMLNode(_section.identifier, None, "h2", value=MSG_RESULT))
        if len(self.__process_name) == 0 or is_going is True:
            _section.append_child(HTMLNode(_section.identifier, None, "p", value=MSG_NO_PROCESS))
            return _section

        _text = MSG_HAS_ENDED
        if state["interrupted"] is True:
            _text = MSG_WAS_INTERRUPTED
        _section.append_child(HTMLNode(_section.identifier, None, "p", value=_text))
        _text = MSG_LAST_TEXT.format(state["text"])
        _section.append_child(HTMLNode(_section.identifier, None, "p", value=html.escape(_text, quote=False)))

        return _section

    # -----------------------------------------------------------------------

    @staticmethod
    def __create_done(parent: HTMLNode, percent: float) -> TagNode:
        """Return the list of the steps which are already done.

        It is what an app appends to the dialog, and asks for at each answer.

        :param parent: (HTMLNode)
        :param percent: (float) The percent of the process
        :return: (TagNode)

        """
        _ul = TagNode(parent.identifier, None, "ul", attributes={"id": ID_DONE})
        for _step in range(1, round(percent * NB_STEPS / 100) + 1):
            _ul.append_child(HTMLNode(_ul.identifier, None, "li", value=MSG_STEP_DONE.format(_step)))

        return _ul

    # -----------------------------------------------------------------------
    # Private: the processes
    # -----------------------------------------------------------------------

    @staticmethod
    def __perform(last_step: int, progress: swappProcessProgress) -> None:
        """Perform the steps, one after the other: it is what the process performs.

        :param last_step: (int) The last step which is done
        :param progress: (swappProcessProgress) The progress of the process
        :raises: RuntimeError: The last step is not the one of the process

        """
        for _step in range(1, last_step + 1):
            if _step == 1:
                progress.set_header(MSG_FIRST_HALF)
            elif _step == NB_STEPS // 2 + 1:
                progress.set_header(MSG_SECOND_HALF)
            time.sleep(STEP_DURATION)
            progress.update(100 * _step / NB_STEPS, MSG_STEP.format(_step, NB_STEPS))

        if last_step < NB_STEPS:
            raise RuntimeError("The process of the test fails after its step {:d}.".format(last_step))

    # -----------------------------------------------------------------------

    @staticmethod
    def __create_interrupted() -> str:
        """Create a process which nothing performs: its file is not written any more.

        :return: (str) The name of the process

        """
        _file = swappProcessFile.create()
        _file.write(100 * LAST_STEP / NB_STEPS, MSG_FIRST_HALF, MSG_STEP.format(LAST_STEP, NB_STEPS), False)

        return _file.get_name()
