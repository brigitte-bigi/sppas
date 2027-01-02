# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.normalize.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Multilingual Text Normalization of an utterance.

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
import logging

from sppas.core.coreutils import sppasUnicode, u
from sppas.src.resources.vocab import sppasVocabulary
from sppas.src.resources.dictrepl import sppasDictRepl

from .orthotranscription import sppasOrthoTranscription
from .tokenize import sppasTokenSegmenter
from .language import sppasLangISO
from .splitter import sppasSimpleSplitter
from .num2text import sppasNumConstructor
from .cutparser import TextCutParser

# ---------------------------------------------------------------------------


class DictReplUTF8(sppasDictRepl):
    """Replacement dictionary of UTF8 characters that caused problems.

    This is a hack to match with our dictionaries...

    TODO: This class should read an external replacement file...

    """

    def __init__(self) -> None:
        """Create the dictionary with its replacements."""
        super(DictReplUTF8, self).__init__(None, nodump=True)

        self.add(u("æ"), u("ae"))
        self.add(u("œ"), u("oe"))
        self.add(u("Æ"), u("AE"))
        self.add(u("Œ"), u("OE"))
        self.add(u("，"), u(", "))
        self.add(u("”"), u('"'))
        self.add(u("“"), u('"'))
        self.add(u("。"), u(". "))
        self.add(u("》"), u('"'))
        self.add(u("《"), u('"'))
        self.add(u("«"), u('"'))
        self.add(u("»"), u('"'))
        self.add(u("’"), u("'"))

# ---------------------------------------------------------------------------


class TextNormalizer(object):
    """Multilingual text normalization

    """
    def __init__(self, vocab: sppasVocabulary | None = None, lang: str = "und") -> None:
        """Create a TextNormalizer instance.

        :param vocab: (sppasVocabulary|None) The list of words of the language
        :param lang: (str) the language code in iso639-3.

        """
        # resources
        self.dicoutf = DictReplUTF8()
        self.repl = sppasDictRepl(None)
        self.punct = sppasVocabulary()
        self.vocab = vocab
        if vocab is None:
            self.vocab = sppasVocabulary()
        self.num_dict = sppasDictRepl(None)

        # members
        self.lang = lang
        self.delimiter = ' '
        self._cutp = TextCutParser()

    # -----------------------------------------------------------------------

    def get_vocab_filename(self) -> str:
        """Return the name of the file the list of words comes from.

        :return: (str)

        """
        return self.vocab.get_filename()

    # -----------------------------------------------------------------------
    # Options
    # -----------------------------------------------------------------------

    def set_delim(self, delim: str) -> None:
        """Set the delimiter, used to separate tokens.

        :param delim: (str) a unicode character.

        """
        self.delimiter = delim

    # -----------------------------------------------------------------------

    def set_vocab(self, vocab: sppasVocabulary) -> None:
        """Set the lexicon.

        :param vocab: (sppasVocabulary) The list of words of the language

        """
        # TODO: test instance

        self.vocab = vocab

    # -----------------------------------------------------------------------

    def set_repl(self, repl: sppasDictRepl) -> None:
        """Set the dictionary of replacements.

        :param repl: (sppasDictRepl) The replacements of some symbols

        """
        # TODO: test instance

        self.repl = repl

    # -----------------------------------------------------------------------

    def set_punct(self, punct: sppasVocabulary) -> None:
        """Set the list of punctuation.

        :param punct: (sppasVocabulary) The punctuation marks

        """
        # TODO: test instance

        self.punct = punct

    # -----------------------------------------------------------------------

    def set_lang(self, lang: str) -> None:
        """Set the language.

        :param lang: (str) the language code in iso639-3 (fra, eng, vie...).

        """
        self.lang = lang

    # -----------------------------------------------------------------------

    def set_num(self, num_dict: sppasDictRepl) -> None:
        """Set the dictionary of numbers.

        :param num_dict: (sppasDictRepl) The numbers and their written forms

        """
        self.num_dict = num_dict
        try:
            sppasNumConstructor.construct(self.lang, self.num_dict)
            logging.info('Conversion of numbers enabled for language {:s}'
                         ''.format(self.lang))
        except Exception as e:
            logging.error('Conversion of numbers will be disabled due to the '
                          'following error: {:s}'.format(str(e)))

    # -----------------------------------------------------------------------
    # Language independent modules (or not!)
    # -----------------------------------------------------------------------

    def replace(self, utt: list) -> list:
        """Examine tokens and performs some replacements.

        A dictionary with symbols contains the replacements to operate.

        :param utt: (list of str) the tokens of the utterance
        :return: (list of str)

        """
        # Specific case of float numbers
        sent = ' '.join(utt)
        sent = re.sub(u('([0-9])\\.([0-9])'),
                      u(r'\1 NUMBER_SEP_POINT \2'), sent)
        sent = re.sub(u('([0-9])\\,([0-9])'),
                      u(r'\1 NUMBER_SEP \2'), sent)
        sent = sppasUnicode(sent).to_strip()
        _utt = sent.split()

        # Other generic replacements
        _result = list()
        for s in _utt:
            if self.repl.is_key(s):
                s = s.replace(s, self.repl.replace(s))
            _result.append(sppasUnicode(s).to_strip())

        return _result

    # -----------------------------------------------------------------------

    def tokenize(self, utt: list) -> list:
        """Tokenize is the text segmentation, ie segment into tokens.

        :param utt: (list of str) the tokens of the utterance
        :return: (list of str) the words of the utterance

        """
        tok = sppasTokenSegmenter(self.vocab)

        # rules for - ' .
        unbind_result = tok.unbind(utt)

        # longest matching for whitespace
        if sppasLangISO.without_whitespace(self.lang):
            tok.set_separator("")
            tok.set_aggregate_max(15)

        bind_result = tok.bind(unbind_result)

        # restore default values to the tokenizer
        tok.set_aggregate_max()
        tok.set_separator()

        return bind_result

    # -----------------------------------------------------------------------

    def numbers(self, utt: list) -> list:
        """Convert numbers to their written form.

        :param utt: (list of str) the tokens of the utterance
        :return: (list of str) the same list if the conversion is disabled

        """
        try:
            num2letter = sppasNumConstructor.construct(self.lang, self.num_dict)
        except:
            return utt

        try:
            _result = list()
            for token in utt:
                if token.isdecimal() is True:
                    _result.append(num2letter.convert(token))
                else:
                    _result.append(token)

            return _result

        except Exception as e:
            logging.error('Conversion of numbers disabled due to the '
                          'following error: {:s}'.format(str(e)))
            return utt

    # -----------------------------------------------------------------------

    def lower(self, utt: list) -> list:
        """Lower a list of strings.

        :param utt: (list of str) the tokens of the utterance
        :return: (list of str)

        """
        _utt = list()
        for tok in utt:
            # if it's not an already phonetized string:
            if "/" not in tok:
                _utt.append(sppasUnicode(tok).to_lower())
            else:
                _utt.append(tok)

        return _utt

    # -----------------------------------------------------------------------

    def remove(self, utt: list, wlist: sppasVocabulary) -> list:
        """Remove data of an utterance if included in a dictionary.

        Only used to remove punctuation.

        :param utt: (list of str) the tokens of the utterance
        :param wlist: (sppasVocabulary) the tokens to remove
        :return: (list of str)

        """
        _utt = []
        for tok in utt:
            tok = sppasUnicode(tok).to_strip()
            if wlist.is_unk(tok) is True \
                    and "gpd_" not in tok \
                    and "ipu_" not in tok:
                _utt.append(tok)

        return _utt

    # -----------------------------------------------------------------------
    # The main normalizer is HERE!
    # -----------------------------------------------------------------------

    def normalize(self, entry: str, actions: list = []) -> list:
        """Tokenize an utterance.

        :param entry: (str) the string to normalize
        :param actions: (list) the modules/options to enable.

            - "std": generated the standard orthography instead of the faked one
            - "replace": use a replacement dictionary
            - "tokenize": tokenize the entry
            - "numbers": convert numbers to their written form
            - "lower": change case of characters to lower
            - "punct": remove punctuation

        :return: (list of str) the list of normalized tokens

        Important:
        An empty actions list or a list containing only "std" means to
        enable all actions.

        """
        _str = sppasUnicode(entry).to_strip()

        # Remove UTF-8 specific characters that are not in our dictionaries!
        for key in self.dicoutf:
            _str = _str.replace(key, self.dicoutf.replace(key))

        # Remove cut information -- new in SPPAS 4.11
        _cuts = self._cutp.parse_cut(_str)
        if len(_cuts) > 0:
            _str = " ".join(s[0] for s in _cuts)

        # Clean the Enriched Orthographic Transcription
        ortho = sppasOrthoTranscription()
        _str = ortho.clean_toe(_str)
        if "std" in actions:
            _str = ortho.toe_spelling(_str, True)
        else:
            _str = ortho.toe_spelling(_str, False)

        # Split using whitespace or characters.
        splitter = sppasSimpleSplitter(self.lang, self.repl, vocab=self.vocab)
        utt = splitter.split(_str)

        # The entry is now a list of strings on which we'll perform actions
        # -----------------------------------------------------------------
        if len(actions) == 0 or (len(actions) == 1 and "std" in actions):
            actions.append("replace")
            actions.append("tokenize")
            actions.append("numbers")
            actions.append("lower")
            actions.append("punct")

        if "replace" in actions:
            utt = self.replace(utt)

        if "tokenize" in actions:
            utt = self.tokenize(utt)

        if "numbers" in actions:
            utt = self.numbers(utt)

        if "lower" in actions:
            utt = self.lower(utt)

        utt = TextNormalizer.variants(utt)

        if "punct" in actions:
            utt = self.remove(utt, self.punct)

        utt = TextNormalizer.__stick_liaisons(utt)

        return [sppasUnicode(s).to_strip() for s in utt]

        # Until SPPAS 1.9.5:
        # result = ""
        # for s in utt:
        #     s = sppasUnicode(s).to_strip()
        #     result = result + " " + s.replace(" ", "_")
        # result = sppasUnicode(result).to_strip()
        # if len(result) == 0:
        #     return ""  # Nothing valid!
        # return result.replace(" ", self.delimiter)

    # -----------------------------------------------------------------------

    @staticmethod
    def __stick_liaisons(utt: list) -> list:
        """Stick the un-regular liaisons to the previous token.

        For example, "les" "=z=" "amis" are turned into "les-z" "amis". The
        liaison is a token, like "z", if there is no word before it.

        :param utt: (list of str) the tokens of the utterance
        :return: (list of str)

        """
        _utt = list()
        for tok in utt:
            if sppasOrthoTranscription.is_liaison(tok) is False:
                _utt.append(tok)
            elif len(_utt) > 0 and _utt[-1][-1:].isalnum() is True:
                _utt[-1] = _utt[-1] + "-" + tok[1:-1]
            else:
                _utt.append(tok[1:-1])

        return _utt

    # -----------------------------------------------------------------------

    @staticmethod
    def variants(utt: list) -> list:
        """Convert strings that are variants in the utterance.

        :param utt: (list of str) the tokens of the utterance
        :return: (list of str) the variants of a token are like "{a|b}"

        """
        c = " ".join(utt)
        c = c.replace('{ ', '{')
        c = c.replace(' }', '}')
        c = c.replace(' | ', '|')

        inside = False
        cc = u("")
        for i, character in enumerate(c):
            if character == "{":
                inside = True
            elif character == "}":
                inside = False

            if inside is True:
                if character == " ":
                    cc += u("_")
                else:
                    cc += character
            else:
                cc += character
        return cc.split()
