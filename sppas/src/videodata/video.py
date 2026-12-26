# -*- coding : UTF-8 -*-
"""
:filename: sppas.src.videodata.video.py
:author:   Florian Hocquet, Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Management of video files with opencv: reader and writer.

.. _This file is part of SPPAS: <https://sppas.org/>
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

sppasVideoReader and sppasVideoWriter are abstract classes to manipulate
the opencv cv2.VideoCapture and cv2.VideoWriter.

"""

from __future__ import annotations

import logging
import numpy as np
import cv2

from sppas.core.coreutils import NegativeValueError
from sppas.core.coreutils import IntervalRangeException
from sppas.core.coreutils import RangeBoundsException
from sppas.core.coreutils import sppasKeyError
from sppas.src.utils.datatype import bidict
from sppas.src.imgdata import sppasImage

from .videodataexc import VideoOpenError
from .videodataexc import VideoBrowseError
from .videodataexc import VideoWriteError
from .videodataexc import VideoLockError

# ---------------------------------------------------------------------------


class sppasVideoReader(object):
    """Class to wrap a VideoCapture with OpenCV.

    This class is embedding a VideoCapture() object and define some
    getters and setters to manage such video easily.
    It was tested only to open/read videos from files, not to capture a
    video stream from a camera, etc.

    :Example:

    >>> # Create the instance and open the video
    >>> vid = sppasVideoReader()
    >>> vid.open("my_video_file.xxx")

    >>> # Read one frame from the current position
    >>> image = vid.read()

    >>> # Set the current position
    >>> vid.seek(frame_pos)
    >>> # Get the current position
    >>> vid.tell()

    >>> # Release the video stream
    >>> vid.close()

    """

    def __init__(self):
        """Create a sppasVideoReader."""
        self.__video = cv2.VideoCapture()
        self.__lock = False

        # Options to modify the read image from the video
        self.__rotate = 0.     # Rotation angle
        self.__gray = False    # Turn into grayscale
        self.__alpha = False   # Add/Remove the alpha channel
        self.__rgb = False     # Turn BGR into RGB (not compatible with gray)

    # -----------------------------------------------------------------------
    # Manage options
    # -----------------------------------------------------------------------

    def set_rotate(self, angle: float = 0.) -> None:
        """Force to rotate the read image of given angle.

        :param angle: (float) Value in range [-360,360]
        :raises: IntervalRangeException: Invalid angle

        """
        angle = float(angle)
        if int(angle) == 360 or int(angle) == -360:
            self.__rotate = 0
        elif -360 < int(angle) < 360:
            self.__rotate = angle
        else:
            raise IntervalRangeException(angle, -360, 360)

    # -----------------------------------------------------------------------

    def get_rotate(self) -> float:
        """Return the angle to rotate read images."""
        return self.__rotate

    # -----------------------------------------------------------------------

    def set_gray(self, value: bool = False) -> None:
        """Turn the read image into gray color.

        :param value: (bool) make the image gray

        """
        value = bool(value)
        self.__gray = value

    # -----------------------------------------------------------------------

    def get_gray(self) -> bool:
        """Return True if read images should be turned gray."""
        return self.__gray

    # -----------------------------------------------------------------------

    def set_rgb(self, value: bool = False) -> None:
        """Turn the read image into RGB instead of BGR.

        :param value: (bool) make the image RGB

        """
        value = bool(value)
        self.__rgb = value

    # -----------------------------------------------------------------------

    def get_rgb(self) -> bool:
        """Return True if read images should be turned into RGB."""
        return self.__rgb

    # -----------------------------------------------------------------------

    def set_alpha(self, value: bool = False) -> None:
        """Add or remove alpha channel of the read image.

        :param value: (bool) force to add alpha or to remove it

        """
        value = bool(value)
        self.__alpha = value

    # -----------------------------------------------------------------------

    def get_alpha(self) -> bool:
        """Return True if read images should contain alpha channel."""
        return self.__alpha

    # -----------------------------------------------------------------------
    # Manage video stream
    # -----------------------------------------------------------------------

    def open(self, video: str) -> None:
        """Initialize a VideoCapture.

        The rotation angle is overridden: it is 0 if OpenCV already applies the
        orientation of the video file's metadata to the images, or it is the
        angle of these metadata (applicable for FFmpeg back-end only).

        :param video: (str) The video to browse: name of video file, image sequence, url
        or video stream, GStreamer pipeline, IP camera
        :raises: VideoLockError: A video is already opened
        :raises: VideoOpenError: The video can't be opened
        :raises: VideoBrowseError: The images of the video can't be browsed

        """
        if self.__lock is True:
            logging.error("The video can't be opened because another video "
                          "stream is already opened.")
            raise VideoLockError

        # Create an OpenCV VideoCapture object and open the video
        self.__video = self.__open_video(video)

        # Test the video under this platform...
        success = True
        test_pos = self.get_nframes() - 10
        logging.debug(" ... Video opened successfully. Test to browse into the {} frames."
                      "".format(self.get_nframes()))
        if test_pos > 0:
            success = self.__video.set(cv2.CAP_PROP_POS_FRAMES, test_pos)
            if success is True:
                real_pos = int(self.__video.get(cv2.CAP_PROP_POS_FRAMES))
                if real_pos != test_pos:
                    logging.warning("Video failed in setting pos: {} != {}"
                                    "".format(real_pos, test_pos))
                    # success = False
        if success is False:
            self.close()
            raise VideoBrowseError(video)

        # Set the beginning of the video to the frame 0
        self.__video.set(cv2.CAP_PROP_POS_FRAMES, 0)

    # -----------------------------------------------------------------------

    def __open_video(self, device: str) -> cv2.VideoCapture:
        """Return a VideoCapture object or raise an Exception.

        :param device: (str) The video to browse
        :raises: VideoOpenError: The video can't be opened
        :return: (cv2.VideoCapture)

        """
        message = ""
        self.__lock = False

        try:
            # Priority is given to Ffmpeg backends because it is able
            # to read more metadata, including rotate.
            video = cv2.VideoCapture(device, cv2.CAP_FFMPEG)
            if video.get(cv2.CAP_PROP_ORIENTATION_AUTO) > 0.:
                # The images are already rotated by OpenCV
                self.__rotate = 0.
            else:
                self.__rotate = video.get(cv2.CAP_PROP_ORIENTATION_META)
        except:
            try:
                self.__rotate = 0.
                video = cv2.VideoCapture(device, cv2.CAP_ANY)
            except Exception as e:
                video = cv2.VideoCapture()
                message = str(e)

        if video.isOpened() is True:
            self.__lock = True
            return video

        logging.error("Video {} can't be opened. CV2 library message: {}"
                      "".format(device, message))
        raise VideoOpenError(device)

    # -----------------------------------------------------------------------

    def is_opened(self) -> bool:
        """Return True if a video is already opened and ready to read."""
        return self.__lock

    # -----------------------------------------------------------------------

    def close(self) -> None:
        """Release the flow taken by the reading of the video."""
        self.__video.release()
        self.__lock = False

    # -----------------------------------------------------------------------

    def read_frame(self, process_image: bool = True) -> sppasImage | None:
        """Read a frame of the video.

        :param process_image: (bool) Apply the options to the image
        :return: (sppasImage|None) None if there is no image to read

        """
        if self.__lock is False:
            return None
        success, img = self.__video.read()
        if img is None or success is False:
            return None

        if process_image is False:
            return sppasImage(input_array=img)

        return self._preprocess_image_options(img)

    # -----------------------------------------------------------------------

    def read(self, from_pos: int = -1, to_pos: int = -1, process_image: bool = True) -> sppasImage | list | None:
        """Browse a sequence of a video.

        If both from_pos and to_pos are -1, only one frame is read.

        :param from_pos: (int) frameID value to start reading. -1 means the current position.
        :param to_pos: (int) frameID value to stop reading. -1 means the last frame of the video.
        :param process_image: (bool) Apply the options to the images
        :raises: NegativeValueError: Invalid frameID
        :raises: IntervalRangeException: Invalid frameID
        :raises: RangeBoundsException: The start is not before the end
        :return: (sppasImage|list of sppasImage|None) An image if only one was read, None if no one

        """
        if self.__lock is False:
            return None

        if from_pos == -1 and to_pos == -1:
            return self.read_frame(process_image)

        # Fix the position to stop reading the video
        if to_pos == -1:
            to_pos = self.get_nframes()
        else:
            to_pos = self.check_frame(to_pos)

        # Fix the position to start reading the video
        if from_pos == -1:
            from_pos = self.tell()
        else:
            from_pos = self.check_frame(from_pos)

        if from_pos >= to_pos:
            raise RangeBoundsException(from_pos, to_pos)

        # Create the list to store the images
        images = list()

        # Set the position to start reading the frames
        self.seek(from_pos)

        # Read as many frames as expected or as possible
        for i in range(to_pos-from_pos):
            frame = self.read_frame(process_image)
            if frame is None:
                break
            images.append(frame)

        if len(images) == 0:
            return None
        if len(images) == 1:
            return images[0]
        return images

    # -----------------------------------------------------------------------

    def tell(self) -> int:
        """Return the index of the current frame position."""
        if self.__lock is False:
            return 0

        return int(self.__video.get(cv2.CAP_PROP_POS_FRAMES))

    # -----------------------------------------------------------------------

    def seek(self, value: int) -> bool:
        """Set a new frame position in the video.

        :param value: (int) Frame position
        :raises: IOError: No video is opened, or seek is not supported
        :raises: NegativeValueError: Invalid frame position
        :raises: IntervalRangeException: Invalid frame position
        :return: (bool) Success condition

        """
        if self.__lock is False:
            raise IOError("No video is opened: seek is not possible.")
        value = self.check_frame(value)

        # far or close seek? eval the diff...
        nb_frames_diff = int(value - self.__video.get(cv2.CAP_PROP_POS_FRAMES))

        # actually, the current position is the right one
        if nb_frames_diff == 0:
            return True

        # the requested value is far away: seek to the position.
        if nb_frames_diff < 0 or nb_frames_diff > 20:
            success = self.__video.set(cv2.CAP_PROP_POS_FRAMES, value)
            if success is False:
                raise IOError("Seek is not supported by your platform for this video.")
        else:
            # the requested value is very close: grab frames until the position
            for i in range(nb_frames_diff):
                ret = self.__video.grab()
                if ret is False:
                    return False

        return True

    # -----------------------------------------------------------------------

    def check_frame(self, value: int) -> int:
        """Raise an exception if the given value is an invalid frameID.

        :param value: (int) Frame position
        :raises: NegativeValueError: Invalid frame position
        :raises: IntervalRangeException: Invalid frame position
        :return: (int) -1 if no video is opened

        """
        if self.__lock is False:
            return -1
        value = int(value)
        if value < 0:
            raise NegativeValueError(value)
        if self.is_opened() is True and value > self.get_nframes():
            raise IntervalRangeException(value, 1, self.get_nframes())
        return value

    # -----------------------------------------------------------------------
    # Getters and setters
    # -----------------------------------------------------------------------

    def get_duration(self) -> float:
        """Return the duration of the video in seconds (float)."""
        if self.__lock is False or self.get_framerate() <= 0.:
            return 0.
        return float(self.get_nframes()) * (1. / self.get_framerate())

    # -----------------------------------------------------------------------

    def get_framerate(self) -> float:
        """Return the FPS of the current video (float)."""
        if self.__lock is False:
            return 0
        return float(self.__video.get(cv2.CAP_PROP_FPS))

    # -----------------------------------------------------------------------

    def get_width(self) -> int:
        """Return the width of the frames in the video."""
        if self.__lock is False:
            return 0
        return int(self.__video.get(cv2.CAP_PROP_FRAME_WIDTH))

    # -----------------------------------------------------------------------

    def get_height(self) -> int:
        """Return the height of the frames in the video."""
        if self.__lock is False:
            return 0
        return int(self.__video.get(cv2.CAP_PROP_FRAME_HEIGHT))

    # -----------------------------------------------------------------------

    def get_size(self) -> tuple:
        """Return the (w,h) of the frames in the video."""
        if self.__lock is False:
            return 0, 0
        w = int(self.__video.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(self.__video.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return w, h

    # -----------------------------------------------------------------------

    def get_nframes(self) -> int:
        """Return the number of frames in the video."""
        if self.__lock is False:
            return 0
        return int(self.__video.get(cv2.CAP_PROP_FRAME_COUNT))

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def _preprocess_image_options(self, image: np.ndarray) -> sppasImage:
        """Process the image to apply options.

        :param image: (numpy.ndarray) Image read by OpenCV
        :return: (sppasImage)

        """
        # Reduce numpy array to unsigned 8 bits integer,
        # i.e. RGB(A) values are ranging 0-255
        image = np.array(image, dtype=np.uint8)
        _, _, c = image.shape

        # Option: Grayscale
        if self.__gray is True:
            if c == 3 or c == 4:
                # The weights are the ones of the luminance, in the BGR order
                # of OpenCV. The alpha channel is not part of the gray value.
                avg = np.average(image[:, :, 0:3], weights=[0.114, 0.587, 0.2989], axis=2)
                image[:, :, 0] = avg
                image[:, :, 1] = avg
                image[:, :, 2] = avg
        else:
            # Option: RGB(A) or BGR(A)
            if self.__rgb is True:
                if c == 3:
                    image = image[:, :, [2, 1, 0]]
                elif c == 4:
                    image = image[:, :, [2, 1, 0, 3]]

        # Option: Alpha
        if c == 3 and self.__alpha is True:
            # Add alpha channel
            image = cv2.cvtColor(image, cv2.COLOR_RGB2RGBA)
        if c == 4 and self.__alpha is False:
            # Remove alpha channel
            image = cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)

        # Turn numpy array into a sppasImage
        image = sppasImage(input_array=image)

        # Apply given angle
        if int(self.__rotate) != 0:
            image = image.irotate(self.__rotate)

        return image

# ---------------------------------------------------------------------------


class sppasVideoWriter(object):
    """Class to write a video on disk, image by image.

    This class is embedding a VideoWriter() object and define some
    getters and setters to manage such video easily.

    Videos have a default resolution of "SD": (704*528)@25

    """

    # Actually, I don't know what exactly is the max value of cv2.VideoWriter
    # 1000 is the max my nvidia GE Force GT 80 accepts in its configuration
    MAX_FPS = 1000.

    # Maximum number of columns and rows of the images
    _MAX_WIDTH = 10240
    _MAX_HEIGHT = 5000

    # Associate a human-readable FOURCC code and a file extension
    FOURCC = {
        ".mp4": "mpv4",
        ".avi": "mjpg",
        ".mkv": "h264",
        ".mov": "h264"
    }

    # Non-exhaustive list of standard resolutions
    RESOLUTIONS = {
        "LD": (640, 480, 15.),       # 4:3
        "SD": (704, 528, 25.),       # 4:3
        "HD": (1920, 1080, 25.),     # 16:9
        "WFHD": (2560, 1080, 25.),   # 21:9
        "UHD": (2560, 1440, 25.),
        "WQHD": (3440, 1440, 25.),   # 21:9
        "DFHD": (3840, 1080, 30.),   # 32:9
        "4K": (3840, 2160, 30.),     # 16:9
        "WUHD": (5120, 2160, 30.),   # 21:9
        "DQHD": (5120, 1440, 30.),   # 32:9
        "UW5K": (5760, 2400, 30.),   # 21:9
        "6K": (6400, 1800, 30.),     # 32:9
        "UW7K": (7680, 3200, 30.),   # 21:9
        "DUHD": (7680, 2160, 30.),   # 32:9
        "8K": (7680, 4320, 60.),     # 16:9
        "UW8K": (8620, 3600, 60.),   # 21:9
        "UW10K": (10240, 4320, 60.)  # 21:9
    }

    # Strategy in case the given image size to write does not match the
    # video size. Stretch does not preserve the aspect ratio but the others do.
    ASPECT = bidict()
    ASPECT[0] = "center"   # Center the image into a blank image of the given size.
    ASPECT[1] = "stretch"  # Resize to the specified size.
    ASPECT[2] = "extend"   # Scale the image to match the given width or height.
    ASPECT[3] = "zoom"     # Resize and crop the image to zoom to the given size.

    # -----------------------------------------------------------------------

    def __init__(self):
        """Create a sppasVideoWriter."""
        # The OpenCV video
        self.__video = cv2.VideoWriter()

        # Members to fix properties of the video stream - before opening
        self._fps = 25.            # frames per second
        self._size = (704, 528)    # (width, height) of the images
        self._aspect = sppasVideoWriter.ASPECT["extend"]

        # Members to help to manage the video stream - when opened
        self.__lock = False        # True if a video stream is opened
        self.__nframes = 0         # number of images already been written

    # -----------------------------------------------------------------------
    # Getters and setters
    # -----------------------------------------------------------------------

    @staticmethod
    def get_extensions() -> tuple:
        """Return the list of supported file extensions."""
        return tuple(sppasVideoWriter.FOURCC.keys())

    # -----------------------------------------------------------------------

    @staticmethod
    def get_fourcc(ext: str) -> str:
        """Return the FOURCC string corresponding to an extension.

        :param ext: (str) Extension of a filename
        :return: (str) Empty string if the extension is not supported

        """
        ext = str(ext).lower()
        if ext.startswith(".") is False:
            ext = "." + ext

        return sppasVideoWriter.FOURCC.get(ext, "")

    # -----------------------------------------------------------------------

    @staticmethod
    def get_ext(fourcc: str | list | tuple) -> str:
        """Return the extension string corresponding to the fourcc.

        :param fourcc: (str|list|tuple) FOURCC name, or its characters
        :return: (str) Empty string if the FOURCC is unknown

        """
        if isinstance(fourcc, (list, tuple)):
            fourcc = "".join(fourcc)
        else:
            fourcc = str(fourcc)
            fourcc = fourcc.replace(" ", "")
        fourcc = fourcc.lower()

        for ext in sppasVideoWriter.FOURCC:
            if sppasVideoWriter.FOURCC[ext] == fourcc:
                return ext

        return ""

    # -----------------------------------------------------------------------

    def set_resolution(self, name: str = "SD") -> None:
        """Set the video resolution: images size and frame rate.

        Some of the possible values for the name of the resolution are:

            - LD: 640 x 480 / 15 fps
            - SD: 704 x 528 / 25 fps
            - HD: 1920 x 1080 / 25 fps
            - WFHD: 2560 x 1080 / 25 fps
            - UHD: 2560 x 1440 / 25 fps
            - 4K: 3840 x 2160 / 30 fps
            - 8K: 7680 x 4320 / 60 fps

        :param name: (str) Name of the resolution
        :raises: VideoLockError: A video is already opened
        :raises: sppasKeyError: Unknown resolution

        """
        if self.__lock is True:
            logging.error("The video resolution can only be changed if the "
                          "video stream is not already opened.")
            raise VideoLockError

        if name.upper() not in sppasVideoWriter.RESOLUTIONS.keys():
            raise sppasKeyError(name, "RESOLUTIONS")

        resolution = sppasVideoWriter.RESOLUTIONS[name.upper()]
        self._size = (resolution[0], resolution[1])
        self._fps = resolution[2]

    # -----------------------------------------------------------------------

    def get_size(self) -> tuple:
        """Return the (width, height) of the video."""
        return self._size

    # -----------------------------------------------------------------------

    def set_size(self, width: int, height: int) -> None:
        """Fix a personalized size for the video to write.

        :param width: (int) number of columns in range [0, 10240]
        :param height: (int) number of rows in range [0, 5000]
        :raises: VideoLockError: A video is already opened
        :raises: IntervalRangeException: Invalid width or height

        """
        if self.__lock is True:
            logging.error("The video size can only be changed if the video "
                          "stream is not already opened.")
            raise VideoLockError

        width = int(width)
        height = int(height)
        if width < 0 or width > sppasVideoWriter._MAX_WIDTH:
            raise IntervalRangeException(width, 0, sppasVideoWriter._MAX_WIDTH)
        if height < 0 or height > sppasVideoWriter._MAX_HEIGHT:
            raise IntervalRangeException(height, 0, sppasVideoWriter._MAX_HEIGHT)

        self._size = (width, height)

    # -----------------------------------------------------------------------

    def get_fps(self) -> float:
        """Return the defined fps value (float) to write video files."""
        return self._fps

    # -----------------------------------------------------------------------

    def set_fps(self, value: float) -> None:
        """Fix the framerate of the output video.

        :param value: (float) frame per seconds
        :raises: VideoLockError: A video is already opened
        :raises: NegativeValueError: Negative framerate
        :raises: IntervalRangeException: Framerate higher than the maximum

        """
        if self.__lock is True:
            logging.error("The video fps can only be changed if the video "
                          "stream is not already opened.")
            raise VideoLockError

        value = float(value)
        if value < 0.:
            raise NegativeValueError(value)
        if value > sppasVideoWriter.MAX_FPS:
            raise IntervalRangeException(value, 0., sppasVideoWriter.MAX_FPS)
        self._fps = value

    # -----------------------------------------------------------------------
    # Manage the video stream
    # -----------------------------------------------------------------------

    def open(self, video: str) -> None:
        """Open a file stream to write images into.

        :param video: (str) Filename
        :raises: VideoLockError: A video is already opened
        :raises: VideoWriteError: The video can't be created

        """
        if self.__lock is True:
            logging.error("The video can't be created because another video "
                          "stream is already opened.")
            raise VideoLockError

        # Create the fourcc corresponding to the image file extension
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")  # 'H', '2', '6', '4'
        try:
            self.__video.open(video, fourcc, self._fps, self._size)
            if self.__video.isOpened() is False:
                raise IOError("The video was not opened by OpenCV Library "
                              "for an unknown reason.")
            self.__lock = True
            self.__nframes = 0
        except Exception as e:
            logging.error("Video {} can't be created: {}".format(video, str(e)))
            raise VideoWriteError(video)

    # -----------------------------------------------------------------------

    def is_opened(self) -> bool:
        """Return True if a video is already opened and ready to write."""
        return self.__lock

    # -----------------------------------------------------------------------

    def close(self) -> None:
        """Release the flow taken by the writing of the video."""
        self.__video.release()
        self.__lock = False
        self.__nframes = 0

    # -----------------------------------------------------------------------
    # Getters and setters
    # -----------------------------------------------------------------------

    def get_framerate(self) -> float:
        """Return the FPS of the current video (float)."""
        return self._fps

    # -----------------------------------------------------------------------

    def get_width(self) -> int:
        """Return the width of the frames in the video."""
        return self._size[0]

    # -----------------------------------------------------------------------

    def get_height(self) -> int:
        """Return the height of the frames in the video."""
        return self._size[1]

    # -----------------------------------------------------------------------

    def get_nframes(self) -> int:
        """Return the number of frames written in the video."""
        return self.__nframes

    # -----------------------------------------------------------------------

    def get_duration(self) -> float:
        """Return the duration of the written video in seconds (float)."""
        if self.__lock is False:
            return 0.
        return float(self.get_nframes()) * (1. / self.get_framerate())

    # -----------------------------------------------------------------------
    # Write into the video stream
    # -----------------------------------------------------------------------

    def get_aspect(self, as_int: bool = True) -> int | str:
        """Return the aspect strategy to write images.

        :param as_int: (bool) Return the index of the strategy instead of its name
        :return: (int|str)

        """
        if as_int is True:
            return self._aspect
        return sppasVideoWriter.ASPECT[self._aspect]

    # -----------------------------------------------------------------------

    def set_aspect(self, aspect: int | str) -> None:
        """Set the aspect strategy to write the image.

        :param aspect: (int|str) Index or name of the strategy
        :raises: KeyError: Unknown strategy

        """
        if aspect not in sppasVideoWriter.ASPECT:
            raise KeyError("Unknown image aspect {}".format(aspect))

        if isinstance(aspect, int):
            aspect = sppasVideoWriter.ASPECT[aspect]

        self._aspect = sppasVideoWriter.ASPECT[aspect]

    # -----------------------------------------------------------------------

    def write(self, image: sppasImage | None) -> None:
        """Append an image to the video stream.

        :param image: (sppasImage|None) If the given image is None, a blank image is written
        :raises: Exception: No video is opened

        """
        if self.__lock is False:
            raise Exception("Actually there's no video stream defined.")

        if image is not None:
            # Resize the image and/or add black background all around and/or
            # center...
            w, h = self._size
            if self._aspect in ("center", sppasVideoWriter.ASPECT["center"]):
                img = image.icenter(w, h)
            elif self._aspect in ("stretch", sppasVideoWriter.ASPECT["stretch"]):
                img = image.iresize(w, h)
            elif self._aspect in ("extend", sppasVideoWriter.ASPECT["extend"]):
                img = image.iextend(w, h)
            elif self._aspect in ("zoom", sppasVideoWriter.ASPECT["zoom"]):
                img = image.izoom(w, h)
            else:
                raise Exception("Can't write image: unknown image aspect {}"
                                "".format(self._aspect))

            # This should not happen but some mult with floats can be imprecise
            if img.width != w or img.height != h:
                img = img.iresize(w, h)
        else:
            w, h = self._size
            img = sppasImage(0).blank_image(w, h)

        # OpenCV ignores the images with a transparency channel
        if img.channel == 4:
            img = img.ibgra_to_bgr()

        self.__video.write(img)
        self.__nframes += 1
