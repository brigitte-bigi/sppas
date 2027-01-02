"""
:filename: sppas.src.annotations.SpkLexRep.sppaslexrep.py
:author:   Brigitte Bigi, Laurent Vouriot
:contact:  contact@sppas.org
:summary:  Speaker Lexical Reprise automatic annotation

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
import itertools
import logging

from sppas.core.config import symbols
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag
from sppas.src.anndata.anndataexc import TierAddError
from sppas.src.anndata.aio.aioutils import format_label
from sppas.src.anndata.aio.aioutils import serialize_labels

from ..SelfRepet.datastructs import DataSpeaker
from ..SelfRepet.sppasbaserepet import sppasBaseRepet
from ..annotationsexc import AnnotationOptionError
from ..annotationsexc import EmptyOutputError
from ..annotationsexc import NoTierInputError
from ..searchtier import sppasFindTier
from ..report import sppasAnnReport
from ..OtherRepet import OtherRules

# ---------------------------------------------------------------------------


class LexReprise(object):
    """Data structure to store a lexical reprise.

    A reprise is a sequence of tokens of a speaker which is repeated by the
    other one. It starts at the beginning of a window.

    """

    def __init__(self, win_idx: int, end_idx: int) -> None:
        """Create a new LexReprise instance, without content.

        :param win_idx: (int) Index of the window
        :param end_idx: (int) Index of the last repeated entry in the window

        """
        self.__win_idx = win_idx    # index of the window
        self.__end = end_idx        # index of the last repeated entry in the window
        self.__labels = list()

    def get_start(self) -> int:
        """Return the index of the window.

        :return: (int)

        """
        return self.__win_idx

    def get_end(self) -> int:
        """Return the index of the last repeated entry in the window.

        :return: (int)

        """
        return self.__end

    def set_content(self, dataspk: DataSpeaker) -> None:
        """Set the labels from the content.

        :param dataspk: (DataSpeaker) The data content of the window win_idx and end refer to

        """
        for i in range(self.__end + 1):
            tag = sppasTag(dataspk[i])
            self.__labels.append(sppasLabel(tag))

    def get_labels(self) -> list:
        """Return a copy of the labels of the content.

        :return: (list of sppasLabel)

        """
        return [label.copy() for label in self.__labels]

    def __eq__(self, other: object) -> bool:
        """Return True if other has the same window and the same end.

        :param other: (LexReprise|list|tuple) A reprise, or its window index and its end index
        :return: (bool)

        """
        if isinstance(other, (list, tuple)) and len(other) > 1:
            return self.__win_idx == other[0] and self.__end == other[1]

        if isinstance(other, LexReprise):
            return self.__win_idx == other.get_start() and self.__end == other.get_end()

        return False

    def __ne__(self, other: object) -> bool:
        """Return True if other has not the same window or the same end.

        :param other: (LexReprise|list|tuple) A reprise, or its window index and its end index
        :return: (bool)

        """
        return not self.__eq__(other)

    def __str__(self) -> str:
        """Return the indexes and the content."""
        labels = serialize_labels(self.__labels, separator=" ")
        return str(self.__win_idx)+" "+str(self.__end)+": "+labels

# ---------------------------------------------------------------------------


class sppasLexRep(sppasBaseRepet):
    """SPPAS integration of the speaker lexical variation annotation.

    Main differences compared to repetitions:
    The span option is used to fix the max number of continuous tokens to analyze.
    The span window has a duration limit.

    """
    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new sppasLexRep instance.

        Log is used for a better communication of the annotation process and its
        results. If None, logs are redirected to the default logging system.

        :param log: (sppasAnnReport) Human-readable logs.

        """
        super(sppasLexRep, self).__init__("lexrep.json", log)
        self.__rules = OtherRules(self._stop_words)

    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:
            key = opt.get_key()
            if "spandur" == key:
                self.set_span_duration(opt.get_value())

            elif "span" == key:
                self.set_span(opt.get_value())

            elif "stopwords" == key:
                self.set_stopwords(opt.get_value())

            elif "alpha" == key:
                self.set_alpha(opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------

    def set_span(self, value: int) -> None:
        """Set the max span, in number of words.

        :param value: (int) Max nb of tokens in a span window, in range [5..200]
        :raises: Exception: The value is not in the range

        """
        if value < 5 or value > 200:
            raise Exception("Invalid span value")
        self._options['span'] = int(value)

    # -----------------------------------------------------------------------

    def set_span_duration(self, value: float | int) -> None:
        """Set the spandur option.

        :param value: (float|int) Max duration of a span window, in seconds

        """
        self._options["spandur"] = value

    # -----------------------------------------------------------------------

    def set_stopwords(self, value: bool) -> None:
        """Set the stopwords option.

        :param value: (bool) True to create the tiers with the stop-words

        """
        self._options['stopwords'] = bool(value)

    # -----------------------------------------------------------------------

    def set_alpha(self, value: float) -> None:
        """Set the alpha option.

        :param value: (float) Coefficient to estimate the stop-words, in range [0.1..2.]
        :raises: Exception: The value is not in the range

        """
        if value < 0.1 or value > 2.:
            raise Exception("Invalid alpha value")
        self._options['alpha'] = float(value)
        super(sppasLexRep, self).set_alpha(self._options['alpha'])

    # -----------------------------------------------------------------------

    @staticmethod
    def tier_to_list(tier: sppasTier, loc: bool = False) -> tuple:
        """Create a list with the tokens contained in a tier.

        The symbols of an orthographic transcription and the empty tags are
        not tokens. A label with alternative tags is a single token, with the
        "{|}" system. Example: "{ses|ces}".

        :param tier: (sppasTier) Time-aligned tokens
        :param loc: (bool) True to get the locations, if not the second list is empty
        :return: (list, list) list of unicode content and list of sppasLocation

        """
        content = list()
        localiz = list()

        for ann in tier:
            for label in ann.get_labels():
                tokens = list()
                for tag, score in label:
                    token = tag.get_content()
                    if len(token) > 0 and token not in symbols.ortho:
                        tokens.append(token)

                if len(tokens) > 0:
                    if len(tokens) == 1:
                        content.append(tokens[0])
                    else:
                        content.append("{" + "|".join(tokens) + "}")
                    if loc is True:
                        localiz.append(ann.get_location())

        return content, localiz

    # -----------------------------------------------------------------------

    @staticmethod
    def get_longest(speaker1: DataSpeaker, speaker2: DataSpeaker) -> int:
        """Return the index of the last token of the longest repeated sequence.

        No matter if a non-speech event occurs in the middle of the repeated
        sequence and no matter if a non-speech event occurs in the middle of
        the source sequence.
        No matter if tokens are not repeated in the same order.

        :param speaker1: (DataSpeaker) Entries of speaker 1
        :param speaker2: (DataSpeaker) Entries of speaker 2
        :return: (int) Index or -1

        """
        last_token = -1
        # Get the longest repeated number of words
        for index1 in range(len(speaker1)):
            if speaker1.is_word(index1) is True:
                param2 = 0
                # search
                repet_idx = speaker1.is_word_repeated(index1, param2, speaker2)
                if repet_idx > -1:
                    last_token = index1
                else:
                    break

        return last_token

    # -----------------------------------------------------------------------

    def select(self, index1: int, speaker1: DataSpeaker, speaker2: DataSpeaker) -> bool:
        """Return True if the repetition has to be selected.

        :param index1: (int) end index of the entry of the source (speaker1)
        :param speaker1: (DataSpeaker) Entries of speaker 1
        :param speaker2: (DataSpeaker) Entries of speaker 2
        :return: (bool)

        """
        # Rule 1: keep any repetition containing at least 1 relevant token
        keep_me = self.__rules.rule_syntagme(0, index1, speaker1)
        if keep_me is False:
            # Rule 2: keep any repetition if N>2 AND strict echo
            keep_me = self.__rules.rule_strict(0, index1, speaker1, speaker2)
        return keep_me

    # -----------------------------------------------------------------------

    def _get_longest_selected(self, data_spk1: DataSpeaker, data_spk2: DataSpeaker) -> int:
        """Return the end-index of the longest selected sequence.

        :param data_spk1: (DataSpeaker) Entries of speaker 1
        :param data_spk2: (DataSpeaker) Entries of speaker 2
        :return: (int) Index or -1

        """
        # get the index of the longest repeated sequence of tokens
        spk2_echo_idx = sppasLexRep.get_longest(data_spk1, data_spk2)
        if spk2_echo_idx != -1:
            # apply the selection rules to verify that the repeated
            # sequence is validated.
            if self.select(spk2_echo_idx, data_spk1, data_spk2):
                return spk2_echo_idx
        return -1

    # -----------------------------------------------------------------------

    @staticmethod
    def _get_sequences(dataspk: DataSpeaker) -> list:
        """Return all the sequences of tokens of a window.

        There is one sequence for each combination of the alternative tokens.
        Example: "{ses|ces} chats" is either "ses chats" or "ces chats".

        :param dataspk: (DataSpeaker) Entries of a window
        :return: (list of DataSpeaker)

        """
        alternatives = list()
        for entry in dataspk:
            if entry.startswith("{") is True and entry.endswith("}") is True:
                alternatives.append([tag.get_content() for tag, score in format_label(entry)])
            else:
                alternatives.append([entry])

        return [DataSpeaker(tokens) for tokens in itertools.product(*alternatives)]

    # -----------------------------------------------------------------------

    @staticmethod
    def _add_source(sources: list, win_idx: int, end: int, dataspk: DataSpeaker) -> None:
        """Add the source in the list of sources, if it is not already in.

        :param sources: (list of LexReprise) The list to be modified
        :param win_idx: (int) Index of the window
        :param end: (int) Index of the last repeated entry in the window
        :param dataspk: (DataSpeaker) The repeated sequence

        """
        # store the repeated sequence in our list of sources
        if (win_idx, end) not in sources:
            # add it in the dict if we found it for the first time
            lex_reprise = LexReprise(win_idx, end)
            lex_reprise.set_content(dataspk)
            sources.append(lex_reprise)

    # -----------------------------------------------------------------------

    def _detect_all_sources(self, win_spk1: list, win_spk2: list) -> list:
        """Return all reprises of speaker1 in speaker2.

        All the sequences of tokens of a window are examined. The content of
        a source is the one of the sequence which is repeated.

        :param win_spk1: (list of DataSpeaker) Windows of speaker 1
        :param win_spk2: (list of DataSpeaker) Windows of speaker 2
        :return: (list of LexReprise)

        """
        sources = list()
        all_sequences2 = [sppasLexRep._get_sequences(data_spk2) for data_spk2 in win_spk2]

        # index of the end-token of the longest detected source in the previous window
        prev_max_index = -1
        # for each window on data of speaker 1, spk_widx1=index of the window1
        spk1_widx = 0
        while spk1_widx < len(win_spk1):
            sequences1 = sppasLexRep._get_sequences(win_spk1[spk1_widx])

            max_index = -1
            max_sequence = None
            # for each window on data of speaker 2
            spk2_widx = 0
            while spk2_widx < len(win_spk2):
                for data_spk1, data_spk2 in itertools.product(sequences1, all_sequences2[spk2_widx]):
                    # get the index of the longest selected sequence of tokens
                    spk2_echo_idx = self._get_longest_selected(data_spk1, data_spk2)
                    if spk2_echo_idx > -1 and (spk1_widx+spk2_echo_idx) > prev_max_index:
                        if spk2_echo_idx > max_index:
                            max_index = spk2_echo_idx
                            max_sequence = data_spk1
                if max_index == self._options["span"]:
                    break
                spk2_widx += 1

            if max_index > -1:
                sppasLexRep._add_source(sources,
                                        win_idx=spk1_widx,
                                        end=max_index,
                                        dataspk=max_sequence)
                prev_max_index = spk1_widx + max_index

            # Index of the next speaker1 window to analyze
            spk1_widx += 1

        return sources

    # -----------------------------------------------------------------------

    def _merge_sources(self, sources: list) -> list:
        """Return the given sources.

        :param sources: (list of LexReprise)
        :return: (list of LexReprise)

        """
        return sources

    # -----------------------------------------------------------------------

    @staticmethod
    def create_tier(sources: list, locations: list) -> sppasTier:
        """Create a tier from content and localization lists.

        :param sources: (list of LexReprise) The reprises of a speaker
        :param locations: (list of sppasLocation) Locations of the tokens of this speaker
        :return: (sppasTier)

        """
        tier_content = sppasTier("LexRepContent")
        for lexreprise in sources:
            start_idx = lexreprise.get_start()
            end_idx = start_idx + lexreprise.get_end()

            # Create the location of the source, from start to end
            loc_begin = locations[start_idx]
            loc_end = locations[end_idx]
            begin_point = loc_begin.get_lowest_localization()
            end_point = loc_end.get_highest_localization()
            location = sppasLocation(sppasInterval(begin_point, end_point))

            # Add the annotation into the source tier
            try:
                tier_content.create_annotation(location, lexreprise.get_labels())
            except TierAddError:
                # Several sources are in the same annotation if it has several labels
                for label in lexreprise.get_labels():
                    sppasBaseRepet._add_echo(tier_content, location, label)

        return tier_content

    # -----------------------------------------------------------------------

    def windowing(self, content: list, location: list | None = None) -> list:
        """Return the list of DataSpeaker matching the given content.

        There is one window for each entry, which is its first one. Without
        location, the duration of the windows is not limited.

        :param content: (list of str) List of entries
        :param location: (list|None) List of locations of the entries
        :return: (list of DataSpeaker)

        """
        span_tok = self._options["span"]
        span_dur = self._options["spandur"]
        windows = list()
        for i in range(len(content)):
            end_size = min(span_tok, len(content)-i)
            if location is not None and end_size > 1:
                win_loc = location[i:i+end_size]
                # Get the duration this window is covering
                start_point = win_loc[0].get_lowest_localization()
                end_point = win_loc[end_size-1].get_highest_localization()
                win_dur = end_point.get_midpoint() - start_point.get_midpoint()
                # Reduce the window duration to match the max duration
                while win_dur > span_dur and end_size > 0:
                    end_point = win_loc[end_size-1].get_highest_localization()
                    win_dur = end_point.get_midpoint() - start_point.get_midpoint()
                    if win_dur <= span_dur:
                        break
                    end_size -= 1

                if end_size < min(span_tok, len(content)-i):
                    logging.debug(" ... window was reduced to {} tokens."
                                  "".format(end_size+1))

            win_tok = content[i:i+end_size]
            windows.append(DataSpeaker(win_tok))

        return windows

    # -----------------------------------------------------------------------

    def lexical_variation_detect(self, tier1: sppasTier, tier2: sppasTier) -> tuple:
        """Detect the lexical variations between 2 tiers.

        The relevance of a token depends on the stop-words of the tier in
        which it is repeated.

        :param tier1: (sppasTier) Time-aligned tokens of speaker 1
        :param tier2: (sppasTier) Time-aligned tokens of speaker 2
        :raises: EmptyInputError: No token in a tier, if the option 'stopwords' is enabled
        :raises: TooSmallInputError: Not enough tokens in a tier to estimate the stop-words
        :return: (sppasTier, sppasTier) The reprises of each speaker

        """
        # getting all the unicode tokens from the first tier + the localization
        content_tier1, loc_tier1 = self.tier_to_list(tier1, True)
        content_tier2, loc_tier2 = self.tier_to_list(tier2, True)

        # windowing the unicode list for the speakers
        window_list1 = self.windowing(content_tier1, loc_tier1)
        window_list2 = self.windowing(content_tier2, loc_tier2)

        # detect all possible sources and store them in a dict with
        # key=(start, end) and value=occ.
        self.__rules = OtherRules(self._get_speaker_stop_words(tier2))
        sources1 = self._detect_all_sources(window_list1, window_list2)
        self.__rules = OtherRules(self._get_speaker_stop_words(tier1))
        sources2 = self._detect_all_sources(window_list2, window_list1)

        # create result tiers from the sources
        tier1 = self.create_tier(sources1, loc_tier1)
        tier2 = self.create_tier(sources2, loc_tier2)
        tier1.set_name(tier1.get_name() + "-1")
        tier2.set_name(tier2.get_name() + "-2")

        return tier1, tier2

    # -----------------------------------------------------------------------
    # Apply the annotation on one given file
    # -----------------------------------------------------------------------

    def get_inputs(self, input_files: list | tuple) -> tuple:
        """Return 2 tiers with aligned tokens.

        :param input_files: (list|tuple) Names of the files of each speaker
        :raises: Exception: Not exactly two lists of files
        :raises: NoTierInputError: No tier with time-aligned tokens for a speaker
        :return: (sppasTier, sppasTier) Speaker 1, speaker 2

        """
        if len(input_files) != 2:
            raise Exception("Invalid format of input files.")

        tier_src = None
        for filename in input_files[0]:
            parser = sppasTrsRW(filename)
            trs_input = parser.read()
            if tier_src is None:
                tier_src = sppasFindTier.aligned_tokens(trs_input)
        if tier_src is None:
            logging.error("A source tier with time-aligned tokens was expected but not found.")
            raise NoTierInputError

        tier_echo = None
        for filename in input_files[1]:
            parser = sppasTrsRW(filename)
            trs_input = parser.read()
            if tier_echo is None:
                tier_echo = sppasFindTier.aligned_tokens(trs_input)
        if tier_echo is None:
            logging.error("An echo tier with time-aligned tokens was expected but not found.")
            raise NoTierInputError

        return tier_src, tier_echo

    # -----------------------------------------------------------------------

    def run(self, input_files: list | tuple, output: str | None = None) -> sppasTranscription | list:
        """Run the automatic annotation process on an input.

        :param input_files: (list|tuple) time-aligned tokens of 2 files
        :param output: (str|None) The output file name
        :raises: NoTierInputError: No tier with time-aligned tokens
        :raises: EmptyInputError: No token in a tier, if the option 'stopwords' is enabled
        :raises: TooSmallInputError: Not enough tokens in a tier to estimate the stop-words
        :raises: EmptyOutputError: No lexical reprise to save in the output file
        :return: (sppasTranscription or list of str) The result, or the name of the created file

        """
        # Get the tier to be used
        tier_tokens_src, tier_tokens_echo = self.get_inputs(input_files)

        # Replace the tokens, if a replacement list is loaded
        tier_tokens_src = self.make_word_strain(tier_tokens_src)
        tier_tokens_echo = self.make_word_strain(tier_tokens_echo)

        # Reprise Automatic Detection - i.e. a repeated passage of lexical entries
        tier1, tier2 = self.lexical_variation_detect(tier_tokens_src, tier_tokens_echo)

        # Create the transcription result
        trs_output = sppasTranscription(self.name)
        trs_output.set_meta('annotation_result_of', input_files[0][0])
        trs_output.add_language_metadata(self._lang)

        if len(self._word_strain) > 0:
            tier_tokens_src.set_name(tier_tokens_src.get_name() + "-1")
            trs_output.append(tier_tokens_src)
        if self._options['stopwords'] is True:
            stopwords1 = self.make_stop_words(tier_tokens_src, self._get_speaker_stop_words(tier_tokens_echo))
            stopwords1.set_name(stopwords1.get_name() + "-1")
            trs_output.append(stopwords1)
        trs_output.append(tier1)

        if len(self._word_strain) > 0:
            tier_tokens_echo.set_name(tier_tokens_echo.get_name() + "-2")
            trs_output.append(tier_tokens_echo)
        if self._options['stopwords'] is True:
            stopwords2 = self.make_stop_words(tier_tokens_echo, self._get_speaker_stop_words(tier_tokens_src))
            stopwords2.set_name(stopwords2.get_name() + "-2")
            trs_output.append(stopwords2)
        trs_output.append(tier2)

        # Save in a file
        if output is not None:
            if len(tier1) + len(tier2) > 0:
                output_file = self.fix_out_file_ext(output)
                parser = sppasTrsRW(output_file)
                parser.write(trs_output)
                return [output_file]
            else:
                raise EmptyOutputError

        return trs_output

    # -----------------------------------------------------------------------
    # Patterns
    # -----------------------------------------------------------------------

    def get_output_pattern(self) -> str:
        """Return the pattern this annotation uses in an output filename.

        :return: (str)

        """
        return self._options.get("outputpattern", "-rms")
