# -*- coding : UTF-8 -*-
"""
:filename: sppas.src.annotations.HandPose.videohandpose.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Automatic detection of the sights of hands/body of a video.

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
from sppas.src.videodata import sppasSightsVideoBuffer

from ..annotationsexc import EmptyOutputError

from .mphanddetect import MediaPipeHandPoseDetector
from .videosightswriter import sppasSightsVideoWriter

# ---------------------------------------------------------------------------


class HandPoseMode(object):
    """All detection mode of Hand&Pose detection.

    :example:

        >>>with HandPoseMode() as s:
        >>>    print(s.BOTH)

    This class is a solution to mimic an 'Enum' but is compatible with both
    Python 2.7 and Python 3+.

    """

    def __init__(self) -> None:
        """Create the dictionary."""
        self.__dict__ = dict(
            POSE=1,
            HAND=2,
            BOTH=3
        )

    # -----------------------------------------------------------------------

    def __contains__(self, item: int) -> bool:
        """Return True if the given value is a mode.

        :param item: (int)
        :return: (bool)

        """
        return item in self.__dict__.values()

    # -----------------------------------------------------------------------

    def __enter__(self) -> HandPoseMode:
        """Return the instance, to be used with the statement "with"."""
        return self

    # -----------------------------------------------------------------------

    def __exit__(self, exc_type: type | None, exc_value: BaseException | None, traceback) -> None:
        """Do nothing."""
        pass

# ---------------------------------------------------------------------------


class VideoHandPoseDetector(object):
    """Estimate the hand&pose sights of a video.

    Three detection modes are available:

        1. Pose only. Detect the 33 sights of the body of a human. Each hand
        is represented by 4 sights.

        2. Hands only. Detect the 21 sights of all hands.

        3. Detect pose first then detect the 2 hands in the ROIs defined by
        the result of the pose detection. If no hand is detected, it has the
        4 sights of the pose detection result, but if a hand is detected, it
        has the 21 expected sights. This solution ensure there will be 2 and
        only 2 detected hands in each image of the video: the right one and
        the left one. The saved results are **hand sights** only.

    """

    def __init__(self, img_hands: MediaPipeHandPoseDetector) -> None:
        """Create a new instance.

        :param img_hands: (MediaPipeHandPoseDetector) Image detection system
        :raises: sppasError: The parameter is not a MediaPipeHandPoseDetector

        """
        # The hand's detection system
        if isinstance(img_hands, MediaPipeHandPoseDetector) is False:
            raise sppasError("A hands detection system was expected.")

        self._video_buffer = sppasSightsVideoBuffer()
        self.__hdi = img_hands
        self.__all_hands = list()
        self.__mode = HandPoseMode().BOTH

    # -----------------------------------------------------------------------

    def get_mode(self) -> int:
        """Return the detection mode: hands only, pose only or hand&pose.

        :return: (int) One of HandPoseMode()

        """
        return self.__mode

    # -----------------------------------------------------------------------

    def set_mode(self, value: int) -> None:
        """Set the detection mode.

        :param value: (int) One of HandPoseMode(): POSE, HAND or BOTH
        :raises: ValueError: The value is not a mode

        """
        value = int(value)
        with HandPoseMode() as m:
            if value not in m:
                raise ValueError("Expected a mode.")
        self.__mode = value

    # -----------------------------------------------------------------------
    # Automatic detection of the face sights in a video
    # -----------------------------------------------------------------------

    def video_hand_sights(self, video: str, video_writer: sppasSightsVideoWriter | None = None,
                          output: str | None = None) -> list:
        """Browse the video, detect hands then detect sights and write results.

        :param video: (str) Video filename
        :param video_writer: (sppasSightsVideoWriter|None) The writer of the results
        :param output: (str|None) The output name for the folder and/or the video
        :raises: EmptyOutputError: No hands to save in the output files
        :return: (list) Names of the created files or, without output, a list \
        for each image with the sights of each hand

        """
        try:
            return self.__detect_video(video, video_writer, output)
        finally:
            # Release the video stream, even if the detection failed:
            # another video can be opened
            self._video_buffer.close()
            self._video_buffer.reset()

    # -----------------------------------------------------------------------

    def __detect_video(self, video: str, video_writer: sppasSightsVideoWriter | None, output: str | None) -> list:
        """Open the video, detect hands and write results.

        :param video: (str) Video filename
        :param video_writer: (sppasSightsVideoWriter|None)
        :param output: (str|None) The output name for the folder and/or the video
        :raises: EmptyOutputError: No hands to save in the output files
        :return: (list) See video_hand_sights()

        """
        # Open the video stream
        self._video_buffer.open(video)
        self._video_buffer.seek_buffer(0)
        if video_writer is not None:
            video_writer.set_fps(self._video_buffer.get_framerate())

        # Browse the video using the buffer of images
        self.__all_hands = list()
        result_files = list()
        read_next = True
        nb = 0
        i = 0
        # Nothing is written as long as no hands are found
        has_hands = output is None or video_writer is None
        # Number of buffers without hands, at the beginning of the video
        nb_empty = 0

        while read_next is True:
            # fill-in the buffer with 'size'-images of the video
            logging.info("Read buffer number {:d}".format(nb+1))
            read_next = self._video_buffer.next()

            # Detect hand sights on all the images of the current buffer
            if nb >= nb_empty:
                self._detect_buffer()

            if has_hands is False:
                has_hands = self.__buffer_has_hands()
                if has_hands is False:
                    nb += 1
                    continue
                if nb > 0:
                    # The hands are found: browse the video again, from its beginning
                    nb_empty = nb
                    self._video_buffer.seek_buffer(0)
                    read_next = True
                    nb = 0
                    continue

            # save the current results: file names
            if output is not None and video_writer is not None:
                # The same files are written for each buffer
                for filename in video_writer.write(self._video_buffer, output):
                    if filename not in result_files:
                        result_files.append(filename)

            nb += 1
            i += len(self._video_buffer)

        if has_hands is False:
            raise EmptyOutputError

        if output is not None and video_writer is not None:
            return result_files

        return self.__all_hands

    # -----------------------------------------------------------------------

    def __buffer_has_hands(self) -> bool:
        """Return True if the sights of at least one hand are in the buffer.

        :return: (bool)

        """
        for i in range(len(self._video_buffer)):
            if len(self._video_buffer.get_sights(i)) > 0:
                return True
        return False

    # -----------------------------------------------------------------------

    def _detect_buffer(self) -> None:
        """Determine the sights of all the detected hands of all images.

        :raises: sppasError: No model is loaded

        """
        # No buffer is in-use.
        if len(self._video_buffer) == 0:
            logging.warning("Nothing to detect: no images in the buffer.")
            return

        # Find the sights of all hands in each image.
        for i, image in enumerate(self._video_buffer):
            if image is None:
                # No hands in this image, but it has its index in the result
                self.__all_hands.append(list())
                continue
            # Detect hands only, pose only, both.
            with HandPoseMode() as m:
                if self.__mode == m.HAND:
                    self.__hdi.detect_hands(image)
                elif self.__mode == m.POSE:
                    self.__hdi.detect_pose(image)
                else:
                    self.__hdi.detect(image)

                # The sights are the ones of the body, or the ones of each hand
                hands = [hand for hand in self.__hdi]
                if self.__mode == m.POSE:
                    hands = list()
                    pose = self.__hdi.get_pose_sights()
                    if pose is not None:
                        hands.append(pose)

            # Fill-in the buffer of the current image with the detection
            for hand in hands:
                # Save results into the list of sights of such image
                self._video_buffer.append_sight(i, hand)
            self.__all_hands.append(hands)
