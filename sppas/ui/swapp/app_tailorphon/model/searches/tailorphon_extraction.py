"""
:filename: sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_extraction.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The extraction of tokens of the Tailorphon application.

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

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError
from sppas.ui import _

from ....services.filters.filters_acceptance import MSG_EXPECTED_REGEXP

from ...types.tailorphon_columns import swappColumns
from ...types.tailorphon_criteria import swappCriteria
from ...types.tailorphon_refusedaction import swappRefusedAction
from ...types.tailorphon_tasks import swappTasks

from .tailorphon_basesearch import swappBaseSearch

# ---------------------------------------------------------------------------

MSG_SYLLABLES_EXPECTED = _("A criterion on the syllables requires that the dictionary is syllabified.")

# ---------------------------------------------------------------------------


class swappExtractionSearch(swappBaseSearch):
    """Extract the tokens that meet criteria."""

    NAME = swappTasks.EXTRACT
    MESSAGE = _("Extracting the tokens")
    TITLE = _("The extracted tokens")

    def __init__(self, criteria: swappCriteria):
        """Create the extraction of tokens.

        :param criteria: (swappCriteria) The criteria

        """
        self.__criteria = criteria

    # -----------------------------------------------------------------------

    @classmethod
    def parse(cls, given: dict) -> swappExtractionSearch:
        """Override. Return the search of the given strings.

        :param given: (dict) As get_given() returns it
        :return: (swappExtractionSearch)

        """
        return cls(swappCriteria.parse(given))

    # -----------------------------------------------------------------------

    def get_given(self) -> dict:
        """Override. Return the criteria (dict)."""
        return self.__criteria.serialize()

    # -----------------------------------------------------------------------

    def _get_given_texts(self) -> list:
        """Override. Return the criteria in words (list of str)."""
        return [self.__criteria.get_text()]

    # -----------------------------------------------------------------------

    def test(self, model) -> None:
        """Override. Raise an exception if one of the criteria can't be compared.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :raises: swappRefusedAction: Its text says why, and is empty when the page can't ask for it

        """
        if self.__criteria.bears_on(swappColumns.SYLLABLES) is True and model.is_syllabified() is False:
            raise swappRefusedAction(MSG_SYLLABLES_EXPECTED)
        try:
            model.test_criteria(self.__criteria)
        except sppasValueError as e:
            logging.error("A regular expression is not valid: {}".format(e))
            raise swappRefusedAction(MSG_EXPECTED_REGEXP)
        except sppasKeyError as e:
            logging.error("The criteria are not the ones of a page: {}".format(e))
            raise swappRefusedAction("")

    # -----------------------------------------------------------------------

    def _get_rows(self, model) -> list:
        """Override. Return a token and one of its pronunciations each.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :return: (list of tuple)

        """
        return model.extract(self.__criteria)
