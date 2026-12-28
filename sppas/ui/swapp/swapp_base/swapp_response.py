# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.swapp_base.swapp_response.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: SPPAS Web-Based application ResponseRecipe.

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

from __future__ import annotations

import os
from http.client import HTTPMessage
from whakerpy.htmlmaker import HTMLNode
from whakerpy.httpd import BaseResponseRecipe

from ..swapp_core.swappsg import swapp_settings
from ..swapp_core.swappsg import swapp_wxstate
from ..swapp_core.swappsg import swapp_wkps
from ..services.deposit import swappDepositManager
from ..services.process import swappProcessManager
from ..services.process import PROCESS_FIELD
from ..services.files import swappFilesManager
from ..services.files import swappWorkspaceFiles
from .swapp_head import swappHeadNode
from .swapp_head import THEME_NAMES
from .swapp_head import COLOR_NAMES
from .swapp_head import CONTRAST_NAMES
from .swapp_head import ENHANCED_NAMES
from .swapp_head import MOTIONLESS_NAMES
from ..nodes.feedback.hstatus_node import swappHTMLTreeError410
from ..nodes.feedback.exit_dialog import swappExitWaitDialog
from .swapp_help import swappHelpNode
from .swapp_help import HELP_TASK
from .swapp_help import BACK_TASK
from .swapp_help_button import swappHelpButton
from .swapp_help_button import HELP_BUTTON_ID
from .swapp_view import NAV_COMMON_ID

# ---------------------------------------------------------------------------

# What WhakerPy adds to the address of a protected page when it signs it: the
# moment and the signature. They are the server's, and the event of no app.
SIGNATURE_KEYS = ("ts", "sig")

# ---------------------------------------------------------------------------


class swappBaseResponse(BaseResponseRecipe):
    """Create a Response system for dynamic pages.

    The page can or cannot have a static body->main content.

    """
    _name = ""

    def __init__(self,
                 name: str | None = None,
                 tree: HTMLNode | None = None,
                 title: str = "SPPAS",
                 **kwargs):
        """Create a HTTPD Response instance with a default response.

        :param name: (str) Filename of the body main content.
        :param tree: (HTMLNode | None) HTML tree of the body main content.
        :param title: (str) Title of the HTML page to be displayed.

        Optional arguments are the ones of BaseResponseRecipe of WhakerPy:
            - description: (str) The description of the page (160 characters max)

        """
        self._name = name
        if name is not None:
            self._page_name = os.path.basename(name)
        else:
            name = "undefined"
            self._page_name = ""
        # The process the request names, empty when it names none.
        self.__process_name = ""

        # Inheritance with a given dynamic HTMLTree.
        super(swappBaseResponse, self).__init__(name=name, tree=tree, title=title, **kwargs)

    # ---------------------------------------------------------------------------
    # PUBLIC STATIC METHODS
    # ---------------------------------------------------------------------------

    @classmethod
    def page(cls):
        """Return the current HTML body->main filename or an empty string."""
        return cls._name

    # -----------------------------------------------------------------------

    @classmethod
    def help_document(cls) -> str:
        """Return the path of the document of the app, relative to swapp.

        Empty by default: the help of the app says that it is not written
        yet. An app which has a document overrides it.

        """
        return ""

    # -----------------------------------------------------------------------

    @classmethod
    def form_id(cls) -> str:
        """Return the identifier of the form which carries the record of the app.

        Empty by default: the app has no form, and its Help button is given
        one of its own. An app which has one overrides it.

        """
        return ""

    # -----------------------------------------------------------------------

    @classmethod
    def local_only(cls) -> bool:
        """Return True if the page is served by a local server only.

        A page says it itself, as an app does: what it shows decides. One
        which shows what the machine does, for its single reader, has no
        meaning on a web service. Its item of the nav stays, disabled.

        """
        return False

    # -----------------------------------------------------------------------

    def is_running(self) -> bool:
        """Return True while a long process of the app goes.

        By default, the process is the one the request names, and where it
        stands is read in its file: False when the request names none. An app
        which holds its process in another way overrides it.

        """
        return len(swappProcessManager.get_running_name({PROCESS_FIELD: self.__process_name})) > 0

    # -----------------------------------------------------------------------

    def get_pagename(self) -> str:
        """Return the name of the HTML page as seen in the URL."""
        return self._page_name

    # -----------------------------------------------------------------------

    def set_pagename(self, page_name: str):
        """Set the name of this page as seen in the url.

        :param page_name: (str) Name of the HTML page.

        """
        self._page_name = page_name
        # Update current nav page
        self._htree.body_nav.set_nav_current(page_name)

    # -----------------------------------------------------------------------

    def __set_waiting(self, waiting: bool) -> None:
        """Mark the page as waiting for the exit, or not.

        :param waiting: (bool) True while the other interface has not answered

        """
        classes = self._htree.get_body_attribute_value("class")
        if classes is None:
            classes = ""
        names = [name for name in classes.split(" ") if len(name) > 0]

        if waiting is True and "exit-waiting" not in names:
            names.append("exit-waiting")
        elif waiting is False and "exit-waiting" in names:
            names.remove("exit-waiting")

        self._htree.set_body_attribute("class", " ".join(names))

    # -----------------------------------------------------------------------

    def __set_help_button(self, back: bool) -> None:
        """Make the Help button of the nav the way back from the help, or not.

        The nav is built once, so it is the answer which says what the button
        is, request after request. A page which is not an app has no such
        button, and nothing is done.

        :param back: (bool) True when the help is the view which is answered

        """
        section = self._htree.body_nav.get_child(NAV_COMMON_ID)
        if section is None:
            return
        button = section.get_child(HELP_BUTTON_ID)
        if isinstance(button, swappHelpButton) is True:
            button.set_back(back)

    # -----------------------------------------------------------------------

    @staticmethod
    def asks_for_a_page(headers: dict | HTTPMessage | None) -> bool:
        """Return True if the request asks for a page, and not for data.

        The two servers do not announce the request the same way: the local
        one gives the headers it received, an HTTPMessage, the wsgi service
        gives its environ, in which WhakerPy copies "HTTP_ACCEPT" into
        "Accept". A page is what a navigation asks for.

        :param headers: (dict|HTTPMessage|None) The headers of the http request received
        :return: (bool) True when the answer is a page to be displayed

        """
        if headers is None:
            return True

        accepted = headers.get("Accept")
        if accepted is None:
            return True

        if "application/json" in accepted:
            return False

        return True

    # -----------------------------------------------------------------------

    def bake(self, events: dict, headers: dict = None) -> str:
        """Override. Translate the ambient state before processing the events.

        The Whakerexa client attaches its own parameters (`wexa_*`) to every
        navigation URL, and WhakerPy turns the query string of a GET into
        events. None of them is an application event: the color, contrast,
        enhanced and motionless schemes are restored by the AccessibilityManager of the client, and
        every `wexa_*` parameter is removed here.

        Turning them into accessibility events left a page with no content:
        a recipe answers such an event with "nothing changed", which is true
        of the POST it was written for -- the page is already displayed --
        but not of a GET, which is a navigation and has a page to build.

        The managers of the client announce what they applied: the theme, the
        color scheme, the contrast, enhanced and motionless ones. They are kept here, the
        only place every request goes through, so that SPPAS opens again the
        way its reader left it. An empty value is the way it is shown by
        default. The theme of an application is its identity and not a
        preference: a name SPPAS does not carry is not kept.

        The help of an app is answered here too, whatever the app: it is a
        view the app is not asked for -- see swapp_help.py. So is where a long
        process stands -- see services/process --, and how long the files of a
        person stay on the server -- see services/deposit.

        :param events: (dict) The requested events to be processed
        :param headers: (dict) The headers of the http request received

        """
        # The state of an exit, asked for by the periodic call of any page:
        # an exit of SPPAS concerns them all, and not the Dashboard alone.
        if "exit_state" in events:
            self._data = {"exit_pending": swapp_wxstate.exit_pending,
                          "exit_granted": swapp_wxstate.exit_granted}
            self._status.code = 200
            return self._htree.serialize()

        # Where a long process stands, asked for by the periodic call of the
        # page which follows it, whatever the app: the service of the long
        # processes answers, and the app is asked nothing.
        self.__process_name = str(events.get(PROCESS_FIELD, ""))
        if swappProcessManager.is_a_task(events) is True:
            self._data = swappProcessManager(self._htree.body_main.identifier, self.form_id()).answer(events)
            self._status.code = 202
            if self._data["finished"] is True or self._data["interrupted"] is True:
                self._status.code = 200
            return self._htree.serialize()

        # How long the files of a person stay on the server, asked for by what
        # shows it in the page, whatever the app: the deposit space answers,
        # and the app is asked nothing.
        if swappDepositManager.is_a_task(events) is True:
            self._data = swappDepositManager(self._htree.body_main.identifier).answer(events)
            self._status.code = 200
            return self._htree.serialize()

        # The exit was granted: whoever asks for a page gets the last one.
        # A request for data is answered as usual -- the server stops once
        # it has served the page, and data nobody displays would stop it
        # with no page shown at all.
        if swapp_wxstate.exit_granted is True:
            if swappBaseResponse.asks_for_a_page(headers) is True:
                self._status.code = 410
                return swappHTMLTreeError410().serialize()

        # The page is served blocked when an exit is waiting: it is written
        # open, and the boot of the page shows it before anything can be
        # clicked. The footer holding it is built once, so it is the answer
        # which says what it looks like, request after request.
        dialog = self._htree.body_footer.get_child(swappExitWaitDialog.ID)
        if dialog is not None:
            if swapp_wxstate.exit_pending is True:
                dialog.set_attribute("class", "info")
            else:
                dialog.set_attribute("class", "hidden-alert info")

        # While the exit waits, the page is gray and answers nothing: the
        # dialog can be dismissed -- Escape closes any modal dialog -- and
        # a page which would then act on a click would be in a state its
        # reader decided nothing about.
        self.__set_waiting(swapp_wxstate.exit_pending)
        if swapp_wxstate.exit_pending is True:
            events.clear()

        for event_name in list(events.keys()):
            if event_name.startswith("wexa_") is True:
                events.pop(event_name)

        # What signs the address of a page online never reaches the app.
        for event_name in SIGNATURE_KEYS:
            events.pop(event_name, None)

        # The manager of the theme announces it under the name "theme",
        # without the prefix the other ones carry. What the reader chose is
        # kept for the next launch on the machine of a local server only:
        # served by a web service, it is the reader's, and the address of the
        # page carries it.
        _kept = swapp_settings.served_locally is True
        if "theme" in events:
            theme = events.pop("theme")
            if theme in THEME_NAMES and _kept is True:
                swapp_settings.accessibility_theme = theme

        if "accessibility_dark" in events:
            color = events.pop("accessibility_dark")
            if color in COLOR_NAMES and _kept is True:
                swapp_settings.accessibility_dark = color

        if "accessibility_contrast" in events:
            contrast = events.pop("accessibility_contrast")
            if contrast in CONTRAST_NAMES and _kept is True:
                swapp_settings.accessibility_contrast = contrast

        if "accessibility_enhanced" in events:
            enhanced = events.pop("accessibility_enhanced")
            if enhanced in ENHANCED_NAMES and _kept is True:
                swapp_settings.accessibility_enhanced = enhanced

        if "accessibility_motionless" in events:
            motionless = events.pop("accessibility_motionless")
            if motionless in MOTIONLESS_NAMES and _kept is True:
                swapp_settings.accessibility_motionless = motionless

        # A long process is modal: while it goes, the help is not shown, and
        # asking for it is going back to the default view of the app, which
        # then is the progress.
        if events.get("event_bake") == HELP_TASK and self.is_running() is True:
            events["event_bake"] = BACK_TASK

        # The help of an app is one of its views, the same for every app: it
        # is answered here, and the app is asked nothing. What the form of the
        # app transmitted is carried by the help, and sent with the way back,
        # which the app answers with its default view.
        if events.get("event_bake") == HELP_TASK:
            events.pop("event_bake")
            self._status.code = 200
            self.__set_help_button(True)
            self._htree.body_main.clear_children()
            self._htree.body_main.append_child(swappHelpNode(self._htree.body_main.identifier,
                                                             self.help_document(),
                                                             self.form_id(),
                                                             events))
            return self._htree.serialize()

        self.__set_help_button(False)
        return super(swappBaseResponse, self).bake(events, headers)

    # -----------------------------------------------------------------------
    # Construct the tree
    # -----------------------------------------------------------------------

    def create(self):
        """To be overridden. Create the page tree.

        Create the head of the dynamic tree.

        """
        self._htree.head = swappHeadNode(self._htree.identifier, title=self._title)
        self._htree.body_main.set_attribute("id", "main-content")

    # -----------------------------------------------------------------------

    def _files_manager(self, parent: str) -> swappFilesManager:
        """Return the manager of the provision of files, for the app to hold.

        The case the service is entered in: files stand already where SPPAS
        reads them when the server is the local one -- the person designates
        them with the file chooser of the machine. The wsgi service has the
        files brought to it, and the workspace it gives is a new one.

        :param parent: (str) Identifier of the node the container is appended to
        :return: (swappFilesManager)

        """
        _workspace = swappBaseResponse.__workspace()
        _local = swapp_settings.served_locally is True

        return swappFilesManager(parent,
                                 _workspace,
                                 reachable=_local,
                                 has_workspace=len(_workspace.name()) > 0,
                                 form_id=self.form_id())

    # -----------------------------------------------------------------------

    @staticmethod
    def __workspace() -> swappWorkspaceFiles:
        """Return the workspace of the moment, and the name it is known under.

        The workspace a reader declared is on the machine of the local
        server: the wsgi service exposes it to readers it knows nothing
        about, and the files of one are not the files of another.

        :return: (swappWorkspaceFiles) One with no file in it when none is to be used

        """
        if swapp_settings.served_locally is True:
            _name = swapp_wxstate.workspace_name
            if len(_name) > 0:
                return swappWorkspaceFiles(swapp_wkps.data, _name)

        return swappWorkspaceFiles()

    # -----------------------------------------------------------------------
    # Override WhakerPy private methods
    # -----------------------------------------------------------------------

    def _invalidate(self):
        """Override. Remove children nodes of the body->main."""
        self._htree.body_main.clear_children()
