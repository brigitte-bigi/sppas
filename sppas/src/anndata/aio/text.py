# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.anndata.aio.text.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Text readers and writers for raw text, column-based text, csv.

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

import logging
import os
import datetime
import re
import csv

from sppas.core.config import sg
from sppas.core.coreutils import sppasUnicode
from sppas.src.utils.datatype import sppasType

from ..anndataexc import AioMultiTiersError
from ..anndataexc import AioLineFormatError
from ..ann.annlocation import sppasLocation
from ..ann.annlocation import sppasPoint
from ..ann.annlocation import sppasInterval
from ..media import sppasMedia

from .basetrsio import sppasBaseIO
from .aioutils import format_labels
from .aioutils import serialize_labels
from .aioutils import is_ortho_tier
from .aioutils import load

# ---------------------------------------------------------------------------

COLUMN_SEPARATORS = [' ', ',', ';', ':', '\t']

# ---------------------------------------------------------------------------


class sppasBaseText(sppasBaseIO):
    """SPPAS base text reader and writer.

    """

    def __init__(self, name=None):
        """Initialize a new sppasBaseText instance.

        :param name: (str) This transcription name.

        """
        if name is None:
            name = self.__class__.__name__
        super(sppasBaseText, self).__init__(name)

        self.software = ""

        self._accept_multi_tiers = True
        self._accept_no_tiers = True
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
        self._accept_gaps = True
        self._accept_overlaps = True

    # -----------------------------------------------------------------------

    @staticmethod
    def make_point(data):
        """Convert data into the appropriate sppasPoint().

        No radius is fixed if data is an integer.
        A default radius of 0.001 seconds if data is a float.

        :param data: (any type)
        :returns: sppasPoint().

        """
        try:
            if data.isdigit() is True:
                return sppasPoint(int(data))
        except AttributeError:
            # data is not a string
            data = float(data)

        return sppasPoint(data, radius=0.001)

    # -----------------------------------------------------------------------

    @staticmethod
    def is_comment(line):
        """Check if the line is a comment, ie starts with ';;'.

        :param line: (str/unicode)
        :returns: boolean

        """
        sp = sppasUnicode(line)
        line = sp.to_strip()

        return line.startswith(";;")

    # -----------------------------------------------------------------------

    @staticmethod
    def format_quotation_marks(text):
        """Remove initial and final quotation mark.

        :param text: (str/unicode) Text to clean
        :returns: (unicode) the text without initial and final quotation mark.

        """
        text = sppasUnicode(text).to_strip()
        if len(text) >= 2:
            if (text.startswith('"') and text.endswith('"')) \
              or (text.startswith("'") and text.endswith("'")):
                text = text[1:-1]

        return text

    # -----------------------------------------------------------------------

    @staticmethod
    def split_lines(lines, separator=" "):
        """Split the lines with the given separator.

        :param lines: (list) List of lines
        :param separator: (char) a character used to separate columns of the lines
        :returns: Lines (list) separated by columns (list) or None if error.

        """
        line_columns = list()
        nb_col = -1

        for line in lines:
            # do not use sppasUnicode().to_strip() which will format
            # all separators... So, use the standard strip() method.
            line = line.strip()

            # ignore empty lines and comments
            if len(line) == 0 or line.startswith(';;'):
                continue

            # estimate the number of columns and
            # check if it matches with the previous ones
            split_line = line.split(separator)

            if nb_col == -1:
                nb_col = len(split_line)
            elif nb_col != len(split_line):
                return None

            line_columns.append(split_line)

        return line_columns

    # -----------------------------------------------------------------------

    @staticmethod
    def _parse_comment(comment, meta_object):
        """Parse a comment and eventually fill metadata.

        :param comment: (str) A line of a file
        :param meta_object: (sppasMeta)

        """
        comment = comment.replace(";;", "")
        comment = comment.strip()
        if '=' in comment:
            tab_comment = comment.split('=')
            if len(tab_comment) == 2:
                meta_key = tab_comment[0].strip()
                meta_val = tab_comment[1].strip()
                meta_object.set_meta(meta_key, meta_val)

    # -----------------------------------------------------------------------

    @staticmethod
    def fix_location(content_begin, content_end):
        """Fix the location from the content of the data.

        :param content_begin: (str) The content of a column representing
        the begin of a localization.
        :param content_end: (str) The content of a column representing
        the end of a localization.
        :returns: sppasLocation or None

        """
        begin = sppasBaseText.format_quotation_marks(content_begin)
        end = sppasBaseText.format_quotation_marks(content_end)

        has_begin = len(begin.strip()) > 0
        has_end = len(end.strip()) > 0

        if has_begin and has_end:
            b = sppasBaseText.make_point(begin)
            e = sppasBaseText.make_point(end)
            if b == e:
                localization = b
            else:
                localization = sppasInterval(b, e)

        elif has_begin:
            localization = sppasBaseText.make_point(begin)

        elif has_end:
            localization = sppasBaseText.make_point(end)

        else:
            return None

        return sppasLocation(localization)

    # -----------------------------------------------------------------------

    @staticmethod
    def serialize_header(filename, meta_object):
        """Create a comment with the metadata to be written.

        :param filename: (str) Name of the file to serialize.
        :param meta_object: (sppasMeta)

        """
        header = sppasBaseText.serialize_header_software()
        header += ";; file_writer={:s}\n".format(meta_object.__class__.__name__)
        header += ";; file_name={:s}\n".format(os.path.basename(filename))
        header += ";; file_path={:s}\n".format(os.path.dirname(filename))
        header += ";; file_ext={:s}\n".format(os.path.splitext(filename)[1])
        header += ";;\n"
        header += sppasBaseText.serialize_metadata(meta_object)
        header += ";;\n"

        return header

    # -----------------------------------------------------------------------

    @staticmethod
    def serialize_header_software():
        """Serialize the header of a file with SPPAS information."""
        comment = ";; \n"
        comment += ";; software_name={:s}\n".format(sg.__name__)
        comment += ";; software_version={:s}\n".format(sg.__version__)
        comment += ";; software_url={:s}\n".format(sg.__url__)
        comment += ";; software_contact={:s}\n".format(sg.__contact__)
        comment += ";; software_copyright={:s}\n".format(sg.__copyright__)
        comment += ";; \n"
        now = datetime.datetime.now()
        comment += ";; file_write_date={:d}-{:d}-{:d}\n" \
                   "".format(now.year, now.month, now.day)

        return comment

    # -----------------------------------------------------------------------

    @staticmethod
    def serialize_metadata(meta_object):
        """Serialize the metadata of an object in a multi-lines comment."""
        meta_keys = ["file_write_date", "file_writer",
                     "file_name", "file_path", "file_ext"]
        comment = ""
        for meta in meta_object.get_meta_keys():
            if "software" not in meta and meta not in meta_keys:
                comment += ';; {:s}={:s}\n'.format(meta, meta_object.get_meta(meta))

        return comment

    # -----------------------------------------------------------------------

    @staticmethod
    def create_media(media_url, meta_object):
        """Return the media of the given name (create it if necessary).

        :param media_url: (str) Name (url) of the media to search/create
        :param meta_object: (sppasTranscription)
        :returns: (sppasMedia)

        """
        media = None
        idt = media_url

        # Search the media in the object
        for m in meta_object.get_media_list():
            if m.get_filename() == idt:
                media = m

        if media is None:
            # Create a new media
            media = sppasMedia(idt)
            # Add the newly created media in the given object
            meta_object.add_media(media)

        return media

    # -----------------------------------------------------------------------

    @staticmethod
    def get_lines_columns(lines):
        """Column-delimited? Search for the relevant separator.

        :param lines: (list of str)
        :returns: lines (list) of columns (list of str)

        """
        nb_col = 0
        columns = None
        sep = None

        for separator in COLUMN_SEPARATORS:
            columns = sppasBaseText.split_lines(lines, separator)
            if columns is not None and \
                    len(columns) > 0 and \
                    len(columns[0]) > nb_col:
                sep = separator
        if sep is not None:
            columns = sppasBaseText.split_lines(lines, sep)

        return columns

# ----------------------------------------------------------------------------


class sppasRawText(sppasBaseText):
    """SPPAS raw text reader and writer.

    RawText does not support multiple tiers for writing (ok for reading).
    RawText accepts no tiers.
    RawText does not support empty tiers: an empty tier is not written.
    RawText does not support alternatives labels nor locations. Only the ones
    with the best score are saved.
    RawText can save only one tier.
    RawText does not support controlled vocabularies.
    RawText does not support hierarchy.
    RawText does not support metadata.
    RawText does not support media assignment.
    RawText supports points and intervals. It does not support disjoint intervals.
    RawText does not support alternative tags.
    RawText does not support radius.

    RawText supports comments: such lines are starting with ';;'.

    """

    @staticmethod
    def detect(filename):
        """Detect if file is text."""
        # Open and load the content.
        try:
            with open(filename, 'r', encoding=sg.__encoding__, newline="") as fp:
                fp.readline()
                fp.close()
        except IOError:
            # can't open the file
            return False
        except UnicodeDecodeError:
            # can't open with SPPAS default encoding
            return False

        return True

    # -----------------------------------------------------------------------

    def __init__(self, name=None):
        """Initialize a new sppasRawText instance.

        :param name: (str) This transcription name.

        """
        if name is None:
            name = self.__class__.__name__
        super(sppasRawText, self).__init__(name)

        self.default_extension = "txt"
        self._accept_multi_tiers = False
        self._accept_comments = True

    # -----------------------------------------------------------------------

    def read(self, filename):
        """Read a raw file and fill the Transcription.

        The file can be a simple raw text (without location information).
        It can also be a column-based (table-style) file, so that each
        column represents the annotation of a tier (1st and 2nd columns
        are indicating the location).

        :param filename: (str)

        """
        lines = load(filename, sg.__encoding__)
        self._parse_lines(lines)

    # -----------------------------------------------------------------------

    def _parse_lines(self, lines):
        """Fill the transcription from the lines of the TXT file."""
        columns = sppasBaseText.get_lines_columns(lines)

        if columns is None:
            self.__format_raw_lines(lines)
            return

        if len(columns) == 0:
            return
        if len(columns[0]) == 1:
            self.__format_raw_lines(lines)
        else:
            self.__format_columns(columns)

    # -----------------------------------------------------------------------

    def __format_raw_lines(self, lines):
        """Format lines of a raw text.

        - Each 'CR/LF' is a unit separator, NOT added into the transcription.
        - Each '#' is a unit separator, added as a silence mark into the transcription.
        - Each line starting by ";;" is considered a comment.
        - Blank lines are ignored.

        :param lines: (list) List of lines.

        """
        tier = self.create_tier('RawTranscription')

        # Create faked-IPUs from lines -- Keep also comments
        new_lines = list()
        for line in lines:
            line = sppasUnicode(line).to_strip()
            if '\ufeff' in line:
                line = line.replace('\ufeff', '')

            # split lines at "#"
            if "#" in line:
                tab = line.split("#")
                for l in tab:
                    if len(l.strip()) > 0:
                        new_lines.append(l.strip())
            elif len(line) > 0:
                new_lines.append(line)

        # Fill-in the tier with IPUs
        n = 1
        for line in new_lines:
            self._create_annotation(tier, n, "#")
            n += 20

            if sppasBaseText.is_comment(line):
                # A comment can contain metadata
                sppasBaseText._parse_comment(line, self)
            else:
                self._create_annotation(tier, n, line)
                n += len(line)

        # Add the ending separator
        self._create_annotation(tier, n+20, "#")

    # -----------------------------------------------------------------------

    @staticmethod
    def _create_annotation(tier, rank, utterance):
        """Add the annotation corresponding to data of a line."""
        labels = format_labels(utterance)
        location = sppasLocation(sppasPoint(rank))
        tier.create_annotation(location, labels)

    # -----------------------------------------------------------------------

    def __format_columns(self, columns):
        """Format columns of a column-based text.

        :param columns: (list) List of columns (list).

        - 1st column: the begin localization (required)
        - 2nd column: the end localization (required)
        - 3rd column: the label of the 1st tier (optional)
        - 4th column: the label of the 2nd tier (optional)
        - ...
        or
        - the label is in the 1st column
        - 2nd/3rd columns are begin/end

        """
        nb_col = len(columns[0])
        # Create the tiers (one tier per column) but
        # the name of the tiers are unknown...
        self.create_tier('Transcription')
        for i in range(3, nb_col):
            self.create_tier('Tier-{:d}'.format(i-2))

        # Create the annotations of the tiers
        for instance in columns:
            if nb_col == 3 and sppasBaseIO.is_number(instance[0]) is False:
                location = sppasBaseText.fix_location(instance[1], instance[2])
                labels = format_labels(instance[0])
                self[0].create_annotation(location, labels)
            else:
                location = sppasBaseText.fix_location(instance[0], instance[1])
                for i in range(2, nb_col):
                    labels = format_labels(instance[i])
                    self[i-2].create_annotation(location, labels)

    # -----------------------------------------------------------------------

    def write(self, filename):
        """Write a RawText file.

        Labels are preserved, ie. separated by whitespace and alternative tags included.

        :param filename: (str)

        """
        if len(self._tiers) > 1:
            raise AioMultiTiersError(self.__class__.__name__)

        with open(filename, 'w', encoding=sg.__encoding__, newline="", buffering=8096) as fp:

            # no tier in the file.
            if self.is_empty() is True:
                return

            # write an header with the metadata
            fp.write(sppasBaseText.serialize_header(filename, self))

            tier = self[0]
            point = tier.is_point()
            if tier.is_empty():
                return

            if tier.get_name() == "RawTranscription":
                for ann in tier:
                    t = serialize_labels(ann.get_labels(), " ", "", True)
                    fp.write(t + '\n')
            else:
                for ann in tier:
                    t = serialize_labels(ann.get_labels(),
                                         separator=" ", empty="", alt=True)
                    if point:
                        mp = ann.get_lowest_localization().get_midpoint()
                        fp.write("{}\t\t{}\n".format(mp, t))
                    else:
                        b = ann.get_lowest_localization().get_midpoint()
                        e = ann.get_highest_localization().get_midpoint()
                        fp.write("{}\t{}\t{}\n".format(b, e, t))

            fp.close()

# ----------------------------------------------------------------------------


class sppasCSV(sppasBaseText):
    """SPPAS CSV reader and writer.

    CSV serializes the labels of an annotation separated by a whitespace,
    so the whitespaces of the metadata, of the controlled vocabularies and
    of the media written into the "DoNotEdit" tier are turned into
    underscores: this is a loss, they are not turned back when reading.

    """

    UNSUPPORTED_NO_WHITESPACE = True

    @staticmethod
    def detect(filename):
        """Check whether a file is of CSV format or not.

        :param filename: (str) Name of the file to check.
        :returns: (bool)

        """
        csv_line = re.compile(
            '^(("([^"]|"")*"|[^",]*),)+("([^"]|"")*"|[^",]*)$')

        # Open and load the content.
        try:
            lines = load(filename)
        except:
            return False

        for line in lines:
            if not csv_line.match(line):
                return False
        return True

    # -----------------------------------------------------------------------

    def __init__(self, name=None):
        """Initialize a new CSV instance.

        :param name: (str) This transcription name.

        """
        if name is None:
            name = self.__class__.__name__
        super(sppasCSV, self).__init__(name)

        self.default_extension = "csv"
        self._accept_multi_tiers = True

    # -----------------------------------------------------------------------

    def read(self, filename, signed=True):
        """Read a CSV file.

        :param filename: (str)
        :param signed: (bool) Indicate if the encoding is UTF-8 signed.
        If False, the default encoding is used.

        """
        enc = sg.__encoding__
        if signed is True:
            enc = 'utf-8-sig'

        # lines = load(filename, enc)
        lines = list()

        # Read file and print its rows.
        with open(filename, mode='r', encoding=enc, newline="") as fp:
            sample = fp.read(1024)
            # Only the numbers are not quoted in the files which are written
            # with this class: the first column is the name of the tier.
            quoted_name = re.match(r'"([^"]|"")*"([,;\t])[-+.\d]', sample)
            if quoted_name is not None:
                dialect = csv.excel()
                dialect.delimiter = quoted_name.group(2)
            else:
                # Get dialect from Sniffer, without the blank lines.
                dialect = csv.Sniffer().sniff(
                    "\n".join([line for line in sample.splitlines() if len(line.strip()) > 0]))
                # The first quotation marks can be after the sample.
                dialect.doublequote = True
            # Seek to beginning.
            fp.seek(0)

            # reading the CSV file. _reader is an instance of _csv.reader class.
            _reader = csv.reader(fp, dialect)
            for line in _reader:
                lines.append(line)
            logging.debug("{:d} lines were extracted from the CSV file {:s}"
                          "".format(len(lines), filename))

        if len(lines) > 0:
            self.__fill_tiers(lines, quoted_name is not None or sppasCSV._is_name_first(lines))

    # -----------------------------------------------------------------------

    def format_columns_lines(self, lines):
        """Append lines content into self.

        The algorithm doesn't suppose that the file is sorted by tiers

        :param lines: (list)

        """
        self.__fill_tiers(lines, sppasCSV._is_name_first(lines))

    # -----------------------------------------------------------------------

    @staticmethod
    def _is_name_first(lines):
        """Return True if the first column is surely the name of the tier.

        The columns are either "name, begin, end" or "begin, end, name". The
        name of a tier can be a number: the other lines, or a begin which is
        after the end, allow to know.

        :param lines: (list)
        :return: (bool)

        """
        is_first = False
        for row in lines:
            if len(row) < 4:
                continue
            numbers = [sppasType.is_number(col) for col in row[:3]]
            if numbers[0] is False and numbers[1] is True:
                is_first = True
            elif numbers[0] is True and numbers[2] is False and len(row[2].strip()) > 0:
                return False
            elif numbers == [True, True, True]:
                if float(row[0]) > float(row[1]) and float(row[1]) <= float(row[2]):
                    is_first = True

        return is_first

    # -----------------------------------------------------------------------

    @staticmethod
    def _get_row_columns(row, name_first):
        """Return the name of the tier, the begin and the end of a line.

        :param row: (list) The columns of a line
        :param name_first: (bool) The first column is surely the name
        :return: (tuple) or None if there is no number in the first columns

        """
        col1, col2, col3 = row[:3]
        if sppasType.is_number(col1) and (name_first is False or sppasType.is_number(col2) is False):
            return col3, col1, col2
        if sppasType.is_number(col2):
            return col1, col2, col3
        return None

    # -----------------------------------------------------------------------

    def __fill_tiers(self, lines, name_first):
        """Append lines content into self.

        If one of the times of a tier is a float, all of them are.

        :param lines: (list)
        :param name_first: (bool) The first column is surely the name

        """
        rows = list()
        float_tiers = set()
        for i, row in enumerate(lines):
            if len("".join(row).strip()) == 0:
                # a blank line
                continue

            if len(row) < 4:
                logging.warning("The CSV line {:d} should contains at least 4 "
                                "columns. Got {:d} instead.".format(i+1, len(row)))
                raise AioLineFormatError(i, row)

            columns = sppasCSV._get_row_columns(row, name_first)
            if columns is not None:
                rows.append((columns, " ".join(row[3:])))
                for value in columns[1:]:
                    if len(value.strip()) > 0 and sppasCSV.__is_integer(value) is False:
                        float_tiers.add(columns[0])

        for (tier_name, begin, end), content in rows:

            # Fix the name of the tier (column 1)
            tier = self.find(tier_name)
            if tier is None:
                tier = self.create_tier(tier_name)

            # Fix the location (columns 2 and 3)
            if tier_name in float_tiers:
                if sppasCSV.__is_integer(begin) is True:
                    begin = begin.strip() + ".0"
                if sppasCSV.__is_integer(end) is True:
                    end = end.strip() + ".0"
            location = sppasBaseText.fix_location(begin, end)
            if location is None:
                continue

            # Add the new annotation. WITH SOME WORSE TEST...
            if is_ortho_tier(tier_name):
                label = format_labels(content, separator="\n")
            else:
                label = format_labels(content, separator=" ")

            tier.create_annotation(location, label)

        # the file can hold a tier with what a CSV can't hold otherwise
        self.parse_unsupported_tier()

    # -----------------------------------------------------------------------

    @staticmethod
    def __is_integer(value):
        """Return True if the content of a column is an integer."""
        return value.strip().isdigit()

    # -----------------------------------------------------------------------

    def write(self, filename, signed=True):
        """Write a CSV file.

        Because the labels can be only on one line, the whitespace is used
        to separate labels (instead of CR in other formats like textgrid).

        :param filename: (str)
        :param signed: (bool) Indicate if the encoding is UTF-8 signed.
        If False, the default encoding is used.

        """
        enc = sg.__encoding__
        if signed is True:
            enc = 'utf-8-sig'

        # a CSV holds neither metadata, nor ctrl vocab, nor media: if the
        # transcription has some, they are written into a tier of the file
        unsupported = self.create_unsupported_tier()

        try:
            with open(filename, 'w', encoding=enc, newline="", buffering=8096) as fp:
                csvwriter = csv.writer(fp, delimiter=',', quotechar='"', quoting=csv.QUOTE_NONNUMERIC)
                for tier in self._tiers:
                    name = tier.get_name()
                    point = tier.is_point()
                    for ann in tier:
                        content = serialize_labels(ann.get_labels(), separator=" ", empty="", alt=True)
                        if point is True:
                            mp = ann.get_lowest_localization().get_midpoint()
                            csvwriter.writerow([name, mp, None, content])
                        else:
                            b = ann.get_lowest_localization().get_midpoint()
                            e = ann.get_highest_localization().get_midpoint()
                            csvwriter.writerow([name, b, e, content])
                fp.close()
        finally:
            # the tier of the preserved information is a way to write, not data
            if unsupported is not None:
                self.pop(self.get_tier_index(unsupported.get_name()))
