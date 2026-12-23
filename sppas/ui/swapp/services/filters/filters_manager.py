"""
:filename: sppas.ui.swapp.services.filters.filters_manager.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What an app holds of the service of the filters.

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

from whakerpy.htmlmaker import TagNode

from sppas.core.coreutils import sppasTypeError

from .filters_controller import swappFiltersController
from .filters_tier import swappFilterTier
from .filters_view import swappFiltersView

# ---------------------------------------------------------------------------


class swappFiltersManager:
    """What an app holds of this service, and the only object of it it creates.

    This service has no page of its own. An app appends its container in a
    page, gives it the events of a request, and once the filters are ready,
    asks for what filters a tier.

    :example:
    >>> manager = swappFiltersManager(parent, "single")
    >>> if manager.consumes(events) is True and manager.is_ready() is True:
    >>>     filtered = manager.get_filter_tier().filter_tier(tier)

    """

    def __init__(self, parent: str, system: str, with_points: bool = False):
        """Create what an app holds of this service.

        :param parent: (str) Identifier of the node the container is appended to
        :param system: (str) The filter system to set: "single" or "relation"
        :param with_points: (bool) One of the tiers, to filter or to compare with, has points. The intersection exists
            only between intervals: it can't be asked for
        :raises: sppasTypeError: The given parent is not a string
        :raises: sppasValueError: Unknown filter system

        """
        if isinstance(parent, str) is False:
            raise sppasTypeError(parent, "str")

        self.__view = swappFiltersView(parent)
        self.__controller = swappFiltersController(self.__view, system, with_points)

    # -----------------------------------------------------------------------

    def consumes(self, events: dict) -> bool:
        """Answer whether the events of a request were for this service.

        :param events: (dict) What a page sent
        :return: (bool) True when the events carried a task of this service, and it was done

        """
        if swappFiltersController.is_a_task(events) is False:
            return False

        self.__controller.handle(events)
        return True

    # -----------------------------------------------------------------------

    def container(self) -> TagNode:
        """Return the container an app appends in its page.

        :return: (TagNode) The form of the filter system, filled in with what is set

        """
        self.__controller.populate_view()
        return self.__view.get_node()

    # -----------------------------------------------------------------------

    def is_ready(self) -> bool:
        """Return True if the user asked to apply filters which can be used.

        :return: (bool)

        """
        return self.__controller.is_ready()

    # -----------------------------------------------------------------------

    def is_canceled(self) -> bool:
        """Return True if the user canceled, or applied no criterion.

        :return: (bool)

        """
        return self.__controller.is_canceled()

    # -----------------------------------------------------------------------

    def get_filter_tier(self) -> swappFilterTier:
        """Return what filters a tier with the filters which are set.

        :raises: ValueError: The filters are not ready
        :return: (swappFilterTier) It does not depend on the request any more

        """
        if self.is_ready() is False:
            raise ValueError("The filters are not ready to be applied.")

        return swappFilterTier(self.__controller.get_setting())
