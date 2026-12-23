# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.pages.configuration_maker.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The web page "Configuration" of SPPAS.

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
import logging

from whakerpy.htmlmaker import HTMLTree

from sppas.core.config import sg
from sppas.core.config import cfg
from sppas.core.config import lgs
from sppas.ui import _

from ..swapp_core.swappsg import swapp_settings
from ..swapp_base.swapp_response import swappBaseResponse

from .configuration_view import swappConfigurationView
from .configuration_view import PROCESS_DURATIONS

# ---------------------------------------------------------------------------


MSG_TITLE = f"SPPAS {sg.__release__} Configuration"
MSG_CONFIGURATION = _("Configuration")
# Les choix sont enregistrés.
MSG_SAVED = _("The choices are saved.")
# Une durée est un nombre entier de secondes, au moins égal à 1. Les durées n'ont pas été modifiées.
MSG_DURATIONS_REFUSED = _("A duration is a whole number of seconds, equal to 1 at least. The durations were not "
                          "changed.")

# ---------------------------------------------------------------------------


class swappConfigurationResponseRecipe(swappBaseResponse):
    """The configuration.html HTTPD response bakery.

    Displays the choices SPPAS is remembering from one launch to the next
    one, and writes them back into the configuration of the application.
    The choices of the accessibility and the installed features are not
    here: they are handled where they are seen.

    """

    def __init__(self, name: str = "Configuration",
                 tree: HTMLTree | None = None,
                 title: str = MSG_TITLE):
        """Create the ResponseRecipe for the "Configuration" page.

        """
        self.__view = None
        self.__status_message = ""

        super(swappConfigurationResponseRecipe, self).__init__(name, tree, title)

    # -----------------------------------------------------------------------
    # OVERRIDE METHODS FROM Whakerpy -- Create the UI
    # -----------------------------------------------------------------------

    @classmethod
    def page(cls) -> str:
        """Override. Return the HTML page name."""
        return "configuration.html"

    # -----------------------------------------------------------------------

    @classmethod
    def name(cls) -> str:
        """Return the short name of the page, displayed in link buttons."""
        return MSG_CONFIGURATION

    # -----------------------------------------------------------------------

    @classmethod
    def icon(cls) -> str:
        """Return the name of the image representing the page."""
        return "link_configuration"

    # -----------------------------------------------------------------------

    def create(self) -> None:
        """Override. Create the fixed page content in HTML.

        The fixed content corresponds to the nodes that can't be invalidated
        by _bake(): head, body_header, body_nav, body_footer, body_script.

        """
        super().create()
        self.__view = swappConfigurationView(self._htree)

    # -----------------------------------------------------------------------
    # Callbacks
    # -----------------------------------------------------------------------

    def _process_events(self, events: dict, **kwargs) -> bool:
        """Override. Process the given events coming from the POST of any form.

        :param events (dict): key=event_name, value=event_value
        :return: (bool) True if the whole page must be re-created.

        """
        logging.debug(f" >>>>> Page Configuration -- Process events: {events} <<<<<< ")
        self._data = dict()
        self._status.code = 200
        self.__status_message = ""

        if "event_bake" in events:
            if events["event_bake"] == "handle_configuration_save":
                # Served by the web service, the configuration is the one of
                # the server, for all its readers: none of them changes it.
                # A disabled form is what a reader sees; this is what a
                # request cannot get past.
                if swapp_settings.served_locally is False:
                    logging.warning("The configuration was asked to change, and this is a web service.")
                else:
                    # A checkbox is absent of the post when it is not checked.
                    cfg.set_interoperability("configuration_interoperability" in events)
                    if "configuration_log_level" in events:
                        level = int(events["configuration_log_level"])
                        cfg.set_log_level(level)
                        # the choice is worth nothing if it waits the next launch
                        lgs.set_log_level(level)
                    cfg.save()
                    self.__status_message = MSG_SAVED
                    if swappConfigurationResponseRecipe.__save_durations(events) is False:
                        self.__status_message = MSG_DURATIONS_REFUSED
            events.pop("event_bake")

        events.pop("configuration_interoperability", None)
        events.pop("configuration_log_level", None)
        for field in PROCESS_DURATIONS:
            events.pop(field, None)

        if len(events) > 0:
            logging.error(f"Unknown events={events}")
            self._status.code = 205  # Reset Content

        return True

    # -----------------------------------------------------------------------

    def _bake(self) -> None:
        """Override. Create the dynamic page content in HTML.

        """
        self.comment("Body content")
        # Served by the web service, no choice of the configuration can be changed.
        enabled = swapp_settings.served_locally is True
        self.__view.update_accessibility()
        self.__view.populate_tree_content(self.__status_message, enabled)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __save_durations(events: dict) -> bool:
        """Save the durations of the long processes the events carry.

        None is changed if one of them can't be a duration.

        :param events: (dict) key=event_name, value=event_value
        :return: (bool) False if one of them was refused

        """
        durations = dict()
        for field, setting in PROCESS_DURATIONS.items():
            if field in events:
                try:
                    durations[setting] = int(events[field])
                except ValueError:
                    logging.error(f"Not a duration: {field}={events[field]}")
                    return False
                if durations[setting] < 1:
                    logging.error(f"Not a duration: {field}={events[field]}")
                    return False

        if len(durations) > 0:
            for setting, seconds in durations.items():
                swapp_settings.set(setting, seconds)
            swapp_settings.save()

        return True
