# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.videodata.videodataexc.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Exceptions for videodata package.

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

"""

from __future__ import annotations

from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import error

# -----------------------------------------------------------------------


class VideoOpenError(sppasIOError):
    """:ERROR 3610:.

    Video of file {filename} can't be opened by opencv library.

    """

    def __init__(self, name: str):
        """Create the exception with its message.

        :param name: (str) Name of the video file

        """
        self._status = 3610
        self.parameter = error(self._status) + \
                         (error(self._status, "data")).format(filename=name)

# -----------------------------------------------------------------------


class VideoWriteError(sppasIOError):
    """:ERROR 3620:.

    Video of file {filename} can't be written by opencv library.

    """

    def __init__(self, name: str):
        """Create the exception with its message.

        :param name: (str) Name of the video file

        """
        self._status = 3620
        self.parameter = error(self._status) + \
                         (error(self._status, "data")).format(filename=name)

# -----------------------------------------------------------------------


class VideoBrowseError(sppasIOError):
    """:ERROR 3630:.

    Video of file {filename} can't be read by OpenCV library.

    """

    def __init__(self, name: str):
        """Create the exception with its message.

        :param name: (str) Name of the video file

        """
        self._status = 3630
        self.parameter = error(self._status) + \
                         (error(self._status, "data")).format(filename=name)


# -----------------------------------------------------------------------


class VideoLockError(sppasIOError):
    """:ERROR 3640:.

    A video has already locked the video stream.

    """

    def __init__(self):
        """Create the exception with its message."""
        self._status = 3640
        self.parameter = error(self._status) + \
                         (error(self._status, "data"))
