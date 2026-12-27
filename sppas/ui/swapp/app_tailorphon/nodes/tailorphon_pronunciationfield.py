"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_pronunciationfield.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The field of a pronunciation of the Tailorphon application.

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
import html

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.core.config import separators
from sppas.ui import _

from .tailorphon_inputfield import swappInputField

# ---------------------------------------------------------------------------

MSG_PHONEMES = _("Phonemes")
MSG_DELETE_PHONEME = _("Delete the last phoneme")
MSG_CLEAR_PRONUNCIATION = _("Clear the pronunciation")

# ---------------------------------------------------------------------------


class swappPronunciationField(TagNode):
    """A field where the user writes a pronunciation, and the KeyPiano under it.

    The KeyPiano of Whakerexa has one key per phoneme of the dictionary,
    written in X-SAMPA; a key appends its phoneme, with '-' between two
    phonemes. There is none when the dictionary has no phoneme yet.

    """

    def __init__(self, parent: str, name: str, label: str, pronunciation: str, phonemes: tuple):
        """Create the field of a pronunciation.

        :param parent: (str) Identifier of the node the field is appended to
        :param name: (str) The name of the field, which is also its identifier
        :param label: (str) What the field is
        :param pronunciation: (str) The pronunciation the field holds at first, empty if none
        :param phonemes: (tuple of str) The phonemes of the dictionary, one per key

        """
        super(swappPronunciationField, self).__init__(parent, None, "div")
        self.append_child(HTMLNode(self.identifier, None, "label", value=label, attributes={"for": name}))
        self.append_child(swappInputField(self.identifier, name, pronunciation))
        if len(phonemes) > 0:
            self.__append_piano(name, phonemes)

    # -----------------------------------------------------------------------

    def __append_piano(self, name: str, phonemes: tuple) -> None:
        """Append the KeyPiano of the field.

        :param name: (str) The identifier of the field
        :param phonemes: (tuple of str) The phonemes, one per key

        """
        _piano = TagNode(self.identifier, None, "div",
                         attributes={"class": "wexa-key-piano", "id": name + "_piano", "data-target": name,
                                     "data-key-sep": separators.phonemes,
                                     "data-backspace-label": MSG_DELETE_PHONEME,
                                     "data-clear-label": MSG_CLEAR_PRONUNCIATION})
        self.append_child(_piano)
        _keys = TagNode(_piano.identifier, None, "div",
                        attributes={"class": "wexa-key-piano-group", "data-mode": "free",
                                    "role": "group", "aria-label": MSG_PHONEMES})
        _piano.append_child(_keys)
        for _phoneme in phonemes:
            _keys.append_child(HTMLNode(_keys.identifier, None, "button", value=html.escape(_phoneme),
                                        attributes={"type": "button", "class": "wexa-key-piano-key",
                                                    "value": html.escape(_phoneme, quote=True)}))
