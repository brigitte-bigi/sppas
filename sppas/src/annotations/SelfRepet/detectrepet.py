"""
:filename: sppas.src.annotations.SelfRepet.detectrepet.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Detect Self-Repetition of a speaker.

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

from sppas.src.resources import sppasVocabulary

from .datastructs import DataRepetition
from .datastructs import DataSpeaker
from .rules import SelfRules

# ----------------------------------------------------------------------------


class SelfRepetition(DataRepetition):
    """Self-Repetition automatic detection.

    Search for the sources, then find where are the echos.

    A self-repetition is made of words which are repeated by the speaker. The
    source is a sequence of words, and its echo is made of one or several parts:

        - a token which is not in the source can't be in the echo;
        - each token of the source is in one of the parts of its echo;
        - a part which is included in another one is not a part of the echo.

    Only a symbol, like a silence, a pause or a laugh, can be inside a part of
    the echo without being in the source.

    For example, with the tokens "b1 a2 b3 b4 c5 a6", the source is "b1 a2 b3"
    and its echo has two parts: "b4" and "a6". The token "c5" is not in the
    source, so "b4 c5 a6" is not an echo. With the tokens
    "noir1 chat2 noir3 #4 chat5 +6 noir7", the source is "noir1 chat2 noir3" and
    its echo is "chat5 +6 noir7": "noir7" is not another part.

    A repetition which is itself repeated can't be decided without the prosody,
    which is not available here: "chat1 noir2 #3 chat4 noir5 #6 chat7 noir8" is
    either one source with two echos, or two sources. The choice of this
    algorithm is arbitrary, it is two sources: "chat1 noir2" with the echo
    "chat4 noir5", then "chat4 noir5" with the echo "chat7 noir8".

    """

    def __init__(self, stop_list: sppasVocabulary | list | None = None) -> None:
        """Create a new SelfRepetition instance.

        :param stop_list: (sppasVocabulary|list|None) List of un-relevant tokens.

        """
        super(SelfRepetition, self).__init__()
        self.__rules = SelfRules(stop_list)

    # -----------------------------------------------------------------------
    # Detect sources
    # -----------------------------------------------------------------------

    def detect(self, speaker: DataSpeaker, limit: int = 10) -> None:
        """Search for the first self-repetition in tokens.

        :param speaker: (DataSpeaker) All the data of speaker
        :param limit: (int) Go no longer than 'limit' entries in speaker data

        """
        self.reset()

        current_spk = 0
        next_spk = self.get_longest(current_spk, speaker)

        # Stop for searching if end of the data or self-repet found
        while current_spk < len(speaker) and current_spk < limit and \
                self.get_source() is None:

            if next_spk == -1:
                current_spk += 1
            else:
                current_spk = self.select(current_spk, next_spk, speaker)

            next_spk = SelfRepetition.get_longest(current_spk, speaker)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_longest(current: int, speaker: DataSpeaker) -> int:
        """Return the index of the last token of the longest repeated string.

        :param current: (int) Current index in entries of speaker data
        :param speaker: (DataSpeaker) All the data of speaker
        :return: (int) Index or -1

        """
        last_token = -1
        # Get the longest string
        for current_token in range(current, len(speaker)):

            next_word = speaker.get_next_word(current_token)
            repet_idx = speaker.is_word_repeated(current_token,
                                                 next_word, speaker)
            if repet_idx > -1:
                if repet_idx == current_token:
                    return current_token
                last_token = current_token
            else:
                break

        return last_token

    # -----------------------------------------------------------------------

    def select(self, start: int, end: int, speaker: DataSpeaker) -> int:
        """Set the source and its echos, if the repetition is selected by the rules.

        :param start: (int) start index of the entry of the source (speaker)
        :param end: (int) end index of the entry of the source (speaker)
        :param speaker: (DataSpeaker) Entries of speaker
        :return: (int) Index of the entry at which the search has to continue

        """
        source_len = end - start

        if source_len == 0:
            keep_me = self.__rules.rule_one_token(start, speaker)
            if keep_me is True:
                self.set_source(start, start)
                self.find_echos(start, start, speaker)
            current = start + 1

        else:
            keep_me = self.__rules.rule_syntagme(start, end, speaker)
            if keep_me is True:
                self.set_source(start, end)
                self.find_echos(start, end, speaker)
            current = end + 1

        return current

    # -----------------------------------------------------------------------
    # Search for echos (for a given source)
    # -----------------------------------------------------------------------

    def find_echos(self, start: int, end: int, speaker: DataSpeaker) -> None:
        """Find all echos of a source, and add them to this repetition.

        An echo which is included in another one of this source is ignored.

        :param start: (int) start index of the entry of the source (speaker)
        :param end: (int) end index of the entry of the source (speaker)
        :param speaker: (DataSpeaker) All data of speaker

        """
        # Find all repeated tokens of each token of the source
        repeats = list()

        ridx = 0
        i = start
        while i <= end:
            repeats.append(list())
            idx2 = speaker.is_word_repeated(i, end+1, speaker)

            while idx2 != -1:
                repeats[ridx].append(idx2)
                idx2 = speaker.is_word_repeated(i, idx2+1, speaker)
            i += 1
            ridx += 1

        # Filter the repetitions (try to get the longest sequence)
        echos = list()
        if len(repeats) == 1:
            echos.append((repeats[0][0], repeats[0][0]))
        else:
            i = 0
            while i < len(repeats):
                repeated = SelfRepetition.__get_longest_repeated(i, repeats, speaker)
                echos.append((repeated[0], repeated[-1]))
                i += len(repeated)

        self._add_echos(echos)

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_longest_repeated(start: int, repeats: list, speaker: DataSpeaker) -> list:
        """Select the longest echo from start position in repeats.

        The tokens of an echo are consecutive. Only an entry which is not a
        word, like a silence, can be skipped: never a word.

        :param start: (int) Index of a token of the source in repeats
        :param repeats: (list of list of int) Indexes of the repetitions of each token of the source
        :param speaker: (DataSpeaker) All data of speaker
        :return: (list of int) Sorted indexes of the tokens of the echo

        """
        path_repeats = []
        for i in range(len(repeats[start])):
            path_repeats.append([])
            path_repeats[i].append(repeats[start][i])

            for j in range(start+1, len(repeats)):
                prec_value = path_repeats[-1][-1]
                v = 0
                if prec_value not in repeats[j]:
                    if (prec_value+1) not in repeats[j]:
                        if (prec_value+2) not in repeats[j] or speaker.is_word(prec_value+1) is True:
                            if (prec_value-1) not in repeats[j]:
                                break
                            else:
                                v = repeats[j].index(prec_value-1)
                        else:
                            v = repeats[j].index(prec_value+2)
                    else:
                        v = repeats[j].index(prec_value+1)
                else:
                    v = repeats[j].index(prec_value)
                path_repeats[i].append(repeats[j][v])

        # return the (first of the) longest path:
        return sorted(max(path_repeats, key=lambda x: len(x)))
