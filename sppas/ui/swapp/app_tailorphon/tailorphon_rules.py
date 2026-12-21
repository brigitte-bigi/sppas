"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_rules.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Phonological rules of the Tailorphon application.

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

# ---------------------------------------------------------------------------


class swappPhonologicalRule:
    """A phonological rule, which the domain Phonological rules writes.

    Its content follows the open question of the phonological rule.

    """

    pass

# ---------------------------------------------------------------------------


class swappModelRules:
    """The domain Phonological rules: the treatments T25 and T26.

    The content of a phonological rule follows the open question of the
    phonological rule.

    """

    def write_rule(self, rule) -> None:
        """Write a phonological rule.

        :param rule: The rule
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def apply_rules(self) -> None:
        """Add to the tokens the pronunciations the rules produce.

        :raises: NotImplementedError

        """
        raise NotImplementedError
