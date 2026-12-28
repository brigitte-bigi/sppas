"""
:filename: sppas.ui.swapp.app_tailorphon.views.message_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the page says of an action, in words.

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

from ..tailorphon_exc import swappRefusal
from ..tailorphon_msg import MSG_ERRORS
from ..tailorphon_msg import MSG_IGNORED_EMPTY
from ..tailorphon_msg import MSG_IGNORED_TWICE
from ..tailorphon_msg import MSG_PROGRESS
from ..tailorphon_msg import MSG_QUESTIONS

# ---------------------------------------------------------------------------


class swappMessageView:
    """Write the messages to the user.

    The model and the controllers never write a text: they give the name of what
    happened, and the values which are concerned. This class gives the corresponding
    message, in the language of the user:

        - why an action was refused, or why it failed;
        - the question which is asked before something is replaced;
        - the pronunciations which were ignored when a token was added;
        - what a long process is doing.

    :example:
    >>> swappMessageView().write_error(swappRefusal("unknown_token", "petiit"))
    'The dictionary does not contain "petiit".'

    """

    def write_error(self, error: swappRefusal) -> str:
        """Return why an action is refused, or why it failed.

        :param error: (swappRefusal) The reason, with the values it bears on
        :raises: KeyError: The reason is unknown
        :return: (str)

        """
        return MSG_ERRORS[error.get_reason()].format(*error.get_values())

    # -----------------------------------------------------------------------

    def write_question(self, question: dict) -> str:
        """Return what is asked before something is replaced.

        :param question: (dict) The name of the question, and the file it bears on, empty if none
        :raises: KeyError: The question is unknown
        :return: (str)

        """
        # Only the name of the file is shown, without its path.
        return MSG_QUESTIONS[question["name"]].format(os.path.basename(question["filename"]))

    # -----------------------------------------------------------------------

    def write_ignored(self, pronunciations: list) -> str:
        """Return which pronunciations of a new token were ignored.

        :param pronunciations: (list of str) An empty string, or the one which was given more than once each
        :return: (str) Empty if none was ignored

        """
        _texts = list()
        for _pronunciation in pronunciations:
            if len(_pronunciation) == 0:
                _texts.append(MSG_IGNORED_EMPTY)
            else:
                _texts.append(MSG_IGNORED_TWICE.format(_pronunciation))
        return " ".join(_texts)

    # -----------------------------------------------------------------------

    def write_progress(self, doing: str, filename: str = "") -> str:
        """Return what a long process does.

        :param doing: (str) What it does: the task of a search, "load", "syllabify" or "save_result"
        :param filename: (str) The file which is loaded, or the code of the language of a dictionary with no entry
        :raises: KeyError: What it does is unknown
        :return: (str)

        """
        return MSG_PROGRESS[doing].format(os.path.basename(filename))
