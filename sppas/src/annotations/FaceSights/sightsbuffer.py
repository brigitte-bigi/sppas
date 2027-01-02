# -*- coding : UTF-8 -*-
"""
:filename: sppas.src.annotations.FaceSights.sightsbuffer.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Video buffer to manage the 68 sights on faces of a video.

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

from sppas.core.coreutils import sppasTypeError
from sppas.src.videodata import sppasCoordsVideoBuffer
from sppas.src.imgdata import sppasCoords

from sppas.src.imgdata.sights import sppasSights

# ---------------------------------------------------------------------------


class sppasKidsSightsVideoBuffer(sppasCoordsVideoBuffer):
    """A video buffer with lists of coordinates, identifiers and sights.

    """

    def __init__(self,
                 video: str | None = None,
                 size: int = -1) -> None:
        """Create a new instance.

        :param video: (str) The video filename
        :param size: (int) Number of images of the buffer or -1 for auto

        """
        super(sppasKidsSightsVideoBuffer, self).__init__(video, size=size)

        # The list of list of sppasSights instances() and face identifiers
        # By default, the identifier is the face number
        self.__sights = list()
        self.__ids = list()
        self.__init_sights()

    # -----------------------------------------------------------------------

    def __init_sights(self) -> None:
        # The list of list of identifiers
        """Create an empty list of ids and of sights for each image of the buffer."""
        self.__ids = list()
        # The list of list of sights
        self.__sights = list()
        for i in range(self.get_buffer_size()):
            self.__sights.append(list())
            self.__ids.append(list())

    # -----------------------------------------------------------------------

    def reset(self) -> None:
        """Override. Reset all the info related to the buffer content."""
        sppasCoordsVideoBuffer.reset(self)
        self.__init_sights()

    # -----------------------------------------------------------------------

    def next(self) -> bool:
        """Override. Fill in the buffer with the next images & reset sights.

        :return: (bool) False if the end of the video is reached

        """
        ret = sppasCoordsVideoBuffer.next(self)
        self.__init_sights()
        return ret

    # -----------------------------------------------------------------------

    def get_ids(self, buffer_index: int | None = None) -> list:
        """Return the identifiers of all faces of a given image.

        :param buffer_index: (int|None) Index of the image in the buffer, or None for all the images
        :return: (list) Identifiers of the image, or a list of identifiers for each image

        """
        if buffer_index is not None:
            buffer_index = self.check_buffer_index(buffer_index)
            return self.__ids[buffer_index]
        else:
            return self.__ids

    # -----------------------------------------------------------------------

    def get_sights(self, buffer_index: int | None = None) -> list:
        """Return the sights of all faces of a given image.

        :param buffer_index: (int|None) Index of the image in the buffer, or None for all the images
        :return: (list) Sights of the image, or a list of sights for each image. None if a face has no sights.

        """
        if buffer_index is not None:
            buffer_index = self.check_buffer_index(buffer_index)
            return self.__sights[buffer_index]
        else:
            if len(self.__sights) != self.__len__():
                raise ValueError("sppasSights were not properly associated to images of the buffer")
            return self.__sights

    # -----------------------------------------------------------------------

    def set_ids(self, buffer_index: int, ids: list | tuple) -> None:
        """Set the face identifiers of a given image index.

        The number of identifiers must match the number of faces.

        :param buffer_index: (int) Index of the image in the buffer
        :param ids: (list|tuple) A list of face identifiers
        :raises: ValueError: The number of identifiers is not the one of the faces
        :raises: sppasTypeError: The identifiers are not in a list nor a tuple

        """
        coords_i = self.get_coordinates(buffer_index)
        if isinstance(ids, (list, tuple)) is True:
            if len(coords_i) != len(ids):
                raise ValueError("Expected {:d} identifiers. Got {:d} instead."
                                 "".format(len(coords_i), len(ids)))
            self.__ids[buffer_index] = ids

        else:
            raise sppasTypeError(type(ids), "(list, tuple)")

    # -----------------------------------------------------------------------

    def set_sights(self, buffer_index: int, sights: list | tuple) -> None:
        """Set the sights to a given image index.

        The number of sights must match the number of faces.

        :param buffer_index: (int) Index of the image in the buffer
        :param sights: (list|tuple) A sppasSights or None for each face
        :raises: ValueError: The number of sights is not the one of the faces
        :raises: sppasTypeError: The sights are not in a list nor a tuple, or one is not a sppasSights

        """
        coords_i = self.get_coordinates(buffer_index)

        if isinstance(sights, (list, tuple)) is True:
            if len(coords_i) != len(sights):
                raise ValueError("Expected {:d} sights. Got {:d} instead."
                                 "".format(len(coords_i), len(sights)))
            # Check if all sights items are correct
            checked = list()
            for c in sights:
                if c is None:
                    c = sppasSights()
                else:
                    if isinstance(c, sppasSights) is False:
                        raise sppasTypeError(c, "sppasSights")
                checked.append(c)

            # Set sights and identifiers
            self.__sights[buffer_index] = checked

        else:
            raise sppasTypeError(type(sights), "(list, tuple)")

    # -----------------------------------------------------------------------

    def get_sight(self, buffer_index: int, face_index: int) -> sppasSights | None:
        """Return the sights of a face of a given image.

        :param buffer_index: (int) Index of the image in the buffer
        :param face_index: (int) Index of the face
        :raises: ValueError: Invalid index of the face
        :return: (sppasSights|None) None if the face has no sights

        """
        buffer_index = self.check_buffer_index(buffer_index)
        if 0 <= face_index < len(self.__sights[buffer_index]):
            return self.__sights[buffer_index][face_index]

        raise ValueError("Invalid face index value.")

    # -----------------------------------------------------------------------

    def get_id(self, buffer_index: int, face_index: int) -> str:
        """Return the identifier of a face of a given image.

        :param buffer_index: (int) Index of the image in the buffer
        :param face_index: (int) Index of the face
        :raises: ValueError: Invalid index of the face
        :return: (str)

        """
        buffer_index = self.check_buffer_index(buffer_index)
        if 0 <= face_index < len(self.__ids[buffer_index]):
            return self.__ids[buffer_index][face_index]

        raise ValueError("Invalid face index value.")

    # -----------------------------------------------------------------------

    def set_sight(self, buffer_index: int, face_index: int, sight: sppasSights) -> None:
        """Set the sights to a face of a given image index.

        :param buffer_index: (int) Index of the image in the buffer
        :param face_index: (int) Index of the face
        :param sight: (sppasSights) the given sight object
        :raises: ValueError: Invalid index of the face
        :raises: sppasTypeError: The sight is not a sppasSights

        """
        buffer_index = self.check_buffer_index(buffer_index)

        if isinstance(sight, sppasSights):
            if face_index < len(self.__sights[buffer_index]):
                self.__sights[buffer_index][face_index] = sight
            else:
                raise ValueError("face index error")
        else:
            raise sppasTypeError(sight, "sppasSights")

    # -----------------------------------------------------------------------

    def set_id(self, buffer_index: int, coords_index: int, identifier: str) -> None:
        """Set the id to coordinate of a given image index.

        :param buffer_index: (int) Index of the image in the buffer
        :param coords_index: (int) Index of the coordinates for this id
        :param identifier: (str) Identifier of the face
        :raises: ValueError: Invalid index of the coordinates

        """
        buffer_index = self.check_buffer_index(buffer_index)
        if coords_index < len(self.__ids[buffer_index]):
            self.__ids[buffer_index][coords_index] = identifier
        else:
            raise ValueError("Face index error {}".format(coords_index))

    # -----------------------------------------------------------------------

    def set_coordinates(self, buffer_index: int, coords: list) -> None:
        """Set the coordinates to a given image index.

        Override to invalidate the corresponding sights and identifiers.

        :param buffer_index: (int) Index of the image in the buffer
        :param coords: (list of sppasCoords) Set the list of coords

        """
        sppasCoordsVideoBuffer.set_coordinates(self, buffer_index, coords)
        self.__sights[buffer_index] = [None for i in range(len(coords))]
        self.__ids[buffer_index] = [str(i+1) for i in range(len(coords))]

    # -----------------------------------------------------------------------

    def append_coordinate(self, buffer_index: int, coord: sppasCoords) -> int:
        """Override. Append the coordinates to a given image index.

        :param buffer_index: (int) Index of the image in the buffer
        :param coord: (sppasCoords) Append the given coord
        :return: (int) Index of the new coordinate

        """
        sppasCoordsVideoBuffer.append_coordinate(self, buffer_index, coord)
        self.__sights[buffer_index].append(None)
        self.__ids[buffer_index].append(str(len(self.__sights)))
        return len(self.__sights[buffer_index])-1

    # -----------------------------------------------------------------------

    def remove_coordinate(self, buffer_index: int, coord: sppasCoords) -> None:
        """Remove the coordinates to a given image index.

        Override to remove the sights and the identifier too.

        :param buffer_index: (int) Index of the image in the buffer
        :param coord: (sppasCoords) Remove the given coord

        """
        face_idx = self.index_coordinate(buffer_index, coord)
        sppasCoordsVideoBuffer.pop_coordinate(self, buffer_index, face_idx)
        self.__sights[buffer_index].pop(face_idx)
        self.__ids[buffer_index].pop(face_idx)

    # -----------------------------------------------------------------------

    def pop_coordinate(self, buffer_index: int, coord_index: int) -> None:
        """Remove the coordinates to a given image index.

        Override to pop the sights and the identifier too.

        :param buffer_index: (int) Index of the image in the buffer
        :param coord_index: (int) Index of the coord to remove

        """
        buffer_index = self.check_buffer_index(buffer_index)
        sppasCoordsVideoBuffer.pop_coordinate(self, buffer_index, coord_index)
        self.__sights[buffer_index].pop(coord_index)
        self.__ids[buffer_index].pop(coord_index)

    # -----------------------------------------------------------------------

    def get_id_coordinate(self, buffer_index: int, identifier: str) -> sppasCoords | None:
        """Return the coordinate of a given identifier in a given image.

        :param buffer_index: (int) Index of the image in the buffer
        :param identifier: (str) Identifier to search
        :return: (sppasCoords|None) None if the identifier is not in the image

        """
        buffer_index = self.check_buffer_index(buffer_index)
        if identifier in self.__ids[buffer_index]:
            coord_idx = self.__ids[buffer_index].index(identifier)
            return self.get_coordinate(buffer_index, coord_idx)

        return None

    # -----------------------------------------------------------------------

    def get_id_sight(self, buffer_index: int, identifier: str) -> sppasSights | None:
        """Return the sights of a given identifier in a given image.

        :param buffer_index: (int) Index of the image in the buffer
        :param identifier: (str) Identifier to search
        :return: (sppasSights|None) None if the identifier is not in the image or has no sights

        """
        buffer_index = self.check_buffer_index(buffer_index)
        if identifier in self.__ids[buffer_index]:
            coord_idx = self.__ids[buffer_index].index(identifier)
            return self.get_sight(buffer_index, coord_idx)

        return None
