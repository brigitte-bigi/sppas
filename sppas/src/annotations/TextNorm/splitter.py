# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.splitter.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Split step of the normalization automatic annotation.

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

from sppas.src.resources.dictrepl import sppasDictRepl
from sppas.src.resources.vocab import sppasVocabulary
from sppas.core.coreutils import u
from sppas.core.coreutils import sppasUnicode

from .orthotranscription import sppasOrthoTranscription
from .language import sppasLangISO

# ---------------------------------------------------------------------------


class sppasSimpleSplitter(object):
    """Utterance splitter.

    Module to split a string for the multilingual text normalization system.
    Split an utterance into tokens using whitespace or characters.

    Should be extended to properly split telephone numbers or dates, etc.
    (for written texts).

    """
    def __init__(self, lang: str, dict_replace: sppasDictRepl | None = None, speech: bool = True,
                 vocab: sppasVocabulary | None = None) -> None:
        """Creates a sppasSimpleSplitter.

        :param lang: (str) the language code in iso639-3.
        :param dict_replace: (sppasDictRepl|None) Replacement dictionary
        :param speech: (bool) split transcribed speech vs written text
        :param vocab: (sppasVocabulary|None) The words that are not split

        """
        self.__lang = lang
        self.__speech = speech
        if dict_replace is not None:
            self.__repl = dict_replace
        else:
            self.__repl = sppasDictRepl(None)
        self.__vocab = vocab
        if vocab is None:
            self.__vocab = sppasVocabulary()

    # -----------------------------------------------------------------------

    def split_characters(self, utt: str) -> str:
        """Split an utterance by characters.

        The words in Latin letters are not split, and the whitespace between
        two of them is kept.

        :param utt: (str) the utterance (a transcription, a sentence, ...) in utf-8
        :return: (str) the utterance (split character by character, using whitespace)

        """
        # the whitespace before or after a Latin letter separates two tokens
        parts = re.split(u("(?<=[a-zA-ZＡ-Ｔ])\\s+|\\s+(?=[a-zA-ZＡ-Ｔ])"), u(utt))

        # split all characters except numbers and ascii characters
        split_parts = list()
        for part in parts:
            tmp = " ".join(part)
            split_parts.append(re.sub(u("([０-９0-9a-zA-ZＡ-Ｔ_\\s]+\\.?[０-９0-9a-zA-ZＡ-Ｔ_\\s]+)"),
                                      lambda o: u(" %s " % o.group(0).replace(" ", "")), tmp))
        sstr = " ".join(split_parts)

        # and dates...
        if self.__speech is False:
            sstr = re.sub(u("([０-９0-9\\s]+\\.?[月年日\\s]+)"),
                          lambda o: u(" %s " % o.group(0).replace(" ", "")), sstr)
        # and ・
        sstr = re.sub(u('[\\s]*・[\\s]*'), u("・"), sstr)

        return sstr

    # -----------------------------------------------------------------------

    def split(self, utt: str) -> list:
        """Split an utterance using whitespace.

        If the language is character-based, split each character.

        :param utt: (str) an utterance of a transcription, a sentence, ...
        :return: (list of str) the tokens

        """
        s = utt
        if sppasLangISO.without_whitespace(self.__lang) is True:
            # The liaisons, which are the odd items of the list, are not split
            parts = re.split(u("(?<!\\S)(=\\w+=)(?!\\S)"), u(s))
            for i in range(0, len(parts), 2):
                parts[i] = self.split_characters(parts[i])
            s = " ".join(parts)

        toks = list()
        for t in s.split():

            is_word = self.__vocab.is_unk(t.lower()) is False
            is_buzz = t.startswith("$") and t.endswith("$")
            is_liaison = sppasOrthoTranscription.is_liaison(t)

            # if not a phonetized entry, nor a word, nor an entry to anonymize, nor a liaison
            if t.startswith("/") is False and t.endswith("/") is False \
                    and is_word is False and is_buzz is False and is_liaison is False:

                if sppasLangISO.without_whitespace(self.__lang) is False:
                    # Split numbers if stick to characters
                    # attention: do not replace [a-zA-Z] by [\w] (because \w includes numbers)
                    # and not on Asian languages: it can be a tone!
                    t = re.sub(u('([0-9])([a-zA-Z])'), u(r'\1 \2'), t)
                    t = re.sub(u('([a-zA-Z])([0-9])'), u(r'\1 \2'), t)

                # Split some punctuation
                t = re.sub(u('\\[\\]'), u('] ['), t)

                # Split dots if stick to the beginning of a word
                # info: a dot at the end of a word is analyzed by the tokenizer
                t = re.sub(u(' \\.([\\w-])'), u(r' . \1'), t)
                t = re.sub(u('^\\.([\\w-])'), u(r' . \1'), t)

                # Split replacement characters. A key that starts with a letter
                # is a word: it can't be the end of another one.
                for r in self.__repl:
                    if r[0].isalpha() is False and t.endswith(r):
                        t = t[:-len(r)]
                        t = t + ' ' + r

            toks.append(t.strip())

        s = " ".join(toks)

        # Then split each time there is a space and return result
        s = sppasUnicode(s).to_strip()

        return s.split()
