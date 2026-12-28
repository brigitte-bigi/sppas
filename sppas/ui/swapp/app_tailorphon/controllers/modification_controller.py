"""
:filename: sppas.ui.swapp.app_tailorphon.controllers.modification_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The actions which change a token of the dictionary.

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

from ..tailorphon_exc import swappRefusedAction
from ..tailorphon_exc import swappRefusedFile

from .base_controller import swappBaseController
from .form_controller import swappFormController

# ---------------------------------------------------------------------------


class swappModificationController(swappBaseController):
    """Add, change, remove or restore a token or one of its pronunciations.

    An action changes a single token. The page is not created again: the record is
    given only the new rows of this token, and the state of the dictionary, which
    is no longer saved.

    The form of the action stays in the page, so that the user can do the same
    action on another token. It is given again only if it is no longer right: its
    fields propose data of the dictionary, like the pronunciations of the token or
    the known phonemes, and the action may have changed them.

    """

    # -----------------------------------------------------------------------
    # Protected
    # -----------------------------------------------------------------------

    def _get_failure(self) -> str:
        """Override. Return the reason when the dictionary can't be read (str)."""
        return "not_read"

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Change the dictionary.

        After a restoration, the form always has changed: the token is no
        longer among the removed ones. After the change of a pronunciation,
        the new one is chosen in the form.

        :raises: swappRefusedAction: The reason says why nothing is changed
        :raises: IOError: The dictionary cannot be read

        """
        _task = self._record.get_task()
        _form = swappFormController(self._record, self._model)
        # What the form proposes is compared before and after the change.
        _former = _form.get_proposed(_task)
        _change = self.__change()
        self._record.set_extra("ignored", _change["ignored"])
        self._dictionary.show_token(_change["token"])
        self._dictionary.show_state()
        _proposed = _form.get_proposed(_task)
        # The form is still right: what the user wrote in it is not disturbed.
        if _task != "restore" and _proposed["variants"] == _former["variants"] and \
                _proposed["phonemes"] == _former["phonemes"]:
            return
        if _task == "change_pronunciation":
            # The former pronunciation does not exist any more: the new one is selected instead.
            _proposed["pronunciation"] = _change["pronunciation"]
        self._record.set_extra("proposed", _proposed)
        self._record.set_extra("form", _task)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __change(self) -> dict:
        """Change the dictionary, and return what was changed.

        :raises: swappRefusedAction: The change is refused, or the dictionary could not be written
        :raises: swappRefusedFile: The dictionary is too large
        :return: (dict) The token, its new pronunciation, and the ignored ones

        """
        _task = self._record.get_task()
        _token = self._record.get_token()
        _pronunciation = self._record.get_pronunciation()
        try:
            if _task == "add_token":
                return self._model.add_token(_token, self._record.get_pronunciations())
            if _task == "remove_token":
                return self._model.remove_token(_token)
            if _task == "add_pronunciation":
                return self._model.add_pronunciation(_token, _pronunciation)
            if _task == "change_pronunciation":
                return self._model.change_pronunciation(_token, _pronunciation, self._record.get_new_pronunciation())
            if _task == "remove_pronunciation":
                return self._model.remove_pronunciation(_token, _pronunciation)
            return self._model.restore(self._record.get_rank())
        # It is an OSError too, but its reason is already known.
        except swappRefusedFile:
            raise
        except OSError as e:
            logging.error("The dictionary could not be changed: {}".format(e))
            raise swappRefusedAction("not_changed")
