"""
:filename: sppas.src.annotations.SelfRepet.sppasbaserepet.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Base class for SPPAS integration of repetitions detection.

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
import os

from sppas.core.config import symbols
from sppas.core.coreutils import IndexRangeException
from sppas.src.resources import sppasWordStrain
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag
from sppas.src.anndata.anndataexc import TierAddError
from sppas.src.anndata.aio.aioutils import serialize_labels

from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport
from ..annotationsexc import AnnotationOptionError
from ..StopWords.stpwds import StopWords

# ---------------------------------------------------------------------------

SIL_ORTHO = list(symbols.ortho.keys())[list(symbols.ortho.values()).index("silence")]

# ---------------------------------------------------------------------------


class sppasBaseRepet(sppasBaseAnnotation):
    """Base class of the automatic detections of repetitions.

    It has the options, the stop-words and the replacement list which are
    shared by the annotations of the repetitions.

    """

    def __init__(self, config: str, log: sppasAnnReport | None = None) -> None:
        """Create a new sppasBaseRepet instance.

        Log is used for a better communication of the annotation process and its
        results. If None, logs are redirected to the default logging system.

        :param config: (str) Name of the JSON configuration file, without path.
        :param log: (sppasAnnReport) Human-readable logs.

        """
        # List of options to configure this automatic annotation
        self._options = dict()
        self._options['span'] = 3
        self._options['stopwords'] = True

        # Option values can be overridden by those defined in the config file
        super(sppasBaseRepet, self).__init__(config, log)

        # Members
        self.max_span = 8
        self._word_strain = sppasWordStrain()
        self._stop_words = StopWords()
        self._lang = "und"

    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            key = opt.get_key()

            if "stopwords" == key:
                self.set_use_stopwords(opt.get_value())

            elif "span" == key:
                self.set_span(opt.get_value())

            elif "alpha" == key:
                self.set_alpha(opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------

    def load_resources(self, lang_resources: str, lang: str | None = None) -> None:
        """Load a list of stop-words and replacements.

        The existing lists are replaced. They are empty if the files can't be loaded.

        :param lang_resources: (str) Name of a file: its extension is replaced by '.stp' and '.lem'
        :param lang: (str|None) Iso639-3 of the language or None if unknown.

        """
        self._lang = lang
        self._word_strain = sppasWordStrain()
        fn, fe = os.path.splitext(lang_resources)

        try:
            stp = fn + '.stp'
            self._stop_words.load(stp, merge=False)
            self.logfile.print_message(
                "The initial list contains {:d} stop-words"
                "".format(len(self._stop_words)), indent=0)

        except Exception as e:
            self._stop_words.clear()
            self.logfile.print_message(
                "No stop-words loaded: {:s}".format(str(e)), indent=1)

        try:
            repl = fn + ".lem"
            if os.path.exists(repl):
                self._word_strain.load(repl)
            self.logfile.print_message(
                "The replacement list contains {:d} tokens"
                "".format(len(self._word_strain)), indent=0)

        except Exception as e:
            self._word_strain = sppasWordStrain()
            self.logfile.print_message(
                "No replacement list loaded: {:s}"
                "".format(str(e)), indent=1)

    # -----------------------------------------------------------------------
    # Getters and Setters
    # -----------------------------------------------------------------------

    def set_use_stopwords(self, use_stopwords: bool) -> None:
        """Fix the use_stopwords option.

        If use_stopwords is set to True, the specific stop-words of the speaker
        are added to the ones of the language. They are estimated from the input.

        :param use_stopwords: (bool)

        """
        self._options['stopwords'] = bool(use_stopwords)

    # -----------------------------------------------------------------------

    def set_span(self, span: int) -> None:
        """Fix the span option.

        Span is the maximum number of IPUs to search for repetitions.
        A value of 1 means to search only in the current IPU.

        :param span: (int) Value between 1 and max_span
        :raises: IndexRangeException: Invalid span value

        """
        span = int(span)
        if 0 < span <= self.max_span:
            self._options['span'] = span
        else:
            raise IndexRangeException(span, 1, self.max_span)

    # -----------------------------------------------------------------------

    def set_alpha(self, alpha: float) -> None:
        """Fix the alpha option.

        Alpha is a coefficient to add specific stop-words in the list.

        :param alpha: (float) Value in range [0..4]
        :raises: IndexRangeException: The value is not in the range

        """
        self._stop_words.set_alpha(alpha)

    # -----------------------------------------------------------------------
    # Stop-words of a speaker
    # -----------------------------------------------------------------------

    def _get_speaker_stop_words(self, tier: sppasTier) -> StopWords:
        """Return the stop-words of the language and the ones of the speaker.

        The stop-words of the speaker are estimated from the given tokens, only
        if the option 'stopwords' is enabled.

        :param tier: (sppasTier) Time-aligned tokens of the speaker.
        :raises: EmptyInputError: No token in the tier
        :raises: TooSmallInputError: Not enough tokens to estimate the stop-words
        :return: (StopWords)

        """
        stop_words = self._stop_words.copy()
        if self._options['stopwords'] is True:
            stop_words.evaluate(tier, merge=True)

        return stop_words

    # -----------------------------------------------------------------------
    # Make tiers for the result
    # -----------------------------------------------------------------------

    def make_word_strain(self, tier: sppasTier) -> sppasTier:
        """Return a tier with modified tokens.

        :param tier: (sppasTier) Time-aligned tokens.
        :return: (sppasTier) The given tier if there is no replacement list

        """
        if len(self._word_strain) == 0:
            return tier

        self.logfile.print_message("Words strain enabled.", indent=1, status=2)
        lems_tier = sppasTier('TokenStrain')
        for ann in tier:
            token = serialize_labels(ann.get_labels())
            lem = self._word_strain.get(token, token)
            lems_tier.create_annotation(
                ann.get_location().copy(),
                sppasLabel(sppasTag(lem))
            )
        return lems_tier

    # -----------------------------------------------------------------------

    @staticmethod
    def _add_echo(echo_tier: sppasTier, location: sppasLocation, label: sppasLabel) -> None:
        """Add an echo in the tier, or only its label if the echo already exists.

        The same tokens can be the echo of several sources: the annotation has
        then a label for each source.

        :param echo_tier: (sppasTier) Tier of the echos
        :param location: (sppasLocation) Location of the echo
        :param label: (sppasLabel) Name of the echo; its key is the identifier of the source

        """
        try:
            echo_tier.create_annotation(location, label)
        except TierAddError:
            # Some other echos can overlap this one: the location has to be the same.
            interval = location.get_best()
            for ann in echo_tier.find(interval.get_begin(), interval.get_end()):
                if ann.get_location() == location:
                    ann.append_label(label)
                    break

    # -----------------------------------------------------------------------

    def make_stop_words(self, tier: sppasTier, stop_words: StopWords | None = None) -> sppasTier:
        """Return a tier indicating if entries are stop-words.

        :param tier: (sppasTier) Time-aligned tokens.
        :param stop_words: (StopWords|None) Stop-words to search for. None to use the ones of the language.
        :return: (sppasTier) The symbols of an orthographic transcription are not in this tier

        """
        if stop_words is None:
            stop_words = self._stop_words

        stp_tier = sppasTier('StopWord')
        for ann in tier:
            token = serialize_labels(ann.get_labels())
            if token not in symbols.ortho:
                stp = stop_words.is_in(token)
                stp_tier.create_annotation(
                    ann.get_location().copy(),
                    sppasLabel(sppasTag(stp, tag_type="bool"))
                )
        return stp_tier
