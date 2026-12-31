"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_extras.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The names of what the Tailorphon application has to show.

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


class swappExtras(swappBaseNames):
    """Representation of the non-modifiable names of what is to be shown.

    The controllers put things in the record, under these names, and the views
    get them:

        - relevant, asked: the tasks which are available, and the current one;
        - resources: what SPPAS and the computer provide to load a dictionary;
        - form, proposed: the action whose form is shown, and what its fields have;
        - pronunciations, state: the rows of the dictionary, its file and if it is saved;
        - rows: the rows of the only token which was changed;
        - removed: the tokens which were removed together;
        - result: what a search found;
        - question: what is asked before something is replaced, or before tokens are removed;
        - written: the file which was written for the user;
        - error, failure: the refusal of an action, and the text of a failed process;
        - progress: the long process which is running.

    :example:
    >>> extras = swappExtras()
    >>> extras.question
    "question"

    """

    def __init__(self):
        """Create the names of what is to be shown."""
        super().__init__(
            relevant="relevant",
            asked="asked",
            resources="resources",
            form="form",
            proposed="proposed",
            pronunciations="pronunciations",
            state="state",
            rows="rows",
            removed="removed",
            result="result",
            question="question",
            written="written",
            error="error",
            failure="failure",
            progress="progress"
        )

# ---------------------------------------------------------------------------


tailorphon_extras = swappExtras()
