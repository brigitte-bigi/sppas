# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.imgdata.imgsightsreader.py
:author:   Brigitte Bigi, Florian Lopitaux
:contact:  contact@sppas.org
:summary:  Read a CSV or XRA file and load sights of an image.

.. _This file is part of SPPAS: <https://sppas.org/>
..
    ---------------------------------------------------------------------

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

    ---------------------------------------------------------------------

"""

from __future__ import annotations
import logging
import os
import re

from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import sppasError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasExtensionReadError
from sppas.core.coreutils import sppasIOError
from sppas.src.anndata import sppasXRA

from .sights import sppasSights
from .coordinates import sppasCoords

# ---------------------------------------------------------------------------


class sppasImageSightsReader:
    """Read&create sights from a CSV/XRA file.

    The CSV file must have the following columns:

        - index of the object in the image, or 1;
        - index of the sights in the image, or their average score;
        - success -- like in OpenFace2 CSV results
        - number of sights
        - all x values
        - all y values
        - all z values -- if not None; it is "none" for a sight without z
        - image name

    """

    def __init__(self, input_file: str, csv_separator: str = ";"):
        """Set the list of sights defined in the given file.

        :param input_file: (str) Coords from a sppasCoordsImageWriter
        :param csv_separator: (char) Optional parameter, ';' character by default
                                     Columns separator in the CSV file

        :raises sppasTypeError: If one of the two parameters are not a string object
        :raises sppasIOError: If the input file is not found
        :raises sppasExtensionReadError: If the extension of the input file is not 'xra' or 'csv'

        """
        if not isinstance(input_file, str):
            raise sppasTypeError(input_file, "str")

        if not os.path.exists(input_file):
            raise sppasIOError(input_file)

        # List of coordinates, and corresponding image filenames
        self.sights = list()

        _, file_extension = os.path.splitext(input_file)
        if file_extension.lower() == ".csv":
            if not isinstance(csv_separator, str):
                raise sppasTypeError(csv_separator, "str")

            self.__load_from_csv(input_file, csv_separator)

        elif file_extension.lower() == ".xra":
            self.__load_from_xra(input_file)

        else:
            raise sppasExtensionReadError("Unrecognized extension, expected .csv or .xra. "
                                          "Got {0} instead.".format(file_extension))

    # -----------------------------------------------------------------------

    def __load_from_csv(self, input_file: str, separator: str) -> None:
        """Initialize all sights data from the csv file data loaded.

        :param input_file: (str) Coords from a sppasCoordsImageWriter
        :param separator: (char) Columns separator in the CSV file

        :raises sppasTypeError: If the csv has a bad value in this data

        """
        with open(input_file, "r", encoding="utf-8") as csv:
            lines = csv.readlines()

        # Browse the (expected only one) line(s) to get sights.
        for line in lines:
            content = line.strip().split(separator)
            # column to indicate a success: 1 if yes
            if len(content) > 3 and content[2] == "1":
                self.sights.append(self.__parse_csv_sights(content))

    # -----------------------------------------------------------------------

    def __parse_csv_sights(self, content: list) -> sppasSights:
        """Return the sights of a line of the csv file.

        :param content: (list) Columns of the line
        :raises: sppasTypeError: If a column has a bad value
        :return: (sppasSights)

        """
        # The columns after the (x, y) values are the z values, if any, and
        # the name of the image, if any.
        try:
            nb_sights = int(content[3])
            x_values = [int(v) for v in content[4:4 + nb_sights]]
            y_values = [int(v) for v in content[4 + nb_sights:4 + 2*nb_sights]]
        except ValueError:
            raise sppasTypeError(content, "int")
        if len(y_values) != nb_sights:
            raise sppasTypeError(content, "{:d} (x, y) values".format(nb_sights))

        z_values = [None] * nb_sights
        others = content[4 + 2*nb_sights:4 + 3*nb_sights]
        if len(others) == nb_sights:
            try:
                for i in range(nb_sights):
                    if others[i] != "none":
                        z_values[i] = int(others[i])
            except ValueError:
                # these columns are not the ones of the z values
                z_values = [None] * nb_sights

        sights = sppasSights(nb_sights)
        for i in range(nb_sights):
            sights.set_sight(i, x_values[i], y_values[i], z_values[i])
        return sights

    # -----------------------------------------------------------------------

    def __load_from_xra(self, input_file: str) -> None:
        """Initialize all sights data from the xra file data loaded.

        :param input_file: (str) Coords from a sppasCoordsImageWriter

        :raises sppasError: If the annotation file doesn't contain any sights tier.

        """
        # read the annotation file
        transcription = sppasXRA("HandImageSights")
        transcription.read(input_file)

        # Get the tier with the expected type:
        # location is point and labels are fuzzy points
        tier = None

        for current_tier in transcription:
            if current_tier.is_point() is True and current_tier.is_fuzzypoint() is True:
                tier = current_tier
                break

        if tier is None:
            raise sppasError("No valid tier in XRA. Cant load sights.")

        # Browse the (expected only one) annotation(s) to get sights.
        for annotation in tier:
            self.sights.extend(self.__parse_xra_sights(annotation.get_labels()))

    # -----------------------------------------------------------------------

    def __parse_xra_sights(self, labels: list) -> list:
        """Return the sights of each object of an annotation.

        The key of a sight ends with its index. What is before this index is
        the same for all the sights of an object: a hand, a face, etc.

        :param labels: (list of sppasLabel) Labels of the annotation
        :return: (list of sppasSights) One for each object

        """
        # the (index, label) of the sights of each object
        objects = dict()
        for label in labels:
            key = str(label.get_key())
            index = re.search("[0-9]+$", key)
            if index is None:
                logging.error("The key of the sight is incorrect: {:s}".format(key))
                continue
            name = key[:index.start()].strip()
            if name not in objects:
                objects[name] = list()
            objects[name].append((int(index.group()), label))

        if len(objects) == 0:
            return [sppasSights(nb=len(labels))]

        all_sights = list()
        for name in objects:
            nb_sights = len(objects[name])
            if len(objects) == 1:
                # the labels with an incorrect key are the ones of this object
                nb_sights = len(labels)
            current_sights = sppasSights(nb=nb_sights)

            for index, label in objects[name]:
                tag = label.get_best()

                # get score
                score = label.get_score(tag)

                # get coordinates
                fuzzy_point = tag.get_typed_content()
                x, y = fuzzy_point.get_midpoint()

                try:
                    current_sights.set_sight(index, x, y, z=fuzzy_point.get_z(), score=score)
                except IndexRangeException:
                    logging.error("The index of the sight is incorrect: {:s}".format(label.get_key()))

            all_sights.append(current_sights)

        return all_sights
