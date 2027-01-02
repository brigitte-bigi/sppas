# -*- coding : UTF-8 -*-
"""
:filename: sppas.src.imgdata.imgcoordswriter.py
:author:   Florian Hocquet, Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Write image with specific options, including coords.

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
from random import randint
import logging
import mimetypes
import os

from sppas.core.coreutils import sppasTrash
from sppas.core.coreutils import sppasTypeError
from sppas.src.anndata import sppasXRA
from sppas.src.anndata import sppasMedia
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag

from .coordinates import sppasCoords
from .image import sppasImage

# ---------------------------------------------------------------------------


class ImageCoordsWriterOptions(object):
    """Class to manage options of an image writer.

    Store the options to write an image and a set of coordinates:

    - write coordinates in a CSV file;
    - write coordinates in an XRA file;
    - write the image with coordinates tagged by a square;
    - write a set of cropped images in a folder;
    - can force all cropped images to be resized

    """

    def __init__(self):
        """Create a new ImageWriterOptions instance.

        Set options to their default values, i.e. do not write anything!

        """
        # The dictionary of outputs
        self._outputs = {"csv": False, "xra": True, "tag": False, "crop": False}

        # Force the width of output image files (0=No)
        self._width = 0
        # Force the height of output image files (0=No)
        self._height = 0

    # -----------------------------------------------------------------------

    def get_csv_output(self) -> bool:
        """Return True if coordinates will be saved in a CSV file."""
        return self._outputs["csv"]

    # -----------------------------------------------------------------------

    def set_csv_output(self, value: bool) -> None:
        """Set to True to save coordinates to a CSV file.

        :param value: (bool)

        """
        value = bool(value)
        if isinstance(value, bool) is False:
            raise TypeError
        self._outputs["csv"] = value

    # -----------------------------------------------------------------------

    def get_xra_output(self) -> bool:
        """Return True if coordinates will be saved in an XRA file."""
        return self._outputs["xra"]

    # -----------------------------------------------------------------------

    def set_xra_output(self, value: bool) -> None:
        """Set to True to save coordinates to a XRA file.

        :param value: (bool)

        """
        value = bool(value)
        if isinstance(value, bool) is False:
            raise TypeError
        self._outputs["xra"] = value

    # -----------------------------------------------------------------------

    def get_tag_output(self) -> bool:
        """Return True if faces of the image will be surrounded."""
        return self._outputs["tag"]

    # -----------------------------------------------------------------------

    def set_tag_output(self, value: bool) -> None:
        """Set to True to surround the faces of the image.

        :param value: (bool)

        """
        self._outputs["tag"] = bool(value)

    # -----------------------------------------------------------------------

    def get_crop_output(self) -> bool:
        """Return True if the option to crop faces is enabled."""
        return self._outputs["crop"]

    # -----------------------------------------------------------------------

    def set_crop_output(self, value: bool) -> None:
        """Set to true to create cropped images.

        :param value: (bool) True to enabled and False to disabled.

        """
        value = bool(value)
        if isinstance(value, bool) is False:
            raise TypeError
        self._outputs["crop"] = value

    # -----------------------------------------------------------------------

    def get_width(self) -> int:
        """Return the width of the output image files."""
        return self._width

    # -----------------------------------------------------------------------

    def set_width(self, value: int | None) -> None:
        """Set the width of output image files.

        :param value: (int) The width of outputs images and videos.

        """
        if isinstance(value, int) is False:
            raise TypeError
        if value < -1 or value > sppasCoords.MAX_W:
            raise ValueError
        self._width = value

    # -----------------------------------------------------------------------

    def get_height(self) -> int:
        """Return the height of the outputs files."""
        return self._height

    # -----------------------------------------------------------------------

    def set_height(self, value: int | None) -> None:
        """Set the height of outputs.

        :param value: (int) The height of outputs images and videos.

        """
        if isinstance(value, int) is False:
            raise TypeError
        if value < -1 or value > sppasCoords.MAX_H:
            raise ValueError
        self._height = value

    # -----------------------------------------------------------------------

    def get_size(self) -> tuple:
        """Return the size of the outputs files."""
        return self._width, self._height

    # -----------------------------------------------------------------------

    def set_size(self, width: int | None, height: int | None) -> None:
        """Set the size of outputs.

        :param width: (int) The width of outputs images and videos.
        :param height: (int) The height of outputs images and videos.

        """
        self.set_width(width)
        self.set_height(height)

    csv = property(get_csv_output, set_csv_output)
    xra = property(get_xra_output, set_xra_output)
    tag = property(get_tag_output, set_tag_output)
    crop = property(get_crop_output, set_crop_output)

# ---------------------------------------------------------------------------


class sppasCoordsReader(object):
    """Read&create coords from a CSV/XRA file.

    The CSV file must have the following columns:

        - index of the coords in the image;
        - confidence;
        - x; y; w; h;
        - image name

    """

    def __init__(self, input_file: str, csv_separator: str = ";"):
        """Set the list of coords defined in the given file.

        :param input_file: (str) coords from a sppasCoordsImageWriter
        :param csv_separator: (char) Columns separator in the CSV file

        """
        # List of coordinates, and corresponding image filenames
        self.coords = list()
        self.names = list()

        fn, fe = os.path.splitext(input_file)
        if fe.lower() == ".csv":
            self.__load_from_csv(input_file, csv_separator)
        elif fe.lower() == ".xra":
            self.__load_from_xra(input_file)
        else:
            raise Exception("Unrecognized extension, expected .csv or .xra. "
                            "Got {} instead.".format(fe))

    # -----------------------------------------------------------------------

    def __load_from_csv(self, input_file: str, separator: str) -> None:
        """Load the coords and the image names of a CSV file.

        A line without coords is ignored. The name is the index of the
        coords if the line has no image name.

        :param input_file: (str) Name of the CSV file
        :param separator: (char) Columns separator

        """
        with open(input_file, "r", encoding="utf-8") as csv:
            lines = csv.readlines()

        for line in lines:
            content = line.strip().split(separator)
            if len(content) > 5:
                coord = sppasCoords(int(content[2]), int(content[3]),
                                    int(content[4]), int(content[5]),
                                    float(content[1]))
                self.coords.append(coord)
                if len(content) > 6 and len(content[6]) > 0:
                    self.names.append(content[6])
                else:
                    self.names.append(content[0])

    # -----------------------------------------------------------------------

    def __load_from_xra(self, input_file: str) -> None:
        """Load the coords and the image names of an XRA file.

        :param input_file: (str) Name of the XRA file

        """
        trs = sppasXRA("ImageCoordinates")
        trs.read(input_file)
        if len(trs) == 1:
            tier = trs[0]
        else:
            tier = trs.find(sppasCoordsImageWriter._DEFAULT_TIERNAME)
        if tier is None:
            raise Exception("Invalid tier in XRA. Cant load coordinates.")

        for ann in tier:
            for label in ann.get_labels():
                for tag, score in label:
                    fuzzy_rect = tag.get_typed_content()
                    x, y, w, h = fuzzy_rect.get_midpoint()
                    coord = sppasCoords(x, y, w, h, score)
                    self.coords.append(coord)
                    media_name = ann.get_meta("image_name", "unk")
                    self.names.append(media_name)

# ---------------------------------------------------------------------------


class sppasCoordsImageWriter(object):
    """Write an image and optionally coordinates into files.

    """

    # Name of the tier with the coordinates, if no other one is set
    _DEFAULT_TIERNAME = "ImgCoords"

    # Two distinct colors have at least this difference of red, green and blue
    _COLOR_DISTANCE = 15

    # -----------------------------------------------------------------------

    @staticmethod
    def gen_colors(nb: int) -> dict:
        """Return a list of visually distinct colors.

        The number of distinct colors is limited: when there is no distinct
        value left, the farthest one of the existing ones is used.

        :param nb: (int) A number of colors
        :return: dict of (r, g, b) values

        """
        colors = {k: [] for k in 'rgb'}
        for i in range(nb):
            for k in colors:
                # For each value, the distance to the closest existing one
                distances = [min([abs(c - j) for j in set(colors[k])], default=256) for c in range(256)]
                limit = min(max(distances), sppasCoordsImageWriter._COLOR_DISTANCE)
                candidates = [c for c in range(256) if distances[c] >= limit]
                colors[k].append(candidates[randint(0, len(candidates) - 1)])
        return colors

    # -----------------------------------------------------------------------

    def __init__(self):
        """Create a new sppasCoordsImageWriter instance.

        Write the given image in the given filename.
        Parts of the image can be extracted in separate image files and/or
        surrounded on the given image.
        The extracted parts can be resized.

        """
        # Initialize the options manager
        self.options = ImageCoordsWriterOptions()
        self._colors = sppasCoordsImageWriter.gen_colors(10)
        self._csv_separator = ";"
        self._xra_tiername = None

    # -----------------------------------------------------------------------

    def get_colors(self) -> dict:
        """Return the list of (r, g, b) values to tag the image."""
        return self._colors

    # -----------------------------------------------------------------------

    def get_csv_sep(self) -> str:
        """Return the columns separator of the CSV files."""
        return self._csv_separator

    # -----------------------------------------------------------------------

    def set_xra_tiername(self, name: str) -> bool:
        """Set the name of the tier with the coordinates, only once.

        :param name: (str) Name of the tier
        :return: (bool) False if a name was already set

        """
        if self._xra_tiername is None:
            self._xra_tiername = name
            return True
        return False

    # -----------------------------------------------------------------------

    def get_xra_tiername(self) -> str | None:
        """Return the name of the tier with the coordinates, or None."""
        return self._xra_tiername

    # -----------------------------------------------------------------------

    def get_width(self) -> int:
        """Return the width of the saved images, 0 if not forced."""
        return self.options.get_width()

    def get_height(self) -> int:
        """Return the height of the saved images, 0 if not forced."""
        return self.options.get_height()

    # -----------------------------------------------------------------------

    def set_options(self, csv: bool | None = None, xra: bool | None = None, tag: bool | None = None,
                    crop: bool | None = None, width: int | None = None, height: int | None = None) -> None:
        """Set the value of each option.

        :param csv: (bool) Save the coordinates in a CSV file
        :param xra: (bool) Save the coordinates in an XRA file
        :param tag: (bool) Save the tagged image
        :param crop: (bool) Save the cropped images
        :param width: (int) Width of the saved images
        :param height: (int) Height of the saved images

        """
        if csv is not None:
            self.options.set_csv_output(csv)
        if xra is not None:
            self.options.set_xra_output(xra)
        if tag is not None:
            self.options.set_tag_output(tag)
        if crop is not None:
            self.options.set_crop_output(crop)
        if width is not None:
            self.options.set_width(width)
        if height is not None:
            self.options.set_height(height)

    # -----------------------------------------------------------------------

    def put_coords_into_trash(self, out_img_name: str) -> None:
        """Put the existing file of coordinates of an image into the trash.

        The coordinates are appended to an existing file when they are written.

        :param out_img_name: (str) The filename of the output image file

        """
        file_ext = ".xra"
        if self.options.get_csv_output() is True:
            file_ext = ".csv"

        coords_file = os.path.splitext(out_img_name)[0] + file_ext
        if os.path.exists(coords_file) is True:
            trash_name = sppasTrash().put_file_into(coords_file)
            logging.warning("A file with name {:s} is already existing. It is moved into the Trash of SPPAS "
                            "with name: {:s}".format(coords_file, trash_name))

    # -----------------------------------------------------------------------

    def write(self, image: sppasImage, coords: list, out_img_name: str, pattern: str = "") -> list:
        """Save the image into file(s) depending on the options.

        :param image: (sppasImage) The image to write
        :param coords: (list or list of list of sppasCoords) The coordinates of objects
        :param out_img_name: (str) The filename of the output image file
        :param pattern: (str) Pattern to add to a cropped image filename
        :return: List of created file names

        """
        if isinstance(image, sppasImage) is False:
            raise sppasTypeError("image", "sppasImage")
        if isinstance(coords, (list, tuple)) is False:
            raise sppasTypeError("coords", "(list, tuple)")

        new_files = list()
        if self.options.csv is True:
            fn, fe = os.path.splitext(out_img_name)
            out_csv_name = fn + ".csv"
            self.write_csv_coords(coords, out_csv_name, out_img_name)
            new_files.append(out_csv_name)

        if self.options.xra is True:
            fn, fe = os.path.splitext(out_img_name)
            out_xra_name = fn + ".xra"
            self.write_xra_coords(coords, out_xra_name, out_img_name)
            new_files.append(out_xra_name)

        if self.options.tag is True:
            self.write_tagged_img(image, coords, out_img_name)
            new_files.append(out_img_name)

        if self.options.crop is True:
            cropped_files = self.write_cropped_img(image, coords, out_img_name, pattern)
            new_files.extend(cropped_files)

        return new_files

    # -----------------------------------------------------------------------

    def write_csv_coords(self, coords: list, out_csv_name: str, img_name: str = "") -> None:
        """Write or append a list of coordinates in a CSV file.

        - index of the coords in the image
        - confidence
        - x, y, w, h
        - image name

        :param coords: (sppasCoords) The coordinates of objects
        :param out_csv_name: (str) The filename of the CSV file to write
        :param img_name: (str) The filename of the image

        """
        mode = "w"
        if os.path.exists(out_csv_name) is True:
            mode = "a+"

        with open(out_csv_name, mode, encoding="utf-8", newline="") as f:
            for i, c1 in enumerate(coords):

                if isinstance(c1, (list, tuple)) is False:
                    self.__write_csv_line(f, i + 1, c1, img_name)
                else:
                    for j, c2 in enumerate(c1):
                        self.__write_csv_line(f, j + 1, c2, img_name)

    # -----------------------------------------------------------------------

    def __write_csv_line(self, fd: object, index: int, coords: sppasCoords, img_name: str) -> None:
        """Write a line of the CSV file.

        :param fd: (Stream) File descriptor
        :param index: (int) Index of the coords in the image
        :param coords: (sppasCoords) The coordinates of an object
        :param img_name: (str) The filename of the image

        """
        fd.write("{:d}{:s}".format(index, self._csv_separator))
        self.write_coords(fd, coords, self._csv_separator)
        if len(img_name) > 0:
            fd.write("{:s}{:s}".format(img_name, self._csv_separator))
        fd.write("\n")

    # -----------------------------------------------------------------------

    def write_xra_coords(self, coords: list, out_xra_name: str, img_name: str = "") -> None:
        """Write or append a list of coordinates in an XRA file.

        - index of the coords in the image
        - confidence
        - x, y, w, h
        - image name

        :param coords: (sppasCoords) The coordinates of objects
        :param out_xra_name: (str) The filename of the XRA file to write
        :param img_name: (str) The filename of the image

        """
        tiername = sppasCoordsImageWriter._DEFAULT_TIERNAME
        if self._xra_tiername is not None:
            tiername = self._xra_tiername

        loc = sppasPoint(1)
        if os.path.exists(out_xra_name):
            trs = sppasXRA("ImageCoordinates")
            trs.read(out_xra_name)
            tier = trs.find(tiername)
            if tier is None:
                raise Exception("Invalid tier in XRA. Cant add coordinates.")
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
            trs = sppasXRA("ImageCoordinates")
            trs.append(tier)

        # Create the annotation representing the given list of coords
        labels = list()
        for c in self.__flatten(coords):
            if isinstance(c, sppasCoords) is False:
                c = sppasCoords.to_coords(c)
            tag = sppasTag((c.x, c.y, c.w, c.h), tag_type="rect")
            label = sppasLabel(tag, c.get_confidence())
            labels.append(label)
        ann = tier.create_annotation(sppasLocation(loc), labels)
        ann.set_meta("image_name", img_name)

        # Override the XRA file
        trs.write(out_xra_name)

    # -----------------------------------------------------------------------

    def write_coords(self, fd: object, coords: sppasCoords, sep: str = ";") -> None:
        """Write coordinates in the given stream.

        :param fd: (Stream) File descriptor, String descriptor, stdout, etc
        :param coords: (sppasCoordinates) Coordinates to write in other columns
        :param sep: (char) CSV separator

        """
        fd.write("{:f}{:s}".format(coords.get_confidence(), sep))
        fd.write("{:d}{:s}".format(coords.x, sep))
        fd.write("{:d}{:s}".format(coords.y, sep))
        fd.write("{:d}{:s}".format(coords.w, sep))
        fd.write("{:d}{:s}".format(coords.h, sep))

    # -----------------------------------------------------------------------

    def write_tagged_img(self, image: sppasImage, coords: list, out_img_name: str) -> sppasImage:
        """Tag and save the images with colored squares at given coords.

        The image is not resized: only the cropped ones are.

        :param image: (sppasImage) The image to write
        :param coords: (list or list of list of sppasCoords) The coordinates of objects
        :param out_img_name: (str) The filename of the output image file

        """
        # Tag the images with squares at the coords
        img = self.tag_image(image, coords)

        # Save the tagged image
        img.write(out_img_name)
        return img

    # -----------------------------------------------------------------------

    def tag_image(self, image: sppasImage, coords: list, colors: list = list()) -> sppasImage:
        """Tag the image at the given coords.

        :param image: (sppasImage) The image to write
        :param coords: (list of sppasCoords OR list(list of sppasCoords)) The coordinates of objects
        :param colors: list of (r,g,b) List of tuple with RGB int values
        :return: a copy of the image with colored squares at the given coords

        """
        if coords is None:
            return image
        if isinstance(image, sppasImage) is False:
            raise sppasTypeError("image", "sppasImage")
        if isinstance(coords, (list, tuple)) is False:
            raise sppasTypeError("coords", "(list, tuple)")

        # Make a copy of the image to tag it without changing the given one
        img = sppasImage(input_array=image.copy())
        w, h = img.size()
        pen_width = max(2, int(float(w + h) / 500.))

        # Add colors if we need more
        if len(colors) == 0 and len(coords) > len(self._colors['r']):
            nb = max(10, len(coords) - len(self._colors['r']) + 1)
            new_colors = sppasCoordsImageWriter.gen_colors(nb)
            for k in new_colors:
                self._colors[k].extend(new_colors[k])

        return self.tag_coords(img, coords, pen_width, colors)

    # -----------------------------------------------------------------------

    def tag_coords(self, img: sppasImage, coords: list, pen_width: int, colors: list = list()) -> sppasImage:
        """Tag image for the given coords.

        :param pen_width: (int) Thickness of the squares
        :param img: (sppasImage) The image to write
        :param coords: (list of sppasCoords OR list(list of sppasCoords)) The coordinates of objects
        :param colors: List of (r,g,b) Tuple with RGB int values
        :return: (sppasImage)

        """
        if coords is None:
            return img
        if isinstance(img, sppasImage) is False:
            raise sppasTypeError("image", "sppasImage")
        if isinstance(coords, (list, tuple)) is False:
            raise sppasTypeError("coords", "(list, tuple)")

        for i, c in enumerate(coords):
            if c is None:
                continue
            # Either use the i-th default color or the i-th given one
            if len(colors) != len(coords):
                # Get the i-th color
                n = len(self._colors['r'])
                r = self._colors['r'][i % n]
                g = self._colors['g'][i % n]
                b = self._colors['b'][i % n]
                rgb = (r, g, b)
            else:
                rgb = colors[i]

            # Draw the square and
            # the confidence inside the square if the coord is not a point
            if isinstance(c, (list, tuple)) is False:
                c = [c]
            img = img.isurround(c, color=rgb, thickness=pen_width, score=True)

        return img

    # -----------------------------------------------------------------------

    def write_cropped_img(self, image: sppasImage, coords: list, out_img_name: str, pattern: str = "") -> list:
        """Crop and save the images with squares at given coords.

        :param image: (sppasImage) The image to write
        :param coords: (sppasCoords) The coordinates of objects
        :param out_img_name: (str) The filename of the output image files
        :param pattern: (str) Pattern to add to each file
        :return: list of file names

        """
        cropped_files = list()
        for i, c in enumerate(self.__flatten(coords)):
            # Fix the image filename
            fn, fe = os.path.splitext(out_img_name)
            if len(pattern) > 0 and fn.endswith(pattern):
                # the out_img_name is already including the pattern
                fn = fn[:len(fn)-len(pattern)]
            out_iname = "{:s}_{:d}{:s}{:s}".format(fn, i+1, pattern, fe)

            # Crop the image at the coordinates & resize
            img = self.crop_and_size_image(image, c)

            # Resize the cropped image, if requested
            if self.options.get_width() > 0 or self.options.get_height() > 0:
                img = img.iresize(self.options.get_width(),
                                  self.options.get_height())

            # Save the cropped image
            img.write(out_iname)
            cropped_files.append(out_iname)

        return cropped_files

    # -----------------------------------------------------------------------

    def crop_and_size_image(self, image: sppasImage, coord: sppasCoords | tuple | list) -> sppasImage:
        """Crop the given image at the given coords and resize.

        :param image: (sppasImage) The image to write
        :param coord: (sppasCoords) The coordinates of the area to crop
        :return: (sppasImage)

        """
        # Crop the image at the coordinates
        img = image.icrop(coord)

        # Resize the cropped image
        img = img.iresize(self.options.get_width(),
                          self.options.get_height())

        return sppasImage(input_array=img)

    # -----------------------------------------------------------------------

    @staticmethod
    def __flatten(coords: list) -> list:
        """Return the list of coords from a list, or from a list of lists.

        :param coords: (list or list of list of sppasCoords) The coordinates of objects
        :return: (list) The coordinates, either sppasCoords or tuple

        """
        all_coords = list()
        for c in coords:
            if isinstance(c, (list, tuple)) and len(c) > 0 and isinstance(c[0], sppasCoords):
                all_coords.extend(c)
            else:
                all_coords.append(c)
        return all_coords
