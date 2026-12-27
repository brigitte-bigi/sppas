# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.anndata.aio.htk.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Input/Output of HTK native file formats.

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

The Hidden Markov Model Toolkit (HTK) is a portable toolkit for building
and manipulating hidden Markov models.

The first version of the HTK Hidden Markov Model Toolkit was developed at
the Speech Vision and Robotics Group of the Cambridge University Engineering
Department (CUED) in 1989 by Steve Young.

"""

from sppas.core.config import sg

from ..anndataexc import AioMultiTiersError
from ..anndataexc import AioLocationTypeError
from ..ann.annlocation import sppasLocation
from ..ann.annlocation import sppasPoint
from ..ann.annlocation import sppasInterval

from .basetrsio import sppasBaseIO
from .aioutils import load
from .aioutils import serialize_labels
from .aioutils import format_label

# ---------------------------------------------------------------------------

# time values are in multiples of 100ns
TIME_UNIT = pow(10, -7)

# ---------------------------------------------------------------------------


class sppasBaseHTK(sppasBaseIO):
    """SPPAS HTK files reader and writer.

    """

    def __init__(self, name=None):
        """Initialize a new sppasMLF instance.

        :param name: (str) This transcription name.

        """
        if name is None:
            name = self.__class__.__name__
        super(sppasBaseHTK, self).__init__(name)
        
        self.software = "HTK"

        self._accept_multi_tiers = False
        self._accept_no_tiers = True
        self._accept_empty_tier = False
        self._accept_metadata = False
        self._accept_comments = False
        self._accept_ctrl_vocab = False
        self._accept_media = False
        self._accept_hierarchy = False
        self._accept_point = False
        self._accept_interval = True
        self._accept_disjoint = False
        self._accept_alt_localization = False
        self._accept_alt_tag = False
        self._accept_radius = False
        self._accept_gaps = True
        self._accept_overlaps = False  # to be verified

    # -----------------------------------------------------------------------

    @staticmethod
    def make_point(time_string):
        """Convert data into the appropriate sppasPoint().

        No radius if data is an integer. A default radius of 0.001 if data is a
        float.

        :param time_string: (str) a time in HTK format
        :returns: sppasPoint() representing time in seconds.

        """
        v = float(TIME_UNIT) * float(time_string)
        return sppasPoint(v, radius=0.005)

    # -----------------------------------------------------------------------

    @staticmethod
    def _format_time(second_count):
        """Convert a time in seconds into HTK format."""
        return int(1. / TIME_UNIT * float(second_count))

    # -----------------------------------------------------------------------

    @staticmethod
    def _serialize_annotation(ann):
        """Convert an annotation into a line for HTK lab of mlf files.

        :param ann: (sppasAnnotation)
        :returns: (str)

        """
        text = serialize_labels(ann.get_labels(), separator=" ", empty="", alt=False)

        # no label defined, or empty label
        if len(text) == 0:
            return ""
        if ann.get_location().is_point():
            raise AioLocationTypeError('HTK Label', 'points')

        begin = sppasBaseHTK._format_time(ann.get_lowest_localization().get_midpoint())
        end = sppasBaseHTK._format_time(ann.get_highest_localization().get_midpoint())

        if ' ' not in text:
            location = "{:d} {:d}".format(begin, end)
        else:
            # one "token" at a line, and only begin at first
            location = "{:d}".format(begin)
            text = text.replace(' ', '\n')

        return "{:s} {:s}\n".format(location, text)

# ---------------------------------------------------------------------------


class sppasLab(sppasBaseHTK):
    """SPPAS LAB reader and writer.

    Each line of a HTK label file contains the actual label optionally
    preceded by start and end times, and optionally followed by a match score.

    [<start> <end>] <<name> [<score>]> [";" <comment>]

    Multiple alternatives are written as a sequence of separate label
    lists separated by three slashes (///).

    Examples:
        - simple transcription:

            0000000 3600000 ice
            3600000 8200000 cream

        - alternative labels:

            0000000 2200000 I
            2200000 8200000 scream
            ///
            0000000 3600000 ice
            3600000 8200000 cream
            ///
            0000000 3600000 eyes
            3600000 8200000 cream

    *************  Only simple transcription is implemented yet.  ***********

    The end time can be missing: it is then the start time of the next label.
    If both times are missing, the labels are grouped into an annotation,
    until the next start time. At the end of the file, the duration of such
    an annotation is 1 second.

    """

    # in seconds
    _LAST_DURATION = 1.

    @staticmethod
    def detect(filename):
        """Check whether a file is of HTK-Lab format or not.

        :param filename: (str) Name of the file to check.
        :returns: (bool)

        """
        try:
            with open(filename, 'r', encoding=sg.__encoding__, newline="") as fp:
                line = fp.readline()
                fp.close()
        except IOError:
            return False
        except UnicodeDecodeError:
            return False

        # the first line contains at least 2 columns
        tab = line.split()
        if len(tab) < 2:
            return False
        # First column is the start time: an integer
        if tab[0].isdigit() is False:
            return False
        # The end time is optional, then the score and the comment are too
        if len(tab) > 2 and tab[1].isdigit() is False:
            return sppasBaseIO.is_number(tab[2]) or tab[2].startswith(";")

        return True

    # -----------------------------------------------------------------------

    def __init__(self, name=None):
        """Initialize a new sppasLab instance.

        :param name: (str) This transcription name.

        """
        if name is None:
            name = self.__class__.__name__
        super(sppasLab, self).__init__(name)

        self.default_extension = "lab"

    # -----------------------------------------------------------------------

    def read(self, filename):
        """Read a transcription from a file.

        :param filename:

        """
        lines = load(filename)
        tier = self.create_tier('Trans-MLF')
        # the labels without end time, and the begin of their annotation
        text = ""
        text_begin = sppasBaseHTK.make_point(0)

        for line in lines:
            line = line.strip().split()

            has_begin = len(line) > 1 and sppasBaseIO.is_number(line[0])
            has_end = len(line) > 1 and sppasBaseIO.is_number(line[1])

            if has_begin and has_end:
                if len(text) > 0:
                    time_interval = sppasInterval(text_begin, sppasBaseHTK.make_point(line[0]))
                    tier.create_annotation(sppasLocation(time_interval), format_label(text))

                time_interval = sppasInterval(sppasBaseHTK.make_point(line[0]), sppasBaseHTK.make_point(line[1]))
                text_label = format_label(line[2])
                if len(line) > 3:
                    try:
                        score = float(line[3])
                        text_label.set_score(text_label.get_best(), score)
                    except ValueError:
                        # todo: auxiliary labels or comment
                        pass

                tier.create_annotation(sppasLocation(time_interval), text_label)
                text = ""
                text_begin = sppasBaseHTK.make_point(line[1])

            elif has_begin:
                begin = sppasBaseHTK.make_point(line[0])
                if begin > text_begin:
                    if len(text) > 0:
                        time_interval = sppasInterval(text_begin, begin)
                        tier.create_annotation(sppasLocation(time_interval), format_label(text))
                        text = ""
                    text_begin = begin
                text = text + "\n" + line[1]
                # todo: auxiliary labels or comment

            elif len(line) > 0:
                text = text + "\n" + " ".join(line)

        if len(text) > 0:
            time_interval = sppasInterval(
                text_begin,
                sppasPoint(text_begin.get_midpoint() + sppasLab._LAST_DURATION, text_begin.get_radius()))
            tier.create_annotation(sppasLocation(time_interval), format_label(text))

    # -----------------------------------------------------------------------

    def write(self, filename):
        """Write a transcription into a file.

        :param filename: (str)

        """
        if len(self) != 1:
            raise AioMultiTiersError("HTK Label")

        with open(filename, 'w', encoding=sg.__encoding__, newline="") as fp:

            if self.is_empty() is False:
                for ann in self[0]:
                    content = sppasBaseHTK._serialize_annotation(ann)
                    if len(content) > 0:
                        fp.write(content)

            fp.close()
