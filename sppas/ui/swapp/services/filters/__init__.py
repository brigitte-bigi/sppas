# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.services.filters.__init__.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The init file of the service of the filters package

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

from .filters_choices import swappFilterChoices
from .filters_criterion import swappFilterCriterion
from .filters_relation import swappFilterRelation
from .filters_acceptance import swappFilterAcceptance
from .filters_setting import swappFilterSetting
from .filters_tier import swappFilterTier
from .filters_record import swappFiltersRecord
from .filters_view import swappFiltersView
from .filters_controller import swappFiltersController
from .filters_manager import swappFiltersManager

# -----------------------------------------------------------------------

__all__ = (
    "swappFilterChoices",
    "swappFilterCriterion",
    "swappFilterRelation",
    "swappFilterAcceptance",
    "swappFilterSetting",
    "swappFilterTier",
    "swappFiltersRecord",
    "swappFiltersView",
    "swappFiltersController",
    "swappFiltersManager"
)
