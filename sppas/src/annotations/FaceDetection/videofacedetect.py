# -*- coding : UTF-8 -*-
"""
:filename: sppas.src.annotations.FaceDetection.videofacedetect.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Automatic detection of faces in a video.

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
import logging

from sppas.core.coreutils import sppasError
from sppas.src.videodata import sppasCoordsVideoBuffer
from sppas.src.videodata import sppasCoordsVideoWriter

from .imgfacedetect import ImageFaceDetection

# ---------------------------------------------------------------------------


class VideoFaceDetection(object):
    """Search for faces on all images of a video.

    """

    def __init__(self, face_detection: ImageFaceDetection) -> None:
        """Create a new instance.

        :param face_detection: (ImageFaceDetection) The face detection system of an image
        :raises: sppasError: The parameter is not an ImageFaceDetection

        """
        # The face detection system
        if isinstance(face_detection, ImageFaceDetection) is False:
            raise sppasError("A face detection system was expected.")

        self._video_buffer = sppasCoordsVideoBuffer()

        # Configure the face detection system
        self.__fd = face_detection
        self.__confidence = face_detection.get_min_score()
        self.__nbest = 0
        self.__portrait = True

    # -----------------------------------------------------------------------

    def get_filter_confidence(self) -> float:
        """Return the min score of the faces to detect.

        :return: (float)

        """
        return self.__confidence

    # -----------------------------------------------------------------------

    def set_filter_confidence(self, value: float = 0.2) -> None:
        """Force to detect only the faces with a confidence score > value.

        It means that any detected face with a score lesser than the given
        one will be ignored. The score of detected faces are supposed to
        range between 0. and 1.

        :param value: (float) Value ranging [0., 1.]

        """
        self.__confidence = value

    # -----------------------------------------------------------------------

    def get_filter_best(self) -> int:
        """Return the max number of faces to detect.

        :return: (int) 0 or -1 if it is not forced

        """
        return self.__nbest

    # -----------------------------------------------------------------------

    def set_filter_best(self, value: int = -1) -> None:
        """Force to detect at max the given number of faces.

        :param value: (int) Number of faces to detect, 0 or -1 to not force.

        """
        value = int(value)
        self.__nbest = value

    # -----------------------------------------------------------------------

    def set_portrait(self, value: bool = True) -> None:
        """Consider the portrait instead of the face.

        :param value: (bool) True for the portrait, False for the face

        """
        self.__portrait = bool(value)

    # -----------------------------------------------------------------------
    # Automatic detection of the faces in a video
    # -----------------------------------------------------------------------

    def video_face_detect(self, video: str, video_writer: sppasCoordsVideoWriter | None = None,
                          output: str | None = None) -> list:
        """Browse the video, detect faces and write results.

        :param video: (str) Video filename
        :param video_writer: (sppasCoordsVideoWriter|None) The writer of the results
        :param output: (str|None) The output name for the folder and/or the video
        :raises: sppasError: No detection model.
        :return: (list) Names of the created files or, without output, the list of coordinates of each image

        """
        try:
            # Open the video stream
            self._video_buffer.open(video)
            self._video_buffer.seek_buffer(0)
            if video_writer is not None:
                video_writer.set_fps(self._video_buffer.get_framerate())

            return self.__detect_all_buffers(video_writer, output)
        finally:
            # Release the video stream, even if the detection failed: another
            # video can be opened
            self._video_buffer.close()
            self._video_buffer.reset()

    # -----------------------------------------------------------------------

    def __detect_all_buffers(self, video_writer: sppasCoordsVideoWriter | None, output: str | None) -> list:
        """Detect faces and write results of all the buffers of the video.

        :param video_writer: (sppasCoordsVideoWriter|None)
        :param output: (str|None) The output name for the folder and/or the video
        :return: (list) File names or the coordinates of faces on all images

        """
        # Browse the video using the buffer of images
        result = list()
        read_next = True
        nb = 0
        while read_next is True:
            # Fill-in the buffer with 'size'-images of the video
            read_next = self._video_buffer.next()
            if len(self._video_buffer) == 0:
                break
            nb += 1
            logging.info("Video face detection on buffer number {:d}".format(nb))

            # Face detection on the current set of images
            self.detect_buffer()

            # Save the current results: file names or list of face coordinates
            if output is not None and video_writer is not None:
                new_files = video_writer.write(self._video_buffer, output)
                result.extend(new_files)
            else:
                for i in range(len(self._video_buffer)):
                    faces = self._video_buffer.get_coordinates(i)
                    result.append(faces)

        return result

    # -----------------------------------------------------------------------
    # Work on a buffer...
    # -----------------------------------------------------------------------

    def detect_buffer(self) -> int:
        """Search for faces in the currently loaded buffer of the video.

        Determine the coordinates of all the detected faces of all images.
        They are ranked from the highest score to the lowest one.

        :raises: sppasError: No model was loaded.
        :return: (int) Number of images

        """
        # The detection system isn't ready
        if self.__fd.get_nb_recognizers() == 0:
            raise sppasError("A face detector must be initialized first.")

        # No buffer is in-use.
        logging.debug(" ... Detect faces on a buffer with {:d} images."
                      "".format(len(self._video_buffer)))
        if len(self._video_buffer) == 0:
            logging.warning("Nothing to detect: no images in the buffer.")
            return 0

        # Find the coordinates of faces in each image.
        for i, image in enumerate(self._video_buffer):
            if image is None:
                continue

            # Perform face detection to detect all faces in the current image
            self.__fd.detect(image)

            # Apply filters to keep the better ones
            if self.__nbest > 0:
                self.__fd.filter_best(self.__nbest)
            self.__fd.filter_confidence(self.__confidence)

            # Resize the detected face to the portrait
            if self.__portrait is True:
                self.__fd.to_portrait(image)

            # Save results into the list of coordinates of such image
            coords = [c.copy() for c in self.__fd]
            self._video_buffer.set_coordinates(i, coords)
            self.__fd.invalidate()

        return len(self._video_buffer)
