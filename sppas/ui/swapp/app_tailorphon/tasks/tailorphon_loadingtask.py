"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_loadingtask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The base class of the tasks which load a dictionary of the Tailorphon application.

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
import re

from sppas.ui import _

from ...services.files.files_provision import MSG_NO_DEPOSIT_FOLDER

from ..types.tailorphon_answers import swappAnswers
from ..types.tailorphon_events import swappEvents
from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_origin import swappDictionaryOrigin
from ..types.tailorphon_refusedaction import swappRefusedAction
from ..types.tailorphon_shown import swappShown

from .tailorphon_basetask import swappBaseTask

# ---------------------------------------------------------------------------

MSG_NO_LANGUAGE = _("Choose the language of the dictionary, or give a new one.")
MSG_NO_CODE = _("A new language must have a code.")
MSG_WRONG_CODE = _("The code of a language has at most 8 characters: letters without accent, digits and \"_\".")
MSG_LANGUAGE_EXISTS = _("SPPAS already provides a language with the code \"{:s}\".")
MSG_NO_FOLDER = _("The folder of the dictionary could not be created.")
MSG_REPLACE = _("The dictionary that is open has changes that are not saved. Do you want to replace it?")

# ---------------------------------------------------------------------------


class swappLoadingTask(swappBaseTask):
    """A task which loads a dictionary in the folder of the session.

    The dictionary takes the place of the one that is open: the page is asked
    for once the process has ended.

    """

    EVENT = swappEvents.PAGE

    # What the code of a new language is made of: it is the name of a file.
    __CODE_PATTERN = "[A-Za-z0-9_]{1,8}"

    def _can_replace(self) -> bool:
        """Return True if another dictionary can take the place of the one that is open.

        When this one has changes that are not saved, the user is asked first,
        and nothing is replaced until they answer yes. When it no longer
        stands in the folder of the session, there is nothing to replace.

        :raises: swappRefusedAction: The dictionary that is open can't be read
        :return: (bool) True when no dictionary is open

        """
        if self._record.is_open() is False or self._record.get_answer() == swappAnswers.YES:
            return True
        if self._record.get_answer() == swappAnswers.NO:
            return False
        if self._model.has_dictionary() is False:
            return True

        try:
            _saved = self._model.read_state().is_saved()
        except Exception as e:
            logging.error("The state of the dictionary could not be read: {}".format(e))
            raise swappRefusedAction(swappFailures().get_text(swappFailures.NOT_READ))

        if _saved is False:
            self._record.show(swappShown.QUESTION, MSG_REPLACE)
        return _saved

    # -----------------------------------------------------------------------

    def _make_folder(self) -> None:
        """Ask for the folder of the session, when there is none yet, and put its name in the record.

        :raises: swappRefusedAction: There is none

        """
        try:
            _folder = self._model.make_folder()
        except OSError as e:
            logging.error("The folder of the session could not be made: {}".format(e))
            raise swappRefusedAction(MSG_NO_FOLDER)
        if len(_folder) == 0:
            raise swappRefusedAction(MSG_NO_DEPOSIT_FOLDER)

        self._record.set_deposit_folder(_folder)

    # -----------------------------------------------------------------------

    def _test_language(self, origin: swappDictionaryOrigin) -> None:
        """Raise an exception if a dictionary can't be written for a language.

        Two codes which differ only by the case are the same one: their files
        can be the same file.

        :param origin: (swappDictionaryOrigin) The language of SPPAS, or the code of a new one
        :raises: swappRefusedAction: The language is unknown, or the code is missing, wrong or the one of a language

        """
        _languages = self._model.get_langlist()
        if origin.is_new_language() is False:
            if origin.get_language() not in _languages:
                raise swappRefusedAction(MSG_NO_LANGUAGE)
            return

        if len(origin.get_code()) == 0:
            raise swappRefusedAction(MSG_NO_CODE)
        if re.fullmatch(swappLoadingTask.__CODE_PATTERN, origin.get_code()) is None:
            raise swappRefusedAction(MSG_WRONG_CODE)
        for _language in _languages:
            if _language.lower() == origin.get_code().lower():
                raise swappRefusedAction(MSG_LANGUAGE_EXISTS.format(_language))

    # -----------------------------------------------------------------------

    def _load(self, source: str, phonemes: list) -> None:
        """Start the process which loads the dictionary of a file, for the language of the record.

        :param source: (str) Name of the file of the dictionary, with its path
        :param phonemes: (list of swappPhoneme) The phonemes SPPAS provides if the file is in IPA, empty otherwise
        :raises: swappRefusedAction: The process could not be started

        """
        self._start(self._model.tailor, (source, self._record.get_origin(), phonemes),
                    self._model.get_loading_message(source))
