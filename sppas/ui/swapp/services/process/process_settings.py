# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.services.process.process_settings.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Durations of the follow-up of a long process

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

from ...swapp_core.swappsg import swapp_settings

# ---------------------------------------------------------------------------


class swappProcessSettings:
    """Durations of the follow-up of a long process, in seconds.

    They are set by the person in the Configuration page, and held by the
    settings of swapp, with their default values. This class is the only one
    of the service which knows where they are.

    """

    # The shortest interval between two questions, or between two moments.
    SHORTEST_INTERVAL = 1

    # A slow computer misses some moments, and its process goes all the same.
    MISSED_MOMENTS = 3

    # -----------------------------------------------------------------------

    @staticmethod
    def get_question_interval() -> int:
        """Return how often the page asks where a process stands.

        :return: (int) Number of seconds between two questions

        """
        return max(swapp_settings.process_question_interval, swappProcessSettings.SHORTEST_INTERVAL)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_moment_interval() -> int:
        """Return how often it is written that a process still goes.

        :return: (int) Number of seconds between two moments

        """
        return max(swapp_settings.process_moment_interval, swappProcessSettings.SHORTEST_INTERVAL)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_interrupted_after() -> int:
        """Return after how long a process is interrupted, or SPPAS does not answer any more.

        :return: (int) Number of seconds, never less than three times the interval of the moments

        """
        _shortest = swappProcessSettings.MISSED_MOMENTS * swappProcessSettings.get_moment_interval()

        return max(swapp_settings.process_interrupted_after, _shortest)
