"""
:filename: sppas.ui.swapp.app_tailorphon.models.action_names.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The names used to describe the actions of the Tailorphon application.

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

from sppas.ui.swapp.swapp_base.swapp_names import swappBaseNames

# ---------------------------------------------------------------------------


class swappActionNames(swappBaseNames):
    """Representation of the non-modifiable names an action is described with.

    An action of the page has a kind, which says which class does it:

        - loading: another dictionary is loaded;
        - search: something is searched in the dictionary, and shown in a dialog;
        - syllabification: the dictionary is syllabified;
        - modification: a token or a pronunciation is changed;
        - saving: a file is written for the user.

    Its button is in a group: the menu, or a domain of the action bar, which are
    consultation, modification, verification, suggestion, rules and corpus.

    It is given something by the user:

        - token: a token;
        - pronunciations: the pronunciations of a new token;
        - pronunciation: a new pronunciation of the token;
        - variant: one of the pronunciations of the token;
        - replacement: the pronunciation which replaces the variant;
        - rank: the rank of a removed token;
        - criteria: the criteria, and which pronunciations are kept;
        - rules_language: the language whose syllabification rules are applied;
        - ngrams: the n of the n-grams, and their unit;
        - thresholds: the thresholds a pronunciation is suspicious with;
        - exported: what is exported, the dictionary or its lexicon, and how.

    And it requires something to be available:

        - local_server: the server is the one of the computer of the user;
        - reference: SPPAS provides at least one dictionary;
        - dictionary: a dictionary is open;
        - syllabifier: SPPAS syllabifies at least one language;
        - removed_token: at least one token was removed.

    :example:
    >>> names = swappActionNames()
    >>> names.search
    "search"

    """

    def __init__(self):
        """Create the names an action is described with."""
        super().__init__(
            loading="loading",
            search="search",
            syllabification="syllabification",
            modification="modification",
            saving="saving",
            menu="menu",
            consultation="consultation",
            verification="verification",
            suggestion="suggestion",
            rules="rules",
            corpus="corpus",
            token="token",
            pronunciations="pronunciations",
            pronunciation="pronunciation",
            variant="variant",
            replacement="replacement",
            rank="rank",
            criteria="criteria",
            rules_language="rules_language",
            ngrams="ngrams",
            thresholds="thresholds",
            exported="exported",
            local_server="local_server",
            reference="reference",
            dictionary="dictionary",
            syllabifier="syllabifier",
            removed_token="removed_token"
        )

# ---------------------------------------------------------------------------


action_names = swappActionNames()
