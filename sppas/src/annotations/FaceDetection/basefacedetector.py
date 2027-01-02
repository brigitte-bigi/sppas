# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.FaceDetection.basefacedetector.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Base class of the detectors dedicated to the faces.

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

from sppas.src.imgdata import sppasCoords
from sppas.src.imgdata import sppasImage
from sppas.src.imgdata import BaseObjectsDetector

# ---------------------------------------------------------------------------


class BaseFaceDetector(BaseObjectsDetector):
    """Base class of the detectors which are dedicated to the faces.

    The box of a detected face can go past the borders of the image. This
    class allows to keep only its part which is inside the image, and to
    ignore the faces which are too small.

    """

    def __init__(self) -> None:
        """Create a new BaseFaceDetector instance."""
        super(BaseFaceDetector, self).__init__()

    # -----------------------------------------------------------------------

    def _append_faces(self, faces: list, image: sppasImage) -> None:
        """Append the detected faces into the list of coordinates.

        A face is ignored if its width or its height is smaller than the
        minimum ratio of the ones of the image.

        :param faces: (list of sppasCoords) Unsigned or not
        :param image: (sppasImage) The image in which the faces are detected

        """
        width, height = image.size()
        min_w = int(float(width) * self.get_min_ratio())
        min_h = int(float(height) * self.get_min_ratio())

        for face in faces:
            # The part of the face which is inside the image
            x = max(0, face.x)
            y = max(0, face.y)
            w = min(width, face.x + face.w) - x
            h = min(height, face.y + face.h) - y

            if w > min_w and h > min_h:
                self._coords.append(sppasCoords(x, y, w, h, face.get_confidence()))
