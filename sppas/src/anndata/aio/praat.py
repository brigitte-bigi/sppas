# -*- coding : UTF-8 -*-
"""
:filename: sppas.anndata.aio.praat.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  The Praat files reader/writer.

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

import re
import logging

from sppas.core.config import sg
from sppas.core.coreutils import u
from sppas.src.calculus import linear_fct
from sppas.src.calculus import slope_intercept

from ..anndataexc import AioEncodingError
from ..anndataexc import AioEmptyTierError
from ..anndataexc import AioMultiTiersError
from ..anndataexc import AioLocationTypeError
from ..anndataexc import AnnDataTypeError
from ..anndataexc import AioLineFormatError
from ..anndataexc import AioNoTiersError
from ..anndataexc import AioFormatError
from ..anndataexc import TagValueError
from ..tier import sppasTier
from ..ann.annlocation import sppasLocation
from ..ann.annlocation import sppasPoint
from ..ann.annlocation import sppasInterval
from ..ann.annlabel import sppasLabel
from ..ann.annlabel import sppasTag
from ..ann.annotation import sppasAnnotation

from .aioutils import fill_gaps
from .aioutils import merge_overlapping_annotations
from .aioutils import load
from .aioutils import format_labels
from .aioutils import serialize_labels
from .basetrsio import sppasBaseIO

# ---------------------------------------------------------------------------


class sppasBasePraat(sppasBaseIO):
    """Base class for readers and writers of Praat files.

    Praat - Doing phonetic with computers, is a GPL tool developed by:

        Paul Boersma and David Weenink
        Phonetic Sciences, University of Amsterdam, The Netherlands

    See: http://www.fon.hum.uva.nl/praat/

    """

    @staticmethod
    def make_point(midpoint, radius=0.0005):
        """The localization is a time value, so a float.

        :param midpoint: (float, str, int) a time value (in seconds).
        :param radius: (float): vagueness (in seconds)
        :returns: (sppasPoint)

        """
        try:
            midpoint = float(midpoint)
            radius = float(radius)
        except ValueError:
            raise AnnDataTypeError(midpoint, "float")

        return sppasPoint(midpoint, radius)

    # -----------------------------------------------------------------------

    def __init__(self, name=None):
        """Initialize a new Praat instance.

        :param name: (str) This transcription name.

        """
        if name is None:
            name = self.__class__.__name__
        super(sppasBasePraat, self).__init__(name)

        self.software = "Praat"
        self.trs_type = "ANNOT"

        self._accept_multi_tiers = True
        self._accept_no_tiers = False
        self._accept_empty_tier = False
        self._accept_metadata = False
        self._accept_comments = False
        self._accept_ctrl_vocab = False
        self._accept_media = False
        self._accept_hierarchy = False
        self._accept_point = True
        self._accept_interval = True
        self._accept_disjoint = False
        self._accept_alt_localization = False
        self._accept_alt_tag = False
        self._accept_radius = False
        self._accept_gaps = False
        self._accept_overlaps = False

    # -----------------------------------------------------------------------

    @staticmethod
    def _parse_int(line, line_number=0):
        """Parse an integer value from a line of a Praat formatted file.

        >>> sppasBasePraat._parse_int("intervals: size = 23")
        >>> 23

        :param line: (str) The line to parse and get value
        :param line_number: (int) Number of the given line
        :returns: (int)

        """
        try:
            line = line.strip()
            if line.endswith(":") is True:
                line = line[:-1]
            val = line[line.rfind(' ') + 1:]
            return int(val)
        except:
            raise AioLineFormatError(line_number, line)

    # -----------------------------------------------------------------------

    @staticmethod
    def _parse_float(line, line_number=0):
        """Parse a floating point value from a line of a Praat formatted file.

        >>> sppasBasePraat._parse_float("xmin = 11.9485310906")
        >>> 11.9485310906

        :param line: (str) The line to parse and get value
        :param line_number: (int) Number of the given line
        :returns: (float)

        """
        try:
            line = line.strip()
            val = line[line.rfind(' ') + 1:]
            return float(val)
        except:
            raise AioLineFormatError(line_number, line)

    # -----------------------------------------------------------------------

    @staticmethod
    def _parse_string(text):
        """Parse a text from one or more lines of a Praat formatted file.

        :param text: (str or list of str)
        :returns: (str)

        """
        text = text.strip()

        if text.endswith('"'):
            text = text[:-1]

        keywords = ["file type", "class", "text", "name", "xmin", "xmax", "size",
                    "number", "mark", "value", "point"]
        for k in keywords:
            if k in text.lower() and re.match('^[A-Za-z ]+=[ ]?', text):
                text = text[text.find('=') + 1:]

        text = text.strip()
        if text.startswith('"'):
            text = text[1:]

        # praat double quotes.
        return text.replace('""', '"')

    # -----------------------------------------------------------------------

    @staticmethod
    def _last_line_index(lines):
        """Return the index of the last line which is not blank.

        :param lines: (list of str) The content of a file
        :return: (int) -1 if all the lines are blank

        """
        index = len(lines) - 1
        while index >= 0 and len(lines[index].strip()) == 0:
            index -= 1
        return index

    # -----------------------------------------------------------------------

    @staticmethod
    def _serialize_header(file_class, xmin, xmax):
        """Serialize the header of a Praat file.

        :param file_class: (str) Objects class in this file
        :param xmin: (float) Start time
        :param xmax: (float) End time
        :returns: (str)

        """
        header = 'File type = "ooTextFile"\n'
        header += 'Object class = "{:s}"\n'.format(file_class)
        header += '\n'
        header += 'xmin = {}\n'.format(xmin)
        header += 'xmax = {}\n'.format(xmax)
        return header

    # -----------------------------------------------------------------------

    @staticmethod
    def _serialize_labels_text(annotation):
        """Convert the annotation labels into a string."""
        text = serialize_labels(annotation.get_labels(),
                                separator="\n", empty="", alt=True)

        # Praat doubles all the double quotes of a text
        text = text.replace('"', '""')

        return '\t\t\ttext = "{:s}"\n'.format(text)

    # -----------------------------------------------------------------------

    @staticmethod
    def _serialize_labels_value(labels):
        """Convert a label with a numerical value into a string.

        :param labels: (list) The labels of an annotation
        :raises: TagValueError: There are several labels, or no tag
        :raises: AioFormatError: The tag is not a numerical value
        :return: (str)

        """
        if len(labels) == 0:
            TagValueError('empty label')
        if len(labels) > 1:
            raise TagValueError('multiple labels')

        label = labels[0]
        if label is None:
            raise TagValueError('None')
        if label.get_best() is None:
            raise TagValueError('None')
        if label.get_best().is_empty():
            TagValueError('empty label')

        tag = label.get_best()
        if tag.get_type() in ['int', 'float']:
            return "\tvalue = {}\n".format(tag.get_typed_content())

        logging.error("The annotation label is of type {:s}. "
                      "It can't be saved into the expected file format."
                      "".format(tag.get_type()))
        raise AioFormatError(label.get_type())

# ---------------------------------------------------------------------------


class sppasTextGrid(sppasBasePraat):
    """SPPAS TextGrid reader and writer.

    TextGrid supports multiple tiers in a file.
    TextGrid does not support empty files (file with no tiers).
    TextGrid supports empty tiers: such a tier is written as one interval
    with no text -- nothing is removed, an empty annotation is added.
    TextGrid does not support alternative locations: an interval is written
    from the lowest bound to the highest one, and a point is the lowest one.
    TextGrid does not support controlled vocabularies.
    TextGrid does not support hierarchy.
    TextGrid does not support metadata.
    TextGrid does not support media assignment.
    TextGrid does not support comments. The metadata, the controlled
    vocabularies and the media the file can't hold are written into a tier
    named "DoNotEdit", and the reader is assigning them back to their object.
    TextGrid supports points and intervals.
    TextGrid does not support disjoint intervals.
    TextGrid does not support alternative tags (here called "text"): all of
    them are written in the text, like "{le|les}".
    TextGrid does not support radius.

    Both "short TextGrid" and "long TextGrid" file formats are supported.
    The recent "Praat chronological TextGrid" are not supported and will
    raise an exception.

    """

    # First line, if it contains the name of the format: only one quoted text
    _FILE_TYPE = re.compile(r'^\ufeff?\s*([A-Za-z ]+=)?\s*"[^"]*TextGrid[^"]*"\s*$')

    # First line of an annotation or of a tier, in a long TextGrid
    _ITEM = re.compile(r'^(item|intervals|points)\s*\[\d*\]\s*:?$')

    # A time value, alone in a line of a short TextGrid
    _NUMBER = re.compile(r'^[-+]?\d+(\.\d*)?([eE][-+]?\d+)?$')

    @staticmethod
    def _detect(fp):
        line = fp.readline()
        file_type = sppasBasePraat._parse_string(line)
        if sppasTextGrid._FILE_TYPE.match(line) is not None:
            return True
        line = fp.readline()
        object_class = sppasBasePraat._parse_string(line)
        return file_type.startswith("ooTextFile") and object_class == "TextGrid"

    @staticmethod
    def detect(filename):
        """Check whether a file is of TextGrid format or not.

        Try first to open the file with the default sppas encoding,
        then UTF-16.

        :param filename: (str) Name of the file to check.
        :returns: (bool)

        """
        detected = False
        try:
            with open(filename, 'r', encoding=sg.__encoding__, newline="") as fp:
                detected = sppasTextGrid._detect(fp)
                fp.close()
        except UnicodeError:
            try:
                with open(filename, 'r', encoding='UTF-16', newline="") as fp:
                    detected = sppasTextGrid._detect(fp)
                    fp.close()
            except UnicodeError:
                return False
        except IOError:
            pass

        return detected

    # -----------------------------------------------------------------------

    def __init__(self, name=None):
        """Initialize a new sppasTextGrid instance.

        :param name: (str) This transcription name.

        """
        if name is None:
            name = self.__class__.__name__
        super(sppasTextGrid, self).__init__(name)

        self.default_extension = "TextGrid"

        self._accept_empty_tier = True
        self._accept_point = True
        self._accept_interval = True

    # -----------------------------------------------------------------------

    def read(self, filename):
        """Read a TextGrid file.

        :param filename: is the input file name, ending by ".TextGrid"

        """
        if not self.detect(filename):
            raise IOError('{:s} is not of the expected {:s} format.'
                          ''.format(filename, self.default_extension))

        # Get the content of the file
        try:
            lines = load(filename, sg.__encoding__)
        except AioEncodingError:
            try:
                lines = load(filename, "UTF-16")
                logging.warning("The file {:s} is UTF-16 encoding but UTF-8 was expected."
                                "".format(filename))
                logging.warning("You should consider 1/ to convert it and "
                                "2/ to fix Praat preferences to the appropriate write setting.")
            except AioEncodingError:
                raise AioEncodingError(filename, "", sg.__encoding__)

        # Check if supported TextGrid format
        if "chronological" in lines[0].lower():
            raise NotImplementedError("The chronological TextGrid files are not supported by SPPAS "
                                      "and they probably never won't. You have to convert the file "
                                      "{:s} into a normal TextGrid file.".format(filename))

        # Parse the header of the file
        if len(lines[2].strip()) == 0:
            has_blank = 1
        else:
            has_blank = 0

        # If the size isn't named, it is a short TextGrid file
        is_long = not lines[5+has_blank].strip().isdigit()

        last_line = sppasBasePraat._last_line_index(lines)
        cur_line = 6 + has_blank
        if is_long is True:
            # Ignore the line 'item []:'
            cur_line += 1

        # Parse all lines of the file
        while cur_line < last_line:
            # Ignore the line: 'item [1]:'
            # with the tier number between the brackets
            if is_long is True:
                cur_line += 1
            cur_line = self._parse_tier(lines, cur_line, is_long)

        # the file can hold a tier with what a TextGrid can't hold otherwise
        self.parse_unsupported_tier()

    # -----------------------------------------------------------------------

    def _parse_tier(self, lines, start_line, is_long):
        """Parse a tier from the content of a TextGrid file.

        :param lines: the contents of the file.
        :param start_line: index in lines when the tier content starts.
        :param is_long: (bool) False if the TextGrid is in short form.
        :returns: (int) Number of lines of this tier

        """
        # Parse the header of the tier
        tier_type = sppasBasePraat._parse_string(lines[start_line])
        tier_name = sppasBasePraat._parse_string(lines[start_line+1])
        tier_size = sppasBasePraat._parse_int(lines[start_line+4])
        tier = self.create_tier(tier_name)

        if tier_type == "IntervalTier":
            is_interval = True
        elif tier_type == "TextTier":
            is_interval = False
        else:
            raise AioLineFormatError(start_line+1, lines[start_line])

        # Parse the content of the tier
        start_line += 5
        end = len(lines) - 1

        while start_line < end and len(tier) < tier_size:
            # Ignore the line: 'intervals [1]:'
            # with the interval number between the brackets
            if is_long is True:
                start_line += 1
            ann, start_line = self._parse_annotation(lines, start_line, is_interval)
            tier.add(ann)

        return start_line

    # -----------------------------------------------------------------------

    @staticmethod
    def _parse_annotation(lines, start_line, is_interval):
        """Read an annotation from an IntervalTier in the content of lines.

        :param lines: (list) the contents of the file.
        :param start_line: (int) index in lines when the tier content starts.
        :param is_interval: (bool)
        :returns: number of lines for this annotation in the file

        """
        # Parse the localization
        localization, start_line = \
            sppasTextGrid._parse_localization(lines, start_line, is_interval)
        if start_line >= len(lines):
            raise AioLineFormatError(start_line - 1, lines[-1])

        # Parse the tag
        labels, start_line = \
            sppasTextGrid._parse_text(lines, start_line)

        ann = sppasAnnotation(sppasLocation(localization),
                              labels)

        return ann, start_line

    # -----------------------------------------------------------------------

    @staticmethod
    def _parse_localization(lines, start_line, is_interval):
        """Parse the localization (point or interval)."""
        midpoint = sppasBasePraat._parse_float(lines[start_line], start_line+1)
        start_line += 1
        if is_interval is True:
            if start_line >= len(lines):
                raise AioLineFormatError(start_line-1, lines[-1])
            end = sppasBasePraat._parse_float(lines[start_line], start_line+1)
            start_line += 1
            localization = sppasInterval(sppasBasePraat.make_point(midpoint),
                                         sppasBasePraat.make_point(end))
        else:
            localization = sppasBasePraat.make_point(midpoint)

        return localization, start_line

    # -----------------------------------------------------------------------

    @staticmethod
    def _parse_text(lines, start_line):
        """Parse the text entry. Returns a list of sppasLabel().

        text can be on several lines.
        we save each line in an individual label.

        """
        # read one line
        line = lines[start_line].strip()

        # The text can starts with a carriage return... so line is:
        # text = "
        is_long = not line.startswith('"')
        start_line += 1
        is_closed = sppasTextGrid._is_closing(
            line[line.find('"')+1:], lines, start_line, is_long)

        # parse this line
        text = sppasBasePraat._parse_string(line)

        # if the text continue on the following lines
        while is_closed is False:
            line = lines[start_line].strip()
            start_line += 1
            is_closed = sppasTextGrid._is_closing(line, lines, start_line, is_long)
            if is_closed is True and line.endswith('"'):
                line = line[:-1].strip()

            text += "\n" + line.replace('""', '"')
            if is_closed is False and start_line >= len(lines):
                raise AioLineFormatError(start_line-1, lines[-1])

        return format_labels(text, separator="\n"), start_line

    # -----------------------------------------------------------------------

    @staticmethod
    def _is_closing(line, lines, next_line, is_long):
        """Return True if the end of the text is in the line.

        The end of a text is a double quote which is not doubled. But some
        files do not double the ones of the text: it is also the end if the
        line ends with a double quote and if the text can't continue.

        :param line: (str) A line of a text, without the opening double quote
        :param lines: (list) the contents of the file.
        :param next_line: (int) index in lines of the line after this one
        :param is_long: (bool) False if the TextGrid is in short form.
        :return: (bool)

        """
        if '"' in line.replace('""', ''):
            return True

        return line.endswith('"') and sppasTextGrid._is_new_item(lines, next_line, is_long)

    # -----------------------------------------------------------------------

    @staticmethod
    def _is_new_item(lines, index, is_long):
        """Return True if an annotation or a tier starts at the given line.

        :param lines: (list) the contents of the file.
        :param index: (int) index in lines of the line to check
        :param is_long: (bool) False if the TextGrid is in short form.
        :return: (bool) True at the end of the file too

        """
        if index > sppasBasePraat._last_line_index(lines):
            return True

        line = lines[index].strip()
        if is_long is True:
            return sppasTextGrid._ITEM.match(line) is not None

        if line in ('"IntervalTier"', '"TextTier"'):
            return True

        # the time value(s) of an annotation are followed by its text
        nb_values = 0
        while nb_values < 2 and index < len(lines) and \
                sppasTextGrid._NUMBER.match(lines[index].strip()) is not None:
            nb_values += 1
            index += 1
        return nb_values > 0 and index < len(lines) and lines[index].strip().startswith('"')

    # -----------------------------------------------------------------------
    # Writer
    # -----------------------------------------------------------------------

    def write(self, filename):
        """Write a TextGrid file.

        :param filename: (str)

        """
        if self.is_empty():
            raise AioNoTiersError("TextGrid")

        min_time_point = self.get_min_loc()
        max_time_point = self.get_max_loc()
        if min_time_point is None or max_time_point is None:
            # only empty tiers in the transcription
            raise AioNoTiersError("TextGrid")

        # a TextGrid holds neither metadata, nor ctrl vocab, nor media: if
        # the transcription has some, they are written into a tier of the file
        unsupported = self.create_unsupported_tier()

        try:
            # we have to remove the hierarchy because instead we can't fill gaps
            hierarchy = self._remove_hierarchy()
            try:
                # the tiers with disjoint intervals are not supported
                tiers = [tier for tier in self if tier.is_disjoint() is False]

                with open(filename, 'w', encoding=sg.__encoding__, newline="", buffering=8096) as fp:

                    # Write the header
                    fp.write(sppasTextGrid._serialize_textgrid_header(
                        min_time_point.get_midpoint(),
                        max_time_point.get_midpoint(),
                        len(tiers)))

                    # Write each tier
                    for i, tier in enumerate(tiers):

                        # intervals of annotations must be in a continuum
                        # (this won't do anything if it's not necessary...)
                        new_tier = fill_gaps(tier, min_time_point, max_time_point)
                        new_tier = merge_overlapping_annotations(new_tier)
                        new_tier = sppasTextGrid._join_intervals(new_tier)

                        # Write the header of the tier
                        try:
                            fp.write(sppasTextGrid._serialize_tier_header(new_tier,
                                                                          i+1))
                        except:
                            fp.close()
                            raise

                        # Write annotations of the tier
                        is_point = new_tier.is_point()
                        for a, annotation in enumerate(new_tier):
                            if is_point is True:
                                fp.write(sppasTextGrid._serialize_point_annotation(
                                    annotation, a+1))
                            else:
                                fp.write(sppasTextGrid._serialize_interval_annotation(
                                    annotation, a+1))

                    fp.close()
            finally:
                self._restore_hierarchy(hierarchy)
        finally:
            # the tier of the preserved information is a way to write, not data
            if unsupported is not None:
                self.pop(self.get_tier_index(unsupported.get_name()))

    # -----------------------------------------------------------------------

    @staticmethod
    def _join_intervals(tier):
        """Return a tier in which each interval begins at the end of the previous.

        Two points are equal if their radius cover the difference between
        their midpoints. A TextGrid has no radius: the midpoints must be equal.

        The given tier is not modified. It is returned if there is nothing
        to change.

        :param tier: (sppasTier)
        :return: (sppasTier)

        """
        if tier.is_interval() is False:
            return tier

        begins = [ann.get_lowest_localization().get_midpoint() for ann in tier]
        ends = [ann.get_highest_localization().get_midpoint() for ann in tier]
        if all(end <= begin for end, begin in zip(ends, begins[1:])):
            return tier

        for i in range(1, len(tier)):
            end = ends[i-1]
            if end > begins[i]:
                if begins[i-1] < begins[i]:
                    bound = begins[i]
                elif end < ends[i]:
                    bound = end
                else:
                    # both are at the same time: each one has a half
                    bound = (begins[i-1] + end) / 2.
                ends[i-1] = bound
                begins[i] = bound
                ends[i] = max(ends[i], end)

        new_tier = sppasTier(tier.get_name())
        for ann, begin, end in zip(tier, begins, ends):
            new_tier.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(float(begin)), sppasPoint(float(end)))),
                [label.copy() for label in ann.get_labels()])

        return new_tier

    # -----------------------------------------------------------------------

    @staticmethod
    def _serialize_textgrid_header(xmin, xmax, size):
        """Create a string with the header of the textgrid."""
        content = sppasBasePraat._serialize_header("TextGrid", xmin, xmax)
        content += 'tiers? <exists>\n'
        content += 'size = {:d}\n'.format(size)
        content += 'item []:\n'
        return content

    # -----------------------------------------------------------------------

    @staticmethod
    def _serialize_tier_header(tier, tier_number):
        """Create the string with the header for a new tier."""
        if len(tier) == 0:
            raise AioEmptyTierError("TextGrid", tier.get_name())

        content = '\titem [{:d}]:\n'.format(tier_number)
        content += '\t\tclass = "{:s}"\n'.format('IntervalTier'
                                                 if tier.is_interval()
                                                 else 'TextTier')
        content += '\t\tname = "{:s}"\n'.format(tier.get_name())
        content += '\t\txmin = {}\n'.format(
            tier.get_first_point().get_midpoint())
        content += '\t\txmax = {}\n'.format(
            tier.get_last_point().get_midpoint())
        content += '\t\tintervals: size = {:d}\n'.format(len(tier))
        return content

    # -----------------------------------------------------------------------

    @staticmethod
    def _serialize_interval_annotation(annotation, number):
        """Convert an annotation consisting of intervals to the TextGrid format.

        A time value can be written with a maximum of 18 digits, like in Praat.

        :param annotation: (sppasAnnotation)
        :param number: (int) the index of the annotation in the tier + 1.
        :returns: (unicode)

        """
        content = '\t\tintervals [{:d}]:\n'.format(number)
        content += '\t\t\txmin = {}\n'.format(
            annotation.get_lowest_localization().get_midpoint())
        content += '\t\t\txmax = {}\n'.format(
            annotation.get_highest_localization().get_midpoint())
        content += sppasBasePraat._serialize_labels_text(annotation)
        return u(content)

    # -----------------------------------------------------------------------

    @staticmethod
    def _serialize_point_annotation(annotation, number):
        """Convert an annotation consisting of points to the TextGrid format.

        :param annotation: (sppasAnnotation)
        :param number: (int) the index of the annotation in the tier + 1.
        :returns: (unicode)

        """
        text = sppasBasePraat._serialize_labels_text(annotation)
        text = text.replace("text =", "mark =")

        content = '\t\t\tpoints [{:d}]:\n'.format(number)
        content += '\t\t\ttime = {}\n'.format(
            annotation.get_lowest_localization().get_midpoint())
        content += text
        return u(content)

# ---------------------------------------------------------------------------


class sppasBaseNumericalTier(sppasBasePraat):
    """SPPAS PitchTier, IntensityTier, etc reader and writer.

    Support of Praat file formats with only one tier of numerical values like
    pitch, intensity, etc.

    """

    def __init__(self, name=None):
        """Initialize a new sppasBaseNumericalTier instance.

        :param name: (str) This transcription name.

        """
        if name is None:
            name = self.__class__.__name__
        super(sppasBaseNumericalTier, self).__init__(name)
        self.trs_type = "MEASURE"

        self._accept_multi_tiers = False
        self._accept_no_tiers = False
        self._accept_empty_tier = False
        self._accept_metadata = False
        self._accept_comments = False
        self._accept_ctrl_vocab = False
        self._accept_media = False
        self._accept_hierarchy = False
        self._accept_interval = False
        self._accept_disjoint = False
        self._accept_alt_localization = False
        self._accept_alt_tag = False
        self._accept_radius = False
        self._accept_gaps = False
        self._accept_overlaps = False

    # -----------------------------------------------------------------------

    def _read(self, filename):
        """Read a file of any numerical file type.

        :param filename: (str) the input file name

        """
        # get the content of the file
        lines = load(filename, sg.__encoding__)
        if len(lines) < 7:
            raise AioLineFormatError(len(lines), lines[-1])

        # parse the header of the file
        file_type = sppasBasePraat._parse_string(lines[1])
        tier = self.create_tier(file_type)

        last_line = sppasBasePraat._last_line_index(lines)
        cur_line = 6
        # if the size isn't named, it is a short numerical file
        is_long = not lines[5].strip().isdigit()

        # parse all lines of the file
        while cur_line < last_line:
            # Ignore the line: 'points [1]:'
            if is_long:
                cur_line += 1
                if cur_line > len(lines):
                    raise AioLineFormatError(cur_line, lines[-1])

            # Parse the localization
            midpoint = sppasBasePraat._parse_float(
                lines[cur_line], cur_line + 1)
            localization = sppasBasePraat.make_point(midpoint)
            cur_line += 1
            if cur_line >= len(lines):
                raise AioLineFormatError(cur_line, lines[-1])

            # Parse the tag value
            value = sppasBasePraat._parse_float(lines[cur_line], cur_line + 1)
            tag = sppasTag(value, tag_type="float")

            tier.create_annotation(sppasLocation(localization),
                                   sppasLabel(tag))
            cur_line += 1

    # -----------------------------------------------------------------------

    def _write(self, filename, file_type):
        """Write a file of the given file type.

        :param filename: (str)
        :param file_type: (str) Name of the file type (PitchTier, IntensityTier...)

        """
        if self.is_empty():
            raise AioNoTiersError(file_type)

        # Search for the tier
        if len(self) != 1:
            tier = self.find(file_type, case_sensitive=False)
            if tier is None:
                raise AioMultiTiersError("Praat "+file_type)
        else:
            tier = self[0]

        # we expect a not empty tier
        if tier.is_empty() is True:
            raise AioEmptyTierError("Praat "+file_type, tier.get_name())

        # we expect a tier with only sppasPoint
        if tier.is_point() is False:
            raise AioLocationTypeError(file_type, "intervals")

        # right... we can write (numerical value will be tested time-to-time)
        min_time_point = tier.get_first_point()
        max_time_point = tier.get_last_point()

        with open(filename, 'w', encoding=sg.__encoding__, newline="", buffering=8096) as fp:

            # Write the header
            fp.write(sppasBasePraat._serialize_header(
                file_type,
                min_time_point.get_midpoint(),
                max_time_point.get_midpoint()))
            fp.write(
                "points: size = {:d}\n".format(len(tier)))

            # Write the annotations
            for a, annotation in enumerate(tier):

                content = 'points [{:d}]:\n'.format(a+1)
                content += '\tnumber = {}\n'.format(
                    annotation.get_lowest_localization().get_midpoint())
                content += sppasBasePraat._serialize_labels_value(
                    annotation.get_labels())
                fp.write(content)

            fp.close()

# ---------------------------------------------------------------------------


class sppasPitchTier(sppasBaseNumericalTier):
    """SPPAS PitchTier reader and writer.

    """

    @staticmethod
    def detect(filename):
        """Check whether a file is of PitchTier format or not.

        :param filename: (str) Name of the file to check.
        :returns: (bool)

        """
        try:
            with open(filename, 'r', encoding=sg.__encoding__, newline="") as fp:
                file_type = sppasBasePraat._parse_string(fp.readline())
                object_class = sppasBasePraat._parse_string(fp.readline())
                fp.close()
                return file_type == "ooTextFile" and \
                       object_class == "PitchTier"
        except IOError:
            return False
        except UnicodeDecodeError:
            return False

    # -----------------------------------------------------------------------

    def __init__(self, name=None):
        """Initialize a new sppasPitchTier instance.

        :param name: (str) This transcription name.

        """
        if name is None:
            name = self.__class__.__name__
        super(sppasPitchTier, self).__init__(name)

        self.default_extension = "PitchTier"

    # -----------------------------------------------------------------------

    def read(self, filename):
        """Read a PitchTier file.

        :param filename: (str) the input file name

        """
        self._read(filename)

    # -----------------------------------------------------------------------

    def write(self, filename):
        """Write a PitchTier file.

        :param filename: (str)

        """
        self._write(filename, "PitchTier")

    # -----------------------------------------------------------------------

    def to_pitch(self):
        """Convert the PitchTier to Pitch values.

        :returns: list of pitch values with delta = 0.01

        """
        if self.is_empty():
            raise AioNoTiersError("PitchTier")
        pt = self.find("PitchTier")
        if pt is None:
            raise AioNoTiersError("PitchTier")
        if len(pt) < 2:
            raise AioEmptyTierError("PitchTier", "PitchTier")

        return sppasPitchTier.__to_pitch(pt)

    # -----------------------------------------------------------------------

    @staticmethod
    def __to_pitch(tier):
        """Linear interpolation between annotations of tier to get pitch.

        The value at index i is the pitch of the interval of time starting at
        i x delta. The first value is the one of the first annotation, and
        there's one value every delta seconds until the last annotation,
        whatever the gap between the annotations.

        """
        delta = 0.01
        points = list()
        for ann in tier:
            time = round(ann.get_lowest_localization().get_midpoint(), 6)
            points.append((time, ann.get_best_tag().get_typed_content()))

        first_time = points[0][0]
        last_time = points[-1][0]

        # from 0 to the first annotation. The rounding error of the division
        # must not change the index: 0.29 / 0.01 is 28.999999999999996.
        pitch = [0.] * int(round(first_time / delta, 6))

        # inside the range of the annotations
        steps = int(round((last_time - first_time) / delta, 6)) + 1
        i = 0
        for step in range(steps):
            time = first_time + (step * delta)
            while i < len(points) - 2 and time >= points[i + 1][0]:
                i += 1
            a, b = slope_intercept(points[i], points[i + 1])
            pitch.append(round(linear_fct(time, a, b), 6))

        # the interval of time of the last annotation
        if len(pitch) <= int(round(last_time / delta, 6)):
            pitch.append(round(points[-1][1], 6))

        return pitch

# ---------------------------------------------------------------------------


class sppasIntensityTier(sppasPitchTier):
    """SPPAS IntensityTier reader and writer.

    """

    @staticmethod
    def detect(filename):
        """Check whether a file is of IntensityTier format or not.

        :param filename: (str) Name of the file to check.
        :returns: (bool)

        """
        try:
            with open(filename, 'r', encoding=sg.__encoding__, newline="") as fp:
                file_type = sppasBasePraat._parse_string(fp.readline())
                object_class = sppasBasePraat._parse_string(fp.readline())
                fp.close()
                return file_type == "ooTextFile" \
                       and object_class == "IntensityTier"
        except IOError:
            return False
        except UnicodeDecodeError:
            return False

    # -----------------------------------------------------------------------

    def __init__(self, name=None):
        """Initialize a new sppasIntensityTier instance.

        :param name: (str) This transcription name.

        """
        if name is None:
            name = self.__class__.__name__
        super(sppasIntensityTier, self).__init__(name)

        self.default_extension = "IntensityTier"

    # -----------------------------------------------------------------------

    def read(self, filename):
        """Read a IntensityTier file.

        :param filename: (str) the input file name

        """
        self._read(filename)

    # -----------------------------------------------------------------------

    def write(self, filename):
        """Write a IntensityTier file.

        :param filename: (str)

        """
        self._write(filename, "IntensityTier")
