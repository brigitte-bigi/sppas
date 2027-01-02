# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.orthotranscription.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Manage an enriched orthographic transcription (EOT).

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
import re
from unicodedata import category

from sppas.core.coreutils import sppasUnicode
from sppas.core.coreutils import u

# ---------------------------------------------------------------------------


class sppasOrthoTranscription(object):
    """Manager of an orthographic transcription.

    This is a totally language-independent class. It supports the orthographic
    transcription defined into SPPAS software tool.

    From the manual Enriched Orthographic Transcription, two derived ortho.
    transcriptions are generated automatically by the tokenizer: the "standard"
    transcription (the list of orthographic tokens); the "faked spelling" that
    is a specific transcription from which the obtained phonetic tokens are
    used by the phonetization system.

    The following illustrates an utterance text normalization in French:

    - Transcription:
    j'ai on a j'ai p- (en)fin j'ai trouvé l(e) meilleur moyen c'était d(e) [loger,locher] chez  des amis
    (English translation is: I've we've I've - well I found the best way was to live in friends' apartment')

    - Result of the standard tokens:
    j' ai on a j' ai p- enfin j' ai trouvé le meilleur moyen c' était de loger  chez  des amis

    - Result of the faked tokens:
    j' ai on a j' ai p-   fin j' ai trouvé l  meilleur moyen c' était d  loche  chez  des amis

    """

    def __init__(self) -> None:
        """Create an instance, without any member."""
        pass

    # -----------------------------------------------------------------------

    @staticmethod
    def is_liaison(token: str) -> bool:
        """Return True if the token is an un-regular liaison, like "=z=".

        :param token: (str)
        :return: (bool)

        """
        return re.fullmatch(u(r"=\w+="), token) is not None

    # -----------------------------------------------------------------------

    @staticmethod
    def clean_toe(entry: str) -> str:
        """Clean Enriched Orthographic Transcription.

        The convention includes information that must be removed.

        :param entry: (str) the EOT string
        :return: (str)

        """
        # Proper names: $ name ,P\$ is no longer supported (SPPAS 4.12)
        ### entry = re.sub(u(',\s?[PTS]+\s?[\\/\\\]+\s?\\$'), r'', entry, re.UNICODE)
        ### entry = re.sub(u('\$'), r'$', entry, re.UNICODE)

        # Tags of the activity
        entry = re.sub(u('(gpd_[0-9]+)'), r" ", entry)
        entry = re.sub(u('(gpf_[0-9]+)'), r" ", entry)
        entry = re.sub(u('(ipu_[0-9]+)'), r" ", entry)

        # Remove invalid parenthesis content
        entry = re.sub(u(r'\s+\([\w\xaa-\xff]+\)\s+'), ' ', entry)
        entry = re.sub(u(r'^\([\w\xaa-\xff]+\)\s+'), ' ', entry)
        entry = re.sub(u(r'\s+\([\w\xaa-\xff]+\)$'), ' ', entry)

        entry = re.sub(u(r'\s*\[([^,]+),([^,]+)\]'),
                       sppasOrthoTranscription.__replace, entry)

        return " ".join(entry.split())

    # -----------------------------------------------------------------------

    @staticmethod
    def toe_spelling(entry: str, std: bool = False) -> str:
        """Create a specific spelling from an Enriched Orthographic Transcription.

        :param entry: (str) the EOT string
        :param std: (bool) Standard spelling expected instead of the Faked one.
        :return: (str)

        DevNote: Python’s regular expression engine supports Unicode.
        It can apply the same pattern to either 8-bit (encoded) or
        Unicode strings. To create a regular expression pattern that
        uses Unicode character classes for \\w (and \\s, and \\b), use
        the “(?u)” flag prefix, or the re.UNICODE flag.

        """
        # Ensure all regexp will work!
        _fentry = " " + u(entry) + " "

        if std is False:
            # The un-regular liaisons are kept: the normalizer sticks them to
            # the previous token. The ones that are stuck to the next token are
            # a part of it.
            _fentry = re.sub(u(r'\s=([\w]+)=(?=\S)'), r' \1', _fentry)
        else:
            # Remove liaisons
            _fentry = re.sub(u(r'\s=([\w]+)='), u(' '), _fentry)

        # Laughing sequences and laughter, except in the SAMPA sequences like
        # /l@/: they are the odd items of the list.
        parts = re.split(u(r"(?<=[\s,])(/[^\s\],]+/)(?=[\s\]])"), _fentry)
        for i in range(0, len(parts), 2):
            parts[i] = sppasOrthoTranscription.__laughter(parts[i])
        _fentry = "".join(parts)

        # Noises
        _fentry = re.sub(u(r"([\w\xaa-\xff]+)\*"), u(r"\1 *"), _fentry)
        _fentry = re.sub(u(r"\*([\w\xaa-\xff]+)"), u(r"* \1"), _fentry)

        # Transcriptor comment's: {comment} {com-ment} {comment: hello}
        _fentry = re.sub(u(r'\{[\s\w\xaa-\xff\-:]+\}'), '', _fentry)
        # Transcriptor comment's: [comment]
        _fentry = re.sub(u(r'\[[\s\w\xaa-\xff\-:]+\]'), '', _fentry)

        if std is False:
            # Special elisions (remove parenthesis content)
            _fentry = re.sub(u(r'\([\s\w\xaa-\xff\-\']+\)'), '', _fentry)
        else:
            # Special elisions (keep parenthesis content)
            _fentry = re.sub(u(r'\(([\s\w\xaa-\xff\-]+)\)'), u(r'\1'), _fentry)

        # Morphological variants
        _fentry = re.sub(u(r'\s+\<([\-\'\s\w\xaa-\xff]+),([\-\'\s\w\xaa-\xff]+)\>'), u(r' {\1|\2}'), _fentry)

        if std is False:
            # Special pronunciations (keep right part)
            _fentry = re.sub(u(r"\s+\[([^\[\],]+),([^\[\],]+)\]"), u(r' \2'), _fentry)
        else:
            # Special pronunciations (keep left part)
            _fentry = re.sub(u(r"\s+\[([^\[\],]+),([^\[\],]+)\]"), u(r' \1'), _fentry)

        # Changed in SPPAS 4.12: proper names with "PTS" system  $John Doe, P/$
        # are no longer supported because "$" can be used as a symbol for "dollars"!
        # So it must not be used to represent anything else.
        _fentry = re.sub(u(r',\s?[PTS]+\s?[\/\\]+\s?\$'), '', _fentry)
        # _fentry = re.sub(u('\\$'), '', _fentry, re.UNICODE)

        # specific case with numbers
        _fentry = re.sub(u(r"\s(?=,[0-9]+)"), '', _fentry)

        # ok, now stop regexp and work with unicode:
        _fentry = sppasUnicode(_fentry).to_strip()

        # Either a sequence surrounded by "/", directly in SAMPA like /D-i-s/, or
        # a sequence surrounded by "$" which is to be anonymized, like $John_Doe$, or
        # a sequence with punctuation marks:
        s = []
        entries = _fentry.split()
        for i, c in enumerate(entries):

            is_trunc = c.endswith("-")
            # Check for the SAMPA sequence to assign properly "is_sampa"
            if c.startswith("/") and c.endswith('/') and len(c) > 2:
                is_sampa = True
            else:
                is_sampa = False

            # Introduced in SPPAS 4.12.
            # A sequence between "$" without spaces like: $John_Doe$
            if c.startswith("$") and c.endswith('$') and len(c) > 2:
                is_buzz = True
            else:
                is_buzz = False

            is_liaison = sppasOrthoTranscription.is_liaison(c)

            # if not is_sampa, add a whitespace if some punctuations are stick to a word
            if is_sampa is False and is_buzz is False and is_liaison is False:

                # if there is a series of punctuations at the beginning
                while len(c) > 0 and category(c[0])[0] in ('P', 'S'):
                    s.append(c[0])
                    c = c[1:]

                # if there is a series of punctuations at the end
                end_punct = []
                if is_trunc is False:
                    while len(c) > 0 and category(c[-1])[0] in ('P', 'S'):
                        end_punct.append(c[-1])
                        c = c[:-1]
                if len(end_punct) == 1 and end_punct[0] == u("."):
                    s.append(c+u("."))
                else:
                    s.append(c)
                    if len(end_punct) > 0:
                        s.extend(reversed(end_punct))

            if is_sampa is True or is_buzz is True or is_liaison is True:
                s.append(c)

        return " ".join(s)

    # -----------------------------------------------------------------------

    @staticmethod
    def __laughter(text: str) -> str:
        """Remove the laughing sequences and separate a laughter from a word.

        :param text: (str)
        :return: (str)

        """
        # Laughing sequences
        text = re.sub(u(r"\s?@\s?@\s?"), u(' '), text)

        # Laughter
        text = re.sub(u(r"([\w\xaa-\xff]+)@"), u(r"\1 @"), text)
        return re.sub(u(r"@([\w\xaa-\xff]+)"), u(r"@ \1"), text)

    # -----------------------------------------------------------------------

    @staticmethod
    def __replace(obj: re.Match) -> str:
        """Callback for clean_toe.

        :param obj: (re.Match) the match of a special pronunciation
        :return: (str)

        """
        # Left part
        # Remove parentheses
        left = obj.group(1).replace('(', '')
        left = left.replace(')', '')
        # Replace spaces with underscores
        left = "_".join(left.split())

        # Right part
        # Remove spaces
        right = obj.group(2)
        right = "".join(right.split())
        return " [{:s},{:s}]".format(left, right)
