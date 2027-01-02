# -*- coding : UTF-8 -*-
"""
:filename: sppas.src.imgdata.imgsightswriter.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Image writer for sights of a face.

.. _This file is part of SPPAS: https://sppas.org/
..
    ---------------------------------------------------------------------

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

    ---------------------------------------------------------------------

"""

from __future__ import annotations
import mimetypes
import os
import logging
import cv2
import numpy

from sppas.src.anndata import sppasXRA
from sppas.src.anndata import sppasMedia
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag
from sppas.src.imgdata import sppasImage
from sppas.src.imgdata import sppasCoords
from sppas.src.imgdata import sppasCoordsImageWriter
from sppas.src.imgdata import sppasSights

# ---------------------------------------------------------------------------


class sppasImageFaceSightsReader(object):
    """Read&create sights from a CSV file.

    Unused and never tested.
    z-axis mustn't be in the csv file.

    """

    def __init__(self, csv_file: str) -> None:
        """Set the list of sights defined in the given file.

        :param csv_file: (str) File with the sights of a sppasSightsImageWriter

        """
        self.sights = list()
        with open(csv_file, "r", encoding="utf-8") as csv:
            lines = csv.readlines()

        if len(lines) > 0:
            for line in lines:
                content = line.split(";")
                # column to indicate a success: 1 if yes
                if content[2] == "1":
                    # number of sight values
                    nb = int(content[3])
                    s = sppasSights(nb)
                    scores = self.__parse_scores(content[4+(2*nb):4+(3*nb)], nb)
                    # extract all (x, y, score)
                    for i in range(nb):
                        x = int(content[4+i])
                        y = int(content[4+nb+i])
                        s.set_sight(i, x, y, None, scores[i])

                    self.sights.append(s)

    # -----------------------------------------------------------------------

    @staticmethod
    def __parse_scores(columns: list, nb: int) -> list:
        """Return the scores, or a list of None if the file has no score.

        The columns after the y values are the scores, if any, and the name
        of the image, if any.

        :param columns: (list of str) Columns after the y values
        :param nb: (int) Number of sights
        :return: (list of float) A float or None for each sight

        """
        scores = list()
        for column in columns:
            if column == "none":
                scores.append(None)
            else:
                try:
                    scores.append(float(column))
                except ValueError:
                    # these columns are not the ones of the scores
                    return [None] * nb

        if len(scores) != nb:
            return [None] * nb
        return scores

# ---------------------------------------------------------------------------


class sppasFaceSightsImageWriter(sppasCoordsImageWriter):
    """Write an image and optionally sppasSights into files.

    z-axis is ignored.

    """

    def __init__(self) -> None:
        """Create a new sppasSightsImageWriter instance.

        Write the given image in the given filename.
        Parts of the image can be extracted in separate image files.
        Output images can be resized.
        sppasSights can be drawn in any of such output images.

        """
        super(sppasFaceSightsImageWriter, self).__init__()

    # -----------------------------------------------------------------------

    def write_coords(self, fd, coords: sppasSights | None, sep: str = ";", write_success: bool = True) -> int:
        """Write sights in the given stream.

        :param fd: (Stream) File descriptor, String descriptor, stdout, etc
        :param coords: (sppasSights|None) sppasSights to write in other columns.
        :param sep: (str) CSV separator
        :param write_success: (bool) Write 0 or 1 in the 1st column
        :return: (int) 1 if sights are written, 0 if not

        """
        if coords is None:
            # write un-success
            fd.write("none{:s}0{:s}".format(sep, sep))
            return 0

        # write the average score, if we have one
        avg_score = coords.get_mean_score()
        if avg_score is None:
            fd.write("none{:s}".format(sep))
        else:
            fd.write("{:f}{:s}".format(avg_score, sep))

        # then write success, then coords
        if len(coords) > 0:
            # write success -- like in OpenFace2 CSV results
            if write_success is True:
                fd.write("1{:s}".format(sep))

            # number of sights
            fd.write("{:d}{:s}".format(len(coords), sep))

            # write all x values
            for x in coords.get_x():
                fd.write("{:d}{:s}".format(x, sep))

            # write all y values
            for y in coords.get_y():
                fd.write("{:d}{:s}".format(y, sep))

            # write confidence scores if they exist
            scores = coords.get_score()
            if scores is not None:
                for s in scores:
                    if s is None:
                        fd.write("none{:s}".format(sep))
                    else:
                        fd.write("{:f}{:s}".format(s, sep))

        else:
            # write success
            if write_success is True:
                fd.write("0{:s}".format(sep))
            return 0

        return 1

    # -----------------------------------------------------------------------

    def tag_image(self, image: sppasImage | None, coords: sppasSights | list | None,
                  colors: list = list()) -> sppasImage | None:
        """Tag the image at the given coords.

        :param image: (sppasImage|None) The image to write
        :param coords: (sppasSights|list|None) The sights of a face, or a list of sights or of coordinates
        :param colors: (list of tuple) List of (r,g,b), only the first one is used for the sights
        :return: (sppasImage|None) A copy of the image with the sights, or the image itself without coords

        """
        if image is None:
            return None
        if coords is None:
            return image
        for i, s in enumerate(reversed(coords)):
            if isinstance(s, sppasSights) is False:
                if isinstance(s, sppasCoords) is True:
                    img = sppasCoordsImageWriter.tag_image(self, image, coords, colors)
                    return img
                if isinstance(s, tuple) is False and len(s) != 4:
                    logging.error("A list of sights was expected.")
                    coords.remove(s)

        # Make a copy of the image to tag it without changing the given one
        img = sppasImage(input_array=image.copy())
        # Add colors if we need more
        if len(colors) > 0:
            rgb = colors[0]
        else:
            if len(self._colors['r']) < 2:
                nb = max(10, len(coords) - len(self._colors['r']) + 1)
                new_colors = sppasCoordsImageWriter.gen_colors(nb)
                self._colors.update(new_colors)
            r = self._colors['r'][0]
            g = self._colors['g'][0]
            b = self._colors['b'][0]
            rgb = (r, g, b)

        # Turn the given coords into a list of sights: either it is
        # already a list of sppasSights -- one per face, or it is the
        # sights of a single face -- a sppasSights or a list of tuples.
        if isinstance(coords, (list, tuple)) is True:
            all_sights = list()
            for s in coords:
                if isinstance(s, sppasSights) is True:
                    all_sights.append(s)
            if len(all_sights) != len(coords):
                all_sights = [coords]
        else:
            all_sights = [coords]

        for s in all_sights:
            img = self.__tag_sights(img, s, color=rgb)
        return img

    # -----------------------------------------------------------------------

    def __tag_sights(self, img: sppasImage, sights: sppasSights | list, color: tuple) -> numpy.ndarray:
        """Draw the sights and, if there are 68 ones, the lines between them.

        :param img: (sppasImage) The image, modified in-place
        :param sights: (sppasSights|list) The sights of a face
        :param color: (tuple) The (r,g,b) color of the sights
        :return: (numpy.ndarray) The tagged image

        """
        coords = list()
        for s in sights:
            x, y, z, c = s
            coords.append(sppasCoords(x, y, confidence=c))

        if len(coords) == 68:
            pts = list()
            for i in range(0, 17):
                pts.append([coords[i].x, coords[i].y])
            img = self.__draw_polyline(img, pts)
            pts = list()
            for i in range(17, 22):
                pts.append([coords[i].x, coords[i].y])
            img = self.__draw_polyline(img, pts)
            pts = list()
            for i in range(22, 27):
                pts.append([coords[i].x, coords[i].y])
            img = self.__draw_polyline(img, pts)
            pts = list()
            for i in range(27, 31):
                pts.append([coords[i].x, coords[i].y])
            img = self.__draw_polyline(img, pts)
            pts = list()
            for i in range(31, 36):
                pts.append([coords[i].x, coords[i].y])
            img = self.__draw_polyline(img, pts)
            pts = list()
            for i in range(36, 42):
                pts.append([coords[i].x, coords[i].y])
            img = self.__draw_polyline(img, pts, True)
            pts = list()
            for i in range(42, 48):
                pts.append([coords[i].x, coords[i].y])
            img = self.__draw_polyline(img, pts, True)
            pts = list()
            for i in range(48, 60):
                pts.append([coords[i].x, coords[i].y])
            img = self.__draw_polyline(img, pts, True)
            pts = list()
            for i in range(60, 68):
                pts.append([coords[i].x, coords[i].y])
            img = self.__draw_polyline(img, pts, True)

        for c in coords:
            img = cv2.circle(img, (c.x, c.y), 1, color, 2)

        return img

    # -----------------------------------------------------------------------

    def __draw_polyline(self, image: numpy.ndarray, pts: list, is_closed: bool = False) -> numpy.ndarray:
        """Draw a line between each point and the next one.

        :param image: (numpy.ndarray) The image, modified in-place
        :param pts: (list) List of [x, y]
        :param is_closed: (bool) Draw a line between the last point and the first one
        :return: (numpy.ndarray) The image with the lines

        """
        pts = numpy.array(pts, numpy.int32)
        pts = pts.reshape((-1, 1, 2))
        color = (240, 240, 240)
        thickness = 1
        return cv2.polylines(image, [pts], is_closed, color, thickness)

    # -----------------------------------------------------------------------

    def write_xra_coords(self, coords: sppasSights | list | None, out_xra_name: str, img_name: str = "") -> None:
        """Write or append sights in an XRA file.

        :param coords: (sppasSights|list|None) The sights of objects
        :param out_xra_name: (str) The filename of the XRA file to write
        :param img_name: (str) The filename of the image
        :raises: Exception: The XRA file exists, but without the tier of the sights

        """
        if coords is None:
            return
        for i, s in enumerate(reversed(coords)):
            if isinstance(s, sppasSights) is False:
                if isinstance(s, sppasCoords) is True:
                    sppasCoordsImageWriter.write_xra_coords(self, coords, out_xra_name)
                    return
                if isinstance(s, tuple) is False and len(s) != 4:
                    logging.error("Sights or a list of sights was expected.")
                    coords.remove(s)

        tiername = "ImgSights"
        if self._xra_tiername is not None:
            tiername = self._xra_tiername

        loc = sppasPoint(1)
        if os.path.exists(out_xra_name):
            trs = sppasXRA("ImageSights")
            trs.read(out_xra_name)
            tier = trs.find(tiername)
            if tier is None:
                raise Exception("Invalid tier in XRA. Can't add sights.")
            last_point = tier.get_last_point()
            loc = sppasPoint(last_point.get_midpoint() + 1)
        else:
            m = mimetypes.guess_type(img_name)
            if m[0] is None:
                fn, fe = os.path.splitext(img_name)
                mime_type = "image/" + fe[1:]
            else:
                mime_type = m[0]
            media = sppasMedia(img_name, mime_type=mime_type)
            tier = sppasTier(tiername)
            tier.set_media(media)
            trs = sppasXRA("ImageSights")
            trs.append(tier)

        # Turn the given coords into a list of sights: either it is
        # already a list of sppasSights -- one per face, or it is the
        # sights of a single face -- a sppasSights or a list of tuples.
        if isinstance(coords, (list, tuple)) is True:
            all_sights = list()
            for s in coords:
                if isinstance(s, sppasSights) is True:
                    all_sights.append(s)
            if len(all_sights) != len(coords):
                all_sights = [coords]
        else:
            all_sights = [coords]

        # Create one annotation for each face, at successive locations
        for sights in all_sights:
            labels = self.__sight_labels(sights)
            ann = tier.create_annotation(sppasLocation(loc), labels)
            ann.set_meta("image_name", img_name)
            loc = sppasPoint(loc.get_midpoint() + 1)

        # Override the XRA file
        trs.write(out_xra_name)

    # -----------------------------------------------------------------------

    @staticmethod
    def __sight_labels(sight: sppasSights | list) -> list:
        """Create a label for each sight of a face.

        :param sight: (sppasSights|list) The sights of a face
        :return: (list of sppasLabel)

        """
        labels = list()
        for i, c in enumerate(sight):
            if c is None:
                continue
            # Create the sppasTag() with (x,y) values
            tag = sppasTag((c[0], c[1]), tag_type="point")
            # Create the sppasLabel() with the sppasTag() and its score
            label = sppasLabel(tag, c[3])
            label.set_key("sight{:2d}".format(i))
            # Append to the list of labels of this annotation
            labels.append(label)
        return labels
