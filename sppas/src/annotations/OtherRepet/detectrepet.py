# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.OtherRepet.detectrepet.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Detection of other-repetitions.

.. _This file is part of SPPAS: <https://sppas.org/>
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

from ..SelfRepet.datastructs import DataRepetition
from ..SelfRepet.datastructs import DataSpeaker

from .rules import OtherRules

# ---------------------------------------------------------------------------


class OtherRepetition(DataRepetition):
    """Other-Repetition automatic detection.

    Search for the sources, then find where are the echos. The definition of an
    echo and of its parts is the one of SelfRepetition.

    """
    def __init__(self, stop_list: sppasVocabulary | list | None = None) -> None:
        """Create a new OtherRepetition instance.

        :param stop_list: (sppasVocabulary|list|None) List of un-relevant tokens.

        """
        super(OtherRepetition, self).__init__()
        # List of all echos, without selection
        self.__all_echos = list()
        # The rules
        self.__rules = OtherRules(stop_list)

    # -----------------------------------------------------------------------
    # Detect sources
    # -----------------------------------------------------------------------

    def detect(self, speaker1: DataSpeaker, speaker2: DataSpeaker, limit: int = 10) -> None:
        """Search for the first other-repetition in tokens.

        :param speaker1: (DataSpeaker) Entries of speaker 1
        :param speaker2: (DataSpeaker) Entries of speaker 2
        :param limit: (int) Go no longer than 'limit' entries of speaker 1

        """
        self.reset()

        current_spk1 = 0
        next_spk1 = self.get_longest(current_spk1, speaker1, speaker2)

        while current_spk1 < len(speaker1) and current_spk1 < limit and self.get_source() is None:

            if next_spk1 == -1:
                current_spk1 += 1
            else:
                current_spk1 = self.select(current_spk1, next_spk1, speaker1, speaker2)

            next_spk1 = OtherRepetition.get_longest(current_spk1, speaker1, speaker2)

    # -----------------------------------------------------------------------

    def get_all_echos(self) -> list:
        """Return a list of indexes of all the repeated echos in speaker2.

        :return: (list of int) Sorted indexes

        """
        tmp = list()
        for x in self.__all_echos:
            tmp.extend(x)
        return sorted(tmp)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_longest(current1: int, speaker1: DataSpeaker, speaker2: DataSpeaker) -> int:
        """Return the index of the last token of the longest repeated string.

        :param current1: (int) Current index in entries of speaker 1
        :param speaker1: (DataSpeaker) Entries of speaker 1
        :param speaker2: (DataSpeaker) Entries of speaker 2
        :return: (int) Index or -1

        """
        last_token = -1
        # Get the longest string
        for t in range(current1, len(speaker1)):

            param2 = 0
            spk = speaker2

            # search
            repet_idx = speaker1.is_word_repeated(t, param2, spk)
            if repet_idx > -1:
                last_token = t
            else:
                break

        return last_token

    # -----------------------------------------------------------------------

    def select(self, start: int, end: int, speaker1: DataSpeaker, speaker2: DataSpeaker) -> int:
        """Set the source and its echos, if the repetition is selected by the rules.

        :param start: (int) start index of the entry of the source (speaker1)
        :param end: (int) end index of the entry of the source (speaker1)
        :param speaker1: (DataSpeaker) Entries of speaker 1
        :param speaker2: (DataSpeaker) Entries of speaker 2
        :return: (int) Index of the entry at which the search has to continue

        """
        # Rule 1: keep any repetition containing at least 1 relevant token
        keep_me = self.__rules.rule_syntagme(start, end, speaker1)
        if keep_me is False:
            # Rule 2: keep any repetition if N>2 AND strict echo
            keep_me = self.__rules.rule_strict(start, end, speaker1, speaker2)

        if keep_me is True:
            self.set_source(start, end)
            self.find_echos(start, end, speaker1, speaker2)
            return end + 1

        return start + 1

    # -----------------------------------------------------------------------
    # Search for echos (for a given source)
    # -----------------------------------------------------------------------

    def find_echos(self, start: int, end: int, speaker1: DataSpeaker, speaker2: DataSpeaker) -> None:
        """Find all echos of a source, and add them to this repetition.

        :param start: (int) start index of the entry of the source (speaker1)
        :param end: (int) end index of the entry of the source (speaker1)
        :param speaker1: (DataSpeaker) Entries of speaker 1
        :param speaker2: (DataSpeaker) Entries of speaker 2

        """
        # Find all repeated tokens of each token of the source
        self.__all_echos = list()

        ridx = 0
        i = start
        while i <= end:
            self.__all_echos.append(list())
            idx2 = speaker1.is_word_repeated(i, 0, speaker2)

            while idx2 != -1:
                self.__all_echos[ridx].append(idx2)
                idx2 = speaker1.is_word_repeated(i, idx2+1, speaker2)
            i += 1
            ridx += 1

        # Filter the repetitions (try to get the longest sequence)
        echos = list()
        if len(self.__all_echos) == 1:
            echos.append((self.__all_echos[0][0], self.__all_echos[0][0]))

        else:
            i = 0
            while i < len(self.__all_echos):
                repeated = self.__get_longest_repeated(i, speaker2)
                echos.append((repeated[0], repeated[-1]))
                i += len(repeated)

        self._add_echos(echos)

    # -----------------------------------------------------------------------

    def __get_longest_repeated(self, start: int, speaker2: DataSpeaker) -> list:
        """Select the longest echo from start position in repeats.

        The tokens of an echo are consecutive. Only an entry which is not a
        word, like a silence, can be skipped: never a word.

        :param start: (int) Index of a token of the source in repeats
        :param speaker2: (DataSpeaker) Entries of speaker 2
        :return: (list of int) Sorted indexes of the tokens of the echo

        """
        path_repeats = []
        for i in range(len(self.__all_echos[start])):
            path_repeats.append([])
            path_repeats[i].append(self.__all_echos[start][i])

            for j in range(start+1, len(self.__all_echos)):
                prec_value = path_repeats[-1][-1]
                v = 0
                if prec_value not in self.__all_echos[j]:
                    if (prec_value+1) not in self.__all_echos[j]:
                        if (prec_value+2) not in self.__all_echos[j] or speaker2.is_word(prec_value+1) is True:
                            if (prec_value-1) not in self.__all_echos[j]:
                                break
                            else:
                                v = self.__all_echos[j].index(prec_value-1)
                        else:
                            v = self.__all_echos[j].index(prec_value+2)
                    else:
                        v = self.__all_echos[j].index(prec_value+1)
                else:
                    v = self.__all_echos[j].index(prec_value)
                path_repeats[i].append(self.__all_echos[j][v])

        # return the (first of the) longest path:
        return sorted(max(path_repeats, key=lambda x: len(x)))
