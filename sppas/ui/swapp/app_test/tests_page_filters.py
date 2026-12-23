# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.app_test.tests_page_filters.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The page which tests the service of the filters.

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

from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.core.config import sg
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTier
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.swapp_base.swapp_response import swappBaseResponse
from sppas.ui.swapp.services.filters import swappFiltersManager
from sppas.ui.swapp.services.filters.filters_view import ID_CONTAINER

from .tests_view import swappTestsBaseView

# ---------------------------------------------------------------------------

MSG_TITLE = "Test of the service of the filters"
MSG_SYSTEM = "Which filters are set"
MSG_SINGLE = "Single filter"
MSG_RELATION = "Relation filter"
MSG_RELATION_POINTS = "Relation filter, Y has points"
MSG_APP_TITLE = "What an app gives and receives"
MSG_APP_TEXT = ("This page is an app which has no work of its own: it creates "
                "two tiers, asks for the form of the service, and shows the "
                "filtered tier. X is the tier to filter, and Y is the one to "
                "compare with.")
MSG_CANCELED = "The filters are canceled: nothing is filtered."
MSG_TIER = "Tier {:s}: {:d} annotations"

ID_FORM = "test_filters_form"
ID_RESULT = "test_filters_result"
FIELD_SYSTEM = "test_filters_system"
FIELD_CHOSEN = "test_filters_chosen"
SYSTEM_SINGLE = "single"
SYSTEM_RELATION = "relation"
SYSTEM_RELATION_POINTS = "relation_points"

JS_VALUE = (
    "import { OnLoadManager, LinkController } from "
    f"'/{swapp_settings.wexa_statics}js/wexa.js';"
    "\nimport SwappFilters from "
    f"'/{swapp_settings.js}swapp_filters.js';"
    f"\nconst ID_FORM = '{ID_FORM}';"
    f"\nconst ID_RESULT = '{ID_RESULT}';"
    f"\nconst ID_CONTAINER = '{ID_CONTAINER}';"
    """

OnLoadManager.addLoadFunction(() => {
    new LinkController().handleLinksWithParameters(["home_button"]);
    new SwappFilters(ID_FORM, (answered) => {
        document.getElementById(ID_CONTAINER).remove();
        document.getElementById(ID_RESULT).outerHTML = answered['result'];
        document.getElementById(ID_RESULT).focus();
    }).handleSwappFiltersOnLoad();
});

"""
)

# ---------------------------------------------------------------------------


class swappTestFiltersResponseRecipe(swappBaseResponse):
    """Bake the page which tests the service of the filters.

    The page does what an app does with the service: it says which filter
    system is set, appends the container, offers it the events, and once the
    filters are ready, gives a tier and shows the filtered one.

    """

    def __init__(self, name="TestFilters", tree=None,
                 title=sg.__name__ + " Test of the filters"):
        """Create the recipe of the page.

        :param name: (str) Name of the body main content

        """
        self.__manager = None
        self.__system = SYSTEM_SINGLE
        super(swappTestFiltersResponseRecipe, self).__init__(name, tree, title)

    # -----------------------------------------------------------------------

    @classmethod
    def page(cls) -> str:
        """Return the name of the page."""
        return "test_filters.html"

    # -----------------------------------------------------------------------

    @staticmethod
    def name() -> str:
        """Return the name of the test."""
        return "The service of the filters"

    # -----------------------------------------------------------------------

    @staticmethod
    def description() -> str:
        """Return a short description of the test."""
        return ("The filters a person sets, the tiers an app gives, and the "
                "filtered tier it gets back.")

    # -----------------------------------------------------------------------

    def create(self) -> None:
        """Override. Create the fixed content of the page."""
        super().create()

        _view = swappTestsBaseView(self._htree, MSG_TITLE, JS_VALUE)
        _view.append_back_link_button(self._htree.body_nav)

    # -----------------------------------------------------------------------

    def _process_events(self, events: dict, **kwargs) -> bool:
        """Override. Answer the events of a request.

        :param events: (dict) key=event_name, value=event_value
        :return: (bool) True when the whole page has to be baked again

        """
        logging.debug(" >>>>> Page {} -- Process events: {} <<<<<< "
                      "".format(swappTestFiltersResponseRecipe.page(), events))
        self._status.code = 200

        self.__system = events.get(FIELD_CHOSEN, events.get(FIELD_SYSTEM, ""))
        _with_points = self.__system == SYSTEM_RELATION_POINTS
        _system = SYSTEM_RELATION
        if self.__system not in (SYSTEM_RELATION, SYSTEM_RELATION_POINTS):
            self.__system = SYSTEM_SINGLE
            _system = SYSTEM_SINGLE
        self.__manager = swappFiltersManager(self._htree.body_main.identifier, _system, _with_points)
        self.__manager.consumes(events)

        return True

    # -----------------------------------------------------------------------

    def _bake(self) -> None:
        """Override. Create the content of the page.

        The container of the service is answered alone to whoever asks for
        data, as long as the filters are being set; the result is, after.

        """
        self.comment("Body content")
        _main = self._htree.body_main
        _main.clear_children()
        self.__append_systems(_main)

        _tier = swappTestFiltersResponseRecipe.__tier(
            "X", ((0., 1., "a"), (1., 2., "b"), (2., 4., "ab"), (5., 6., "")))
        _other = swappTestFiltersResponseRecipe.__tier("Y", ((0., 1., "s1"), (3., 6., "s2")))
        if self.__system == SYSTEM_RELATION_POINTS:
            _other = swappTestFiltersResponseRecipe.__tier_of_points("Y", ((1., "p1"), (3., "p2")))
        _result = TagNode(_main.identifier, None, "section",
                          attributes={"id": ID_RESULT, "aria-label": MSG_APP_TITLE, "tabindex": "-1"})
        if self.__manager.is_canceled() is True:
            _result.append_child(HTMLNode(_result.identifier, None, "p", value=MSG_CANCELED))
            self._data = {"result": _result.serialize()}
        elif self.__manager.is_ready() is True:
            _filtered = self.__manager.get_filter_tier().filter_tier(_tier, _other)
            swappTestFiltersResponseRecipe.__append_tier(_result, _filtered)
            self._data = {"result": _result.serialize()}
        else:
            _container = self.__manager.container()
            _main.append_child(_container)
            self._data = {"filters": _container.serialize()}

        _main.append_child(HTMLNode(_main.identifier, None, "h2", value=MSG_APP_TITLE))
        _main.append_child(HTMLNode(_main.identifier, None, "p", value=MSG_APP_TEXT))
        swappTestFiltersResponseRecipe.__append_tier(_main, _tier)
        swappTestFiltersResponseRecipe.__append_tier(_main, _other)
        _main.append_child(_result)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_systems(self, parent: HTMLNode) -> None:
        """Append the form of this page: which filter system is set.

        :param parent: (HTMLNode)

        """
        _form = TagNode(parent.identifier, None, "form", attributes={"id": ID_FORM, "method": "post"})
        parent.append_child(_form)
        _form.append_child(HTMLNode(_form.identifier, None, "h2", value=MSG_SYSTEM))
        _form.append_child(EmptyNode(_form.identifier, None, "input",
                                     attributes={"type": "hidden", "name": FIELD_SYSTEM, "value": self.__system}))
        for _system, _text in ((SYSTEM_SINGLE, MSG_SINGLE), (SYSTEM_RELATION, MSG_RELATION),
                               (SYSTEM_RELATION_POINTS, MSG_RELATION_POINTS)):
            _form.append_child(HTMLNode(_form.identifier, None, "button", value=_text,
                                        attributes={"type": "submit", "name": FIELD_CHOSEN, "value": _system,
                                                    "class": "action-button"}))

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_tier(parent: HTMLNode, tier: sppasTier) -> None:
        """Append the annotations of a tier.

        :param parent: (HTMLNode)
        :param tier: (sppasTier)

        """
        _text = MSG_TIER.format(tier.get_name(), len(tier))
        parent.append_child(HTMLNode(parent.identifier, None, "h3", value=html.escape(_text, quote=False)))
        _ul = TagNode(parent.identifier, None, "ul")
        parent.append_child(_ul)
        for _ann in tier:
            _labels = " ".join([_label.get_best().get_content() for _label in _ann.get_labels()])
            _text = "{} - {}: {}".format(_ann.get_lowest_localization().get_midpoint(),
                                         _ann.get_highest_localization().get_midpoint(), _labels)
            _ul.append_child(HTMLNode(_ul.identifier, None, "li", value=html.escape(_text, quote=False)))

    # -----------------------------------------------------------------------

    @staticmethod
    def __tier(name: str, intervals: tuple) -> sppasTier:
        """Return a tier of intervals.

        :param name: (str)
        :param intervals: (tuple) The begin, the end and the text of each one, empty for no label
        :return: (sppasTier)

        """
        _tier = sppasTier(name)
        for _begin, _end, _text in intervals:
            _labels = list()
            if len(_text) > 0:
                _labels.append(sppasLabel(sppasTag(_text)))
            _tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(_begin), sppasPoint(_end))), _labels)

        return _tier

    # -----------------------------------------------------------------------

    @staticmethod
    def __tier_of_points(name: str, points: tuple) -> sppasTier:
        """Return a tier of points.

        :param name: (str)
        :param points: (tuple) The localization and the text of each one
        :return: (sppasTier)

        """
        _tier = sppasTier(name)
        for _midpoint, _text in points:
            _tier.create_annotation(sppasLocation(sppasPoint(_midpoint)), [sppasLabel(sppasTag(_text))])

        return _tier
