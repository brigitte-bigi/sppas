# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.FaceIdentity.__init__.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Set a person identity to detected faces of a video.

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

This package requires video feature, for opencv and numpy dependencies.

"""

from __future__ import annotations

from sppas.core.config import cfg
from sppas.core.coreutils import sppasEnableFeatureError

# ---------------------------------------------------------------------------

if cfg.feature_installed("video") is False:

    class sppasKidsVideoReader(object):
        """Replace the class if the feature is not installed."""
        def __init__(self, *args, **kwargs) -> None:
            """Raise the error of the missing feature.

            :raises: sppasEnableFeatureError: The feature is not installed

            """
            raise sppasEnableFeatureError("video")


    class sppasKidsVideoWriter(object):
        """Replace the class if the feature is not installed."""
        def __init__(self, *args, **kwargs) -> None:
            """Raise the error of the missing feature.

            :raises: sppasEnableFeatureError: The feature is not installed

            """
            raise sppasEnableFeatureError("video")

    class VideoCoordsIdentification(object):
        """Replace the class if the feature is not installed."""
        def __init__(self) -> None:
            """Raise the error of the missing feature.

            :raises: sppasEnableFeatureError: The feature is not installed

            """
            raise sppasEnableFeatureError("video")


    class sppasFaceIdentifier(object):
        """Replace the class if the feature is not installed."""
        def __init__(self, *args, **kwargs) -> None:
            """Raise the error of the missing feature.

            :raises: sppasEnableFeatureError: The feature is not installed

            """
            raise sppasEnableFeatureError("video")

else:
    # Import the classes in case the "video" feature is enabled,
    # opencv&numpy are both installed and the automatic can work.
    from .kidsreader import sppasKidsVideoReader
    from .kidswriter import sppasKidsVideoWriter
    from .identifycoords import VideoCoordsIdentification
    from .sppasfaceid import sppasFaceIdentifier

# ---------------------------------------------------------------------------

__all__ = (
    "sppasKidsVideoReader",
    "sppasKidsVideoWriter",
    "VideoCoordsIdentification",
    "sppasFaceIdentifier"
)
