"""
:filename: sppas.ui.swapp.app_tailorphon.views.nodes.pronunciation_node.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The field where the user writes a pronunciation, with its KeyPiano.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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
from sppas.core.coreutils import sppasTypeError

from ...records.field import swappField
from ...tailorphon_msg import MSG_CLEAR_PRONUNCIATION
from ...tailorphon_msg import MSG_DELETE_PHONEME
from ...tailorphon_msg import MSG_PHONEMES

from .tags import swappTailorphonTags

# ---------------------------------------------------------------------------


class swappPronunciationNode(TagNode):
    """A field to write a pronunciation, with its label and a keyboard of phonemes.

    The keyboard is under the field, with one key for each phoneme of the dictionary,
    in X-SAMPA. A click on a key adds the phoneme at the end of the field, after the
    separator. The user can also write directly in the field.

    There is no keyboard while the dictionary has no phoneme.

    """

    def __init__(self, parent: str, field: swappField, label: str, phonemes: list):
        """Create the field of a pronunciation.

        :param parent: (str) Identifier of the parent node
        :param field: (swappField) The field of the record
        :param label: (str) What is written in the field
        :param phonemes: (list of str) The phonemes of the dictionary
        :raises: sppasTypeError: One of them is of a wrong type
        :raises: sppasValueError: An identifier is empty, or it has a whitespace

        """
        if isinstance(field, swappField) is False:
            raise sppasTypeError(field, "swappField")

        # The name of the field is also its identifier.
        swappTailorphonTags.test_identifier(parent)
        swappTailorphonTags.test_identifier(field.name)

        if isinstance(label, str) is False:
            raise sppasTypeError(label, "str")

        if isinstance(phonemes, list) is False:
            raise sppasTypeError(phonemes, "list")

        super(swappPronunciationNode, self).__init__(parent, None, "div")

        _label = HTMLNode(self.identifier, None, "label", value=label, attributes={"for": field.name})
        self.append_child(_label)

        _input = swappTailorphonTags.create_input(self.identifier, field)
        self.append_child(_input)

        if len(phonemes) > 0:
            self.__append_piano(field.name, phonemes)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_piano(self, name: str, phonemes: list) -> None:
        """Append the KeyPiano of the field.

        :param name: (str) Name of the field
        :param phonemes: (list of str) The phonemes, one per key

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

        # Some X-SAMPA symbols, like "<" or "&", have to be escaped in HTML.
        for _phoneme in phonemes:
            _key = HTMLNode(_keys.identifier, None, "button", value=html.escape(_phoneme))
            _key.add_attribute("type", "button")
            _key.add_attribute("class", "wexa-key-piano-key")
            _key.add_attribute("value", html.escape(_phoneme, quote=True))
            _keys.append_child(_key)
