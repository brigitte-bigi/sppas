# -*- coding : UTF-8 -*-
"""
:filename: sppas.src.videodata.coordsbuffer.py
:author:   Florian Hocquet, Brigitte Bigi
:contact:  contact@sppas.org
:summary:  A video buffer with coordinates and video writer stream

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

import io
import os
import shutil
import mimetypes
import logging

from sppas.core.coreutils import sppasTrash
from sppas.core.coreutils import sppasTypeError
from sppas.src.anndata import sppasXRA
from sppas.src.anndata import sppasAnnotation
from sppas.src.anndata import sppasMedia
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag
from sppas.src.imgdata import sppasCoords
from sppas.src.imgdata import sppasImage
from sppas.src.imgdata import sppasCoordsImageWriter

from .video import sppasVideoWriter
from .videobuffer import sppasVideoReaderBuffer
from .videobuffer import sppasBufferVideoWriter

video_extensions = tuple(sppasVideoWriter.FOURCC.keys())

# ---------------------------------------------------------------------------


class sppasCoordsVideoBuffer(sppasVideoReaderBuffer):
    """A video buffer of images with a list of coordinates."""

    def __init__(self, video: str | None = None, size: int = -1):
        """Create a new instance.

        :param video: (str|None) The video filename to browse
        :param size: (int) Number of images of the buffer or -1 for auto

        """
        super(sppasCoordsVideoBuffer, self).__init__(video, size=size, overlap=0)

        # The list of list of coordinates
        self.__coords = list()
        self.__init_coords()

    # -----------------------------------------------------------------------

    def __init_coords(self) -> None:
        """Assign an empty list of coordinates to each image of the buffer."""
        self.__coords = [list() for _ in range(self.get_buffer_size())]

    # -----------------------------------------------------------------------

    def reset(self) -> None:
        """Override. Reset all the info related to the buffer content."""
        sppasVideoReaderBuffer.reset(self)
        self.__init_coords()

    # -----------------------------------------------------------------------

    def next(self) -> bool:
        """Override. Fill in the buffer with the next images & reset coords.

        :return: (bool) False if we reached the end of the video

        """
        ret = sppasVideoReaderBuffer.next(self)
        self.__init_coords()
        return ret

    # -----------------------------------------------------------------------

    def get_coordinates(self, buffer_index: int | None = None) -> list:
        """Return the coordinates of a given image or of all images.

        :param buffer_index: (int|None) Index of the image in the buffer, or None for all the loaded images
        :raises: NegativeValueError: Negative index of image
        :raises: IndexRangeException: Index of image higher than the size of the buffer
        :raises: ValueError: Coordinates are assigned to an index without image
        :return: (list of sppasCoords, or list of list of sppasCoords) Coordinates

        """
        if buffer_index is not None:
            buffer_index = self.check_buffer_index(buffer_index)
            return self.__coords[buffer_index]
        else:
            # The buffer is not full at the end of the video
            nb_images = self.__len__()
            for coords in self.__coords[nb_images:]:
                if len(coords) > 0:
                    raise ValueError("Coordinates were not properly associated to images of the buffer")
            return self.__coords[:nb_images]

    # -----------------------------------------------------------------------

    def set_coordinates(self, buffer_index: int, coords: list | tuple) -> None:
        """Set the coordinates to a given image index.

        :param buffer_index: (int) Index of the image in the buffer
        :param coords: (list of sppasCoords) Set the list of coords
        :raises: NegativeValueError: Negative index of image
        :raises: IndexRangeException: Index of image higher than the size of the buffer
        :raises: sppasTypeError: Not a list of coords

        """
        buffer_index = self.check_buffer_index(buffer_index)

        if isinstance(coords, (list, tuple)) is True:
            for c in coords:
                if isinstance(c, sppasCoords) is False:
                    raise sppasTypeError(str(type(c)), "sppasCoords")
            if isinstance(coords, tuple) is True:
                coords = list(coords)
            self.__coords[buffer_index] = coords

        else:
            raise sppasTypeError(str(type(coords)), "list/tuple")

    # -----------------------------------------------------------------------

    def index_coordinate(self, buffer_index: int, coord: sppasCoords) -> int:
        """Return the index of the given coordinate.

        :param buffer_index: (int) Index of the image in the buffer
        :param coord: (sppasCoords) The coord to search
        :raises: NegativeValueError: Negative index of image
        :raises: IndexRangeException: Index of image higher than the size of the buffer
        :raises: ValueError: The coord is not in the ones of the image
        :return: (int) Index of the coord

        """
        buffer_index = self.check_buffer_index(buffer_index)
        return self.__coords[buffer_index].index(coord)

    # -----------------------------------------------------------------------

    def get_coordinate(self, buffer_index: int, coord_index: int) -> sppasCoords:
        """Return a coordinate of a given image.

        :param buffer_index: (int) Index of the image in the buffer
        :param coord_index: (int) Index of the coord
        :raises: NegativeValueError: Negative index of image
        :raises: IndexRangeException: Index of image higher than the size of the buffer
        :raises: ValueError: The image has no coordinates
        :raises: IndexError: Invalid index of coord
        :return: (sppasCoords) Coordinates

        """
        buffer_index = self.check_buffer_index(buffer_index)
        if len(self.__coords[buffer_index]) == 0:
            raise ValueError("No coordinate at buffer index {:d}".format(buffer_index))
        if 0 <= coord_index < len(self.__coords[buffer_index]):
            return self.__coords[buffer_index][coord_index]

        raise IndexError(
            "Invalid coordinate index value {:d}. Should range [0; {:d}["
            "".format(coord_index, len(self.__coords[buffer_index])))

    # -----------------------------------------------------------------------

    def set_coordinate(self, buffer_index: int, coord_index: int, coord: sppasCoords) -> None:
        """Replace a coordinate of a given image.

        :param buffer_index: (int) Index of the image in the buffer
        :param coord_index: (int) Index of the coord to replace
        :param coord: (sppasCoords) The new coord
        :raises: NegativeValueError: Negative index of image
        :raises: IndexRangeException: Index of image higher than the size of the buffer
        :raises: sppasTypeError: Not a coord
        :raises: ValueError: Invalid index of coord

        """
        buffer_index = self.check_buffer_index(buffer_index)
        if 0 <= coord_index < len(self.__coords[buffer_index]):
            if isinstance(coord, sppasCoords):
                self.__coords[buffer_index][coord_index] = coord
            else:
                raise sppasTypeError(str(type(coord)), "sppasCoords")
        else:
            raise ValueError("Invalid coordinate index value.")

    # -----------------------------------------------------------------------

    def append_coordinate(self, buffer_index: int, coord: sppasCoords) -> None:
        """Append the coordinates to a given image index.

        :param buffer_index: (int) Index of the image in the buffer
        :param coord: (sppasCoords) Append the given coord
        :raises: NegativeValueError: Negative index of image
        :raises: IndexRangeException: Index of image higher than the size of the buffer
        :raises: sppasTypeError: Not a coord

        """
        buffer_index = self.check_buffer_index(buffer_index)

        if isinstance(coord, sppasCoords):
            self.__coords[buffer_index].append(coord)

        else:
            raise sppasTypeError(str(type(coord)), "sppasCoords")

    # -----------------------------------------------------------------------

    def remove_coordinate(self, buffer_index: int, coord: sppasCoords) -> None:
        """Remove the coordinates to a given image index.

        Nothing is done if the image has not the given coordinates.

        :param buffer_index: (int) Index of the image in the buffer
        :param coord: (sppasCoords) Remove the given coord
        :raises: NegativeValueError: Negative index of image
        :raises: IndexRangeException: Index of image higher than the size of the buffer

        """
        buffer_index = self.check_buffer_index(buffer_index)
        if coord in self.__coords[buffer_index]:
            self.__coords[buffer_index].remove(coord)

    # -----------------------------------------------------------------------

    def pop_coordinate(self, buffer_index: int, coord_index: int) -> None:
        """Remove the coordinates to a given image index.

        :param buffer_index: (int) Index of the image in the buffer
        :param coord_index: (int) Pop the given coord
        :raises: NegativeValueError: Negative index of image
        :raises: IndexRangeException: Index of image higher than the size of the buffer
        :raises: IndexError: Invalid index of coord

        """
        buffer_index = self.check_buffer_index(buffer_index)
        self.__coords[buffer_index].pop(coord_index)

# ---------------------------------------------------------------------------


class sppasCoordsVideoReader(object):
    """Read&create list of coords from a CSV or XRA file.

    The CSV file must have the following columns, in this order:

        - frame number: a new one is a new image
        - the index of the coords (ignored)
        - timestamp (ignored)
        - confidence -- float
        - success -- int (0=failed, 1=success)
        - x, y, w, h -- int
        - buffer number (ignored)
        - index in the buffer (ignored)

    """

    def __init__(self, input_file: str, csv_separator: str = ";"):
        """Set the list of coords defined in the given file.

        :param input_file: (str) coords from a sppasCoordsVideoWriter
        :param csv_separator: (char) Columns separator in the CSV file
        :raises: Exception: Not supported extension, or invalid XRA file

        """
        # List of list of coordinates
        self.coords = list()

        fn, fe = os.path.splitext(input_file)
        if fe.lower() == ".csv":
            self.__load_from_csv(input_file, csv_separator)
        elif fe.lower() == ".xra":
            self.__load_from_xra(input_file)
        else:
            raise Exception("Unrecognized extension, expected .csv or .xra."
                            "Got {} instead.".format(fe))

    # -----------------------------------------------------------------------

    def __load_from_csv(self, input_file: str, separator: str) -> None:
        """Fill in the list of coords with the ones of a CSV file.

        :param input_file: (str) Name of the CSV file
        :param separator: (str) Columns separator

        """
        prev = -1
        with open(input_file, "r") as csv:
            lines = csv.readlines()

        if len(lines) > 0:
            for line in lines:
                if len(line.strip()) == 0:
                    continue
                columns = line.split(separator)
                # 1st coord = new image
                if int(columns[0]) != prev:
                    self.coords.append(list())
                    prev = int(columns[0])

                if int(columns[4]) == 1 and len(columns) > 8:
                    coord = sppasCoords(int(columns[5]),
                                        int(columns[6]),
                                        int(columns[7]),
                                        int(columns[8]),
                                        float(columns[3]))
                    self.coords[len(self.coords) - 1].append(coord)

    # -----------------------------------------------------------------------

    def __load_from_xra(self, input_file: str) -> None:
        """Fill in the list of coords with the ones of an XRA file.

        :param input_file: (str) Name of the XRA file
        :raises: Exception: Tier, media or framerate are not found

        """
        trs = sppasXRA("VideoCoordinates")
        trs.read(input_file)
        if len(trs) == 1:
            tier = trs[0]
        else:
            tier = trs.find(sppasCoordsVideoWriter().get_xra_tiername())
        if tier is None:
            raise Exception("No valid tier in XRA: not found. Cant load coordinates.")

        media = tier.get_media()
        if media is None:
            raise Exception("Invalid tier in XRA: no media. Cant load coordinates.")
        fps = media.get_meta("fps", None)
        if fps is None:
            raise Exception("Invalid media: no fps metadata. Cant load coordinates.")
        fps = float(fps)

        image_idx = 0
        for ann in tier:
            # get the frame index, i.e. starts from 0.
            frame_idx = ann.get_meta("frame_index", None)
            if frame_idx is None:
                loc = ann.get_location().get_highest_localization()
                start_time = loc.get_midpoint() - loc.get_radius()
                frame_idx = round(start_time * fps)
            else:
                frame_idx = int(frame_idx)

            for i in range(image_idx, frame_idx+1):
                self.coords.append(list())

            # fill in the list of coords at the current image index
            for label in ann.get_labels():
                for tag, score in label:
                    fuzzy_rect = tag.get_typed_content()
                    x, y, w, h = fuzzy_rect.get_midpoint()
                    coord = sppasCoords(x, y, w, h, score)
                    self.coords[frame_idx].append(coord)

            image_idx = frame_idx + 1

# ---------------------------------------------------------------------------


class sppasCoordsVideoWriter(sppasBufferVideoWriter):
    """Write a video, a set of images and/or coordinates into files.

    There are 4 main solutions to write the result (images+coords):

        1. CSV: coordinates into a spreadsheet
        2. XRA: coordinates into an XML annotation file
        3. video
        4. folder with images

    For 3 and 4, there are 2 options - at least one has to be selected:

        1. tag: draw a square for each coord in the original image
        2. crop: create one image for each coord

    """

    def __init__(self, image_writer: sppasCoordsImageWriter | None = None):
        """Create a new instance.

        Parts of each image can be extracted in separate image files and/or
        surrounded on the given image.
        Output video and images can be resized.

        :param image_writer: (sppasCoordsImageWriter|None) Writer of the images, with its options

        """
        # super(sppasBufferVideoWriter, self).__init__() # <-- does not work!!!
        sppasBufferVideoWriter.__init__(self)

        # Manage options and write images if needed
        self._img_writer = sppasCoordsImageWriter()
        if image_writer is not None:
            if isinstance(image_writer, sppasCoordsImageWriter) is True:
                self._img_writer = image_writer

        # other sppasVideoWriter() for the output videos - if tag options.
        self._tag_video_writer = None
        # sppasXRA() instances for the output XRA files - if xra option enabled.
        self._xra = dict()   # key=xra filename; value=sppasXRA()
        self._xra_tiername = "VideoCoords"

    # -----------------------------------------------------------------------
    # Getters and setters for the options
    # -----------------------------------------------------------------------

    def get_csv_output(self) -> bool:
        """Return True if coordinates will be saved in a CSV file."""
        return self._img_writer.options.get_csv_output()

    # -----------------------------------------------------------------------

    def get_xra_output(self) -> bool:
        """Return True if coordinates will be saved in an XRA file."""
        return self._img_writer.options.get_xra_output()

    # -----------------------------------------------------------------------

    def get_tag_output(self) -> bool:
        """Return True if faces of the images will be surrounded."""
        return self._img_writer.options.get_tag_output()

    # -----------------------------------------------------------------------

    def get_crop_output(self) -> bool:
        """Return True if the option to crop faces is enabled."""
        return self._img_writer.options.get_crop_output()

    # -----------------------------------------------------------------------

    def get_output_width(self) -> int:
        """Return the width of the output image files."""
        return self._img_writer.options.get_width()

    # -----------------------------------------------------------------------

    def get_output_height(self) -> int:
        """Return the height of the output image files."""
        return self._img_writer.options.get_height()

    # -----------------------------------------------------------------------

    def set_options(self, csv: bool | None = None, xra: bool | None = None, tag: bool | None = None,
                    crop: bool | None = None, width: int | None = None, height: int | None = None,
                    folder: bool | None = None) -> None:
        """Set any/some/all of the options.

        An option is not changed if its value is None.

        :param csv: (bool|None) Save the coordinates in a CSV file
        :param xra: (bool|None) Save the coordinates in an XRA file
        :param tag: (bool|None) Surround the coordinates in the images
        :param crop: (bool|None) Create an image for each of the coordinates
        :param width: (int|None) Width of the output images
        :param height: (int|None) Height of the output images
        :param folder: (bool|None) Save the images in a folder

        """
        self._img_writer.set_options(csv=csv, xra=xra, tag=tag, crop=crop, width=width, height=height)
        if folder is not None:
            self._folder = bool(folder)

    # -----------------------------------------------------------------------

    def get_xra_tiername(self) -> str:
        """Return the name of the tier with the coordinates in XRA files."""
        return self._xra_tiername

    # -----------------------------------------------------------------------
    # Write into CSV, VIDEO or IMAGES
    # -----------------------------------------------------------------------

    def get_image_size(self, image: sppasImage) -> tuple:
        """Return the size of the image depending on the image and options.

        :param image: (sppasImage) Image to be resized
        :return: (int, int) Width and height

        """
        return image.get_proportional_size(
            width=self._img_writer.options.get_width(),
            height=self._img_writer.options.get_height()
        )

    # -----------------------------------------------------------------------

    def close(self) -> None:
        """Close all currently used sppasVideoWriter() and write the XRA files.

        It has to be invoked when writing buffers is finished in order to
        release the video writers.

        """
        sppasBufferVideoWriter.close(self)
        if self._tag_video_writer is not None:
            self._tag_video_writer.close()
            self._tag_video_writer = None

        if len(self._xra) > 0:
            for out_xra_name in self._xra:
                logging.info("Writing file {}".format(out_xra_name))
                trs = self._xra[out_xra_name]
                trs.write(out_xra_name)
            # The same writer can be used for another video
            self._xra = dict()

    # -----------------------------------------------------------------------

    def write(self, video_buffer: sppasCoordsVideoBuffer, out_name: str, opt_pattern: str = "") -> list:
        """Save the result into file(s) depending on the options.

        The out_name is a base name, its extension is ignored and replaced by
        the one(s) defined in this class.

        :param video_buffer: (sppasCoordsVideoBuffer) The images and results to write
        :param out_name: (str) The output name for the folder and/or the video
        :param opt_pattern: (str) Optional pattern to add to filename(s)
        :raises: VideoWriteError: The video can't be created
        :return: (list) Newly created file names, without the ones of the images

        """
        new_files = list()

        # Remove any existing extension, and ignore it!
        fn, _ = os.path.splitext(out_name)
        out_name = fn

        # Write results in CSV format
        if self._img_writer.options.csv is True:
            out_csv_name = out_name + opt_pattern + ".csv"
            self.write_csv_coords(video_buffer, out_csv_name)
            new_files.append(out_csv_name)

        # Write results in XRA format
        if self._img_writer.options.xra is True:
            out_xra_name = out_name + opt_pattern + ".xra"
            self.write_xra_coords(video_buffer, out_xra_name)
            new_files.append(out_xra_name)

        # Write results in VIDEO format
        if self.get_video_output() is True or self._img_writer.options.get_tag_output() is True:
            new_video_files = self.write_video(video_buffer, out_name, opt_pattern)
            if len(new_video_files) > 1:
                logging.info("{:d} video files created".format(len(new_video_files)))
            new_files.extend(new_video_files)

        # Write results in IMAGE format
        if self._folder is True:
            new_image_files = self.write_folder(video_buffer, out_name, opt_pattern)
            if len(new_image_files) > 1:
                logging.info("{:d} image files created".format(len(new_image_files)))
            # Too many files are created, they can't be added to the GUI...
            # TODO: Find a solution in the GUI to deal with a huge nb of files
            # then un-comment the next line
            # new_files.extend(new_image_files)

        return new_files

    # -----------------------------------------------------------------------

    def write_csv_coords(self, video_buffer: sppasCoordsVideoBuffer, out_csv_name: str) -> None:
        """Write or append a list of coordinates in a CSV file.

        :param video_buffer: (sppasCoordsVideoBuffer) The images and results to write
        :param out_csv_name: (str) The filename of the CSV file to write

        """
        # Get information about the buffer
        begin_idx, end_idx = video_buffer.get_buffer_range()
        buffer_nb = end_idx // video_buffer.get_buffer_size()

        # Open or re-open the CSV file to append the new results
        mode = "w"
        if os.path.exists(out_csv_name) is True:
            # if it's the first buffer, the file should not exist
            if buffer_nb == 0:
                trash_name = sppasTrash().put_file_into(out_csv_name)
                logging.warning("A file with name {:s} is already existing.\n"
                                "This file is moved into the Trash of SPPAS "
                                "with name: {:s}".format(out_csv_name, trash_name))
            else:
                mode = "a+"

        with open(out_csv_name, mode, encoding="utf-8", newline="") as fd:
            for i in range(video_buffer.__len__()):
                self.write_coords(fd, video_buffer, buffer_nb, i)

    # -----------------------------------------------------------------------

    def write_coords(self, fd: io.TextIOBase, video_buffer: sppasCoordsVideoBuffer, buffer_idx: int, idx: int) -> None:
        """Write the coords into the given stream.

        - frame number, starting from 1
        - the index of the coords, starting from 1, or 0 if no coords
        - timestamp: the middle of the frame
        - confidence, or none if no coords
        - success (0=failed, 1=success)
        - x, y, w, h
        - buffer number, starting from 1
        - index in the buffer, starting from 0

        :param fd: (Stream) File descriptor, String descriptor, stdout, etc
        :param video_buffer: (sppasCoordsVideoBuffer) The images and results to write
        :param buffer_idx: (int) Buffer number
        :param idx: (int) Index of the image in the buffer

        """
        sep = self._img_writer.get_csv_sep()

        # Get the list of coordinates stored for the i-th image
        coords = video_buffer.get_coordinates(idx)
        frame_idx = self._get_frame_index(video_buffer, idx)
        radius = 0.5 / float(self._fps)
        mid_time = (float(frame_idx) / float(self._fps)) + radius

        # Write the coords
        if len(coords) == 0:
            # no coords for the given image
            fd.write("{:d}{:s}".format(frame_idx + 1, sep))
            fd.write("0{:s}".format(sep))
            fd.write("{:.3f}{:s}".format(mid_time, sep))
            fd.write("none{:s}".format(sep))
            fd.write("0{:s}".format(sep))
            fd.write("0{:s}0{:s}0{:s}0{:s}".format(sep, sep, sep, sep))
            fd.write("{:d}{:s}".format(buffer_idx + 1, sep))
            fd.write("{:d}{:s}".format(idx, sep))
            fd.write("\n")

        else:
            # write each coords in a new line
            for j in range(len(coords)):
                fd.write("{:d}{:s}".format(frame_idx + 1, sep))
                fd.write("{:d}{:s}".format(j + 1, sep))
                fd.write("{:.3f}{:s}".format(mid_time, sep))
                fd.write("{:f}{:s}".format(coords[j].get_confidence(), sep))
                fd.write("1{:s}".format(sep))
                fd.write("{:d}{:s}".format(coords[j].x, sep))
                fd.write("{:d}{:s}".format(coords[j].y, sep))
                fd.write("{:d}{:s}".format(coords[j].w, sep))
                fd.write("{:d}{:s}".format(coords[j].h, sep))
                fd.write("{:d}{:s}".format(buffer_idx+1, sep))
                fd.write("{:d}{:s}".format(idx, sep))
                fd.write("\n")

    # -----------------------------------------------------------------------

    @staticmethod
    def _get_frame_index(video_buffer: sppasCoordsVideoBuffer, idx: int) -> int:
        """Return the index in the video of an image of the buffer.

        :param video_buffer: (sppasCoordsVideoBuffer) The images and results to write
        :param idx: (int) Index of the image in the buffer
        :return: (int) Index of the frame in the video

        """
        begin_idx, _ = video_buffer.get_buffer_range()
        return max(0, begin_idx) + idx

    # -----------------------------------------------------------------------

    def write_xra_coords(self, video_buffer: sppasCoordsVideoBuffer, out_xra_name: str) -> None:
        """Append a list of coordinates in an XRA object.

        The file is written when the writer is closed.

        :param video_buffer: (sppasCoordsVideoBuffer) The images and results to write
        :param out_xra_name: (str) The filename of the XRA file to write
        :raises: Exception: Invalid XRA object

        """
        # Get or create the sppasXRA() and its tier
        if out_xra_name not in self._xra:
            # New file: add to our dict of XRA outputs
            m = mimetypes.guess_type(out_xra_name)
            if m[0] is None:
                fn, fe = os.path.splitext(out_xra_name)
                mime_type = "video/" + fe[1:]
            else:
                mime_type = m[0]
            media = sppasMedia(out_xra_name, mime_type=mime_type)
            media.set_meta("fps", str(self._fps))
            media.set_meta("width", str(self._img_writer.get_width()))
            media.set_meta("height", str(self._img_writer.get_height()))
            tier = sppasTier(self._xra_tiername)
            tier.set_media(media)
            trs = sppasXRA("VideoCoordinates")
            trs.append(tier)
            self._xra[out_xra_name] = trs
        else:
            trs = self._xra[out_xra_name]
            tier = trs.find(self._xra_tiername)
            if tier is None:
                raise Exception("Invalid tier in XRA. Can't add coordinates.")

        # Get information about the buffer
        begin_idx, end_idx = video_buffer.get_buffer_range()
        buffer_nb = end_idx // video_buffer.get_buffer_size()
        # For each image in the buffer, add coords as labels of annotations
        for i in range(video_buffer.__len__()):
            self.write_xra_ann(tier, video_buffer, buffer_nb, i)

    # -----------------------------------------------------------------------

    def write_xra_ann(self, tier: sppasTier, video_buffer: sppasCoordsVideoBuffer,
                      buffer_idx: int, idx: int) -> sppasAnnotation:
        """Append the annotation of an image, with a label for each coord.

        :param tier: (sppasTier) The tier to append the annotation
        :param video_buffer: (sppasCoordsVideoBuffer) The images and results to write
        :param buffer_idx: (int) Buffer number
        :param idx: (int) Index of the image in the buffer
        :return: (sppasAnnotation) The created annotation

        """
        labels = list()
        # Get the list of coordinates stored for the i-th image
        coords = video_buffer.get_coordinates(idx)
        frame_idx = self._get_frame_index(video_buffer, idx)
        # append each coord in a list of labels
        for c in coords:
            tag = sppasTag((c.x, c.y, c.w, c.h), tag_type="rect")
            label = sppasLabel(tag, c.get_confidence())
            labels.append(label)
        # create a localization from the frame_idx
        radius = 0.5 / float(self._fps)
        mid_time = (float(frame_idx) / float(self._fps)) + radius
        frame_point = sppasPoint(mid_time, radius)
        # Add the annotation, even if there's no labels:
        # allows a full match between frames and annotations indexes.
        ann = tier.create_annotation(sppasLocation(frame_point), labels)
        ann.set_meta("frame_index", str(frame_idx))
        return ann

    # -----------------------------------------------------------------------

    def write_video(self, video_buffer: sppasCoordsVideoBuffer, out_name: str, pattern: str) -> list:
        """Save the result in video format.

        :param video_buffer: (sppasCoordsVideoBuffer) The images and results to write
        :param out_name: (str) The output name of the video(s), without extension
        :param pattern: (str) Pattern to add to the filename of the video with tags
        :raises: VideoWriteError: The video can't be created
        :return: (list) Newly created video file names

        """
        new_files = list()
        if pattern == "" and self._video is True and self._img_writer.options.tag is True:
            pattern = "-tag"

        iter_images = video_buffer.__iter__()
        for i in range(video_buffer.__len__()):
            image = next(iter_images)

            if self._video is True:
                # Create the sppasVideoWriter() if it wasn't already done.
                # An image is required to properly fix the video size.
                if self._video_writer is None:
                    size_image = self._get_size_image(video_buffer)
                    self._video_writer, fn = self.create_video_writer(out_name, size_image, "")
                    new_files.append(fn)
                # Write the image, as it
                self._video_writer.write(image)

            if self._img_writer.options.tag is True:
                # Get the list of coordinates stored for the i-th image
                coords = video_buffer.get_coordinates(i)

                # Create the sppasVideoWriter() if it wasn't already done.
                # An image is required to properly fix the video size.
                if self._tag_video_writer is None:
                    size_image = self._get_size_image(video_buffer)
                    self._tag_video_writer, fn = self.create_video_writer(out_name, size_image, pattern)
                    new_files.append(fn)

                if image is not None:
                    # Tag&write the image with squares at the coords
                    img = self._img_writer.tag_image(image, coords)
                    self._tag_video_writer.write(img)
                else:
                    self._tag_video_writer.write(image)

        return new_files

    # -----------------------------------------------------------------------

    def write_folder(self, video_buffer: sppasCoordsVideoBuffer, out_name: str, pattern: str = "") -> list:
        """Save the result in image format into a folder.

        :param video_buffer: (sppasCoordsVideoBuffer) The images and results to write
        :param out_name: (str) The folder name of the output image files
        :param pattern: (str) Pattern to add to a cropped image filename
        :return: (list) Newly created image file names

        """
        new_files = list()
        # Create the directory with all results
        if os.path.exists(out_name) is False:
            os.mkdir(out_name)

        # Create a folder to save results of this buffer
        begin_idx, end_idx = video_buffer.get_buffer_range()
        folder = os.path.join(out_name, "{:06d}".format(begin_idx))
        if os.path.exists(folder) is True:
            shutil.rmtree(folder)
        os.mkdir(folder)

        iter_images = video_buffer.__iter__()
        for i in range(video_buffer.__len__()):
            image = next(iter_images)
            if image is None:
                logging.warning("No image to write at index {:d}.".format(begin_idx + i))
                continue
            img_name = self._image_name(begin_idx + i)

            nf = self._tag_and_crop(video_buffer, image, i, img_name, folder, pattern)
            new_files.extend(nf)

        return new_files

    # -----------------------------------------------------------------------

    def _tag_and_crop(self, video_buffer: sppasCoordsVideoBuffer, image: sppasImage, idx: int,
                      img_name: str, folder: str, pattern: str) -> list:
        """Write an image with its tags, and an image for each coord.

        :param video_buffer: (sppasCoordsVideoBuffer) The images and results to write
        :param image: (sppasImage) The image to write
        :param idx: (int) Index of the image in the buffer
        :param img_name: (str) Name of the image, without extension
        :param folder: (str) Folder of the created files
        :param pattern: (str) Pattern to add to a cropped image filename
        :return: (list) Newly created image file names

        """
        new_files = list()
        # Get the list of coordinates stored for the i-th image
        coords = video_buffer.get_coordinates(idx)

        # Tag and write the image
        if self._img_writer.options.tag is True:
            # Tag&Save the image
            img = self._img_writer.tag_image(image, coords)
            out_iname = os.path.join(folder, img_name + self._image_ext)
            img.write(out_iname)
            new_files.append(out_iname)

        # Crop the image and write cropped parts
        if self._img_writer.options.crop is True:
            # Browse through the coords to crop the image
            for j, c in enumerate(coords):
                # Create the image filename
                iname = img_name + "_" + str(j) + pattern + self._image_ext
                out_iname = os.path.join(folder, iname)

                # Crop the given image to the coordinates and
                # resize only if the option width or height is enabled
                img = self._img_writer.crop_and_size_image(image, coords[j])

                # Add the image to the folder
                img.write(out_iname)
                new_files.append(out_iname)

        return new_files
