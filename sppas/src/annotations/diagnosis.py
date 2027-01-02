"""
:filename: sppas.src.annotations.diagnosis.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Diagnose if files are appropriate for automatic annotations.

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
import os
import audioopy

from sppas.core.config import cfg
from sppas.core.config import sppasExtensionsSettings
from sppas.core.config import sg
from sppas.core.config import annots
from sppas.core.coreutils import info
from sppas.core.coreutils import sppasEnableFeatureError
from sppas.src.anndata import sppasTrsRW
from sppas.src.videodata import sppasVideoReader
from sppas.src.videodata import video_extensions
from sppas.src.imgdata import image_extensions
from sppas.src.imgdata.imgdataexc import ImageReadError

if cfg.feature_installed("video") is True:
    import cv2

# ----------------------------------------------------------------------------

anndata_ext = ["." + e for e in sppasTrsRW.extensions_in()]
anndata_ext.extend(["." + e.lower() for e in sppasTrsRW.extensions_in()])
videodata_ext = [e.lower() for e in video_extensions]
imgdata_ext = [e.lower() for e in image_extensions]
with sppasExtensionsSettings() as settings:
    audioopy_ext = [e.lower() for e in settings.AUDIO]

# ----------------------------------------------------------------------------


class sppasDiagnosis:
    """Diagnose if files are appropriate.

    A set of methods to check if files are valid for SPPAS automatic
    annotations. Each method returns a status and a message depending on the
    fact that the given file is matching the requirements.

    """

    EXPECTED_CHANNELS = 1
    EXPECTED_FRAME_RATE = 16000
    EXPECTED_SAMPLE_WIDTH = 2

    # ------------------------------------------------------------------------
    # Workers
    # ------------------------------------------------------------------------

    @staticmethod
    def check_file(filename: str) -> tuple:
        """Check file of any type: audio or image or annotated file.

        The extension of the filename is used to know the type of the file.

        :param filename: (str) name of the input file to diagnose.
        :return: (tuple) status identifier, message

        """
        if os.path.exists(filename) is False:
            return annots.error, info(1008, "annotations")

        ext = os.path.splitext(filename)[1]

        if ext.lower() in audioopy_ext:
            return sppasDiagnosis.check_audio_file(filename)

        if ext.lower() in anndata_ext:
            return sppasDiagnosis.check_trs_file(filename)

        if ext.lower() in imgdata_ext:
            return sppasDiagnosis.check_img_file(filename)

        if ext.lower() in videodata_ext:
            return sppasDiagnosis.check_video_file(filename)

        message = info(1006, "annotations") + (info(1020, "annotations")).format(extension=ext)
        return annots.error, message

    # ------------------------------------------------------------------------

    @staticmethod
    def check_audio_file(filename: str) -> tuple:
        """Check an audio file.

        Are verified:

            1. the format of the file (error);
            2. the number of channels (error);
            3. the sample width (error or warning);
            4. the framerate (error or warning;
            5. the filename (warning).

        :param filename: (str) name of the input file
        :return: (tuple) status identifier, message

        """
        status = annots.ok
        message = ""

        # test file format: can we support it?
        try:
            audio = audioopy.aio.open(filename)
            fm = audio.get_framerate()
            sp = audio.get_sampwidth()*8
            nc = audio.get_nchannels()
            audio.close()
        except UnicodeDecodeError:
            message = info(1004, "annotations") + \
                      (info(1026, "annotations")).format(encoding=sg.__encoding__)
            return annots.error, message
        except Exception as e:
            message = info(1004, "annotations") + str(e)
            return annots.error, message

        if nc > sppasDiagnosis.EXPECTED_CHANNELS:
            status = annots.error
            message += (info(1010, "annotations")).format(number=nc)

        if sp < sppasDiagnosis.EXPECTED_SAMPLE_WIDTH*8:
            status = annots.error
            message += (info(1012, "annotations")).format(sampwidth=sp)

        if fm < sppasDiagnosis.EXPECTED_FRAME_RATE:
            status = annots.error
            message += (info(1014, "annotations")).format(framerate=fm)

        if status != annots.error:
            if sp > sppasDiagnosis.EXPECTED_SAMPLE_WIDTH*8:
                status = annots.warning
                message += (info(1016, "annotations")).format(sampwidth=sp)

            if fm > sppasDiagnosis.EXPECTED_FRAME_RATE:
                status = annots.warning
                message += (info(1018, "annotations")).format(framerate=fm)

        # test US-ASCII chars
        if all(ord(x) < 128 for x in filename) is False:
            if status != annots.error:
                status = annots.warning
            message += info(1022, "annotations")

        # test whitespace
        if " " in filename:
            if status != annots.error:
                status = annots.warning
            message += info(1024, "annotations")

        if status == annots.error:
            message = info(1004, "annotations") + message
        elif status == annots.warning:
            message = info(1002, "annotations") + message
        else:
            message = info(1000, "annotations")

        return status, message

    # ------------------------------------------------------------------------

    @staticmethod
    def check_trs_file(filename: str) -> tuple:
        """Check an annotated file.

        Are verified:

            1. the format of the file (error);
            2. the file encoding (error);
            3. the filename (warning).

        :param filename: (str) name of the input file
        :return: (tuple) status identifier, message

        """
        status = annots.ok
        message = info(1000, "annotations")

        # test encoding
        try:
            f = open(filename, "r", encoding=sg.__encoding__, newline="")
            f.close()
        except UnicodeDecodeError:
            message = info(1004, "annotations") + \
                      (info(1026, "annotations")).format(encoding=sg.__encoding__)
            return annots.error, message
        except Exception as e:
            message = info(1004, "annotations") + str(e)
            return annots.error, message

        # test US_ASCII in filename
        if all(ord(x) < 128 for x in filename) is False:
            message = info(1002, "annotations") + info(1022, "annotations")
            return annots.warning, message

        # test whitespace in filename
        if " " in filename:
            message = info(1002, "annotations") + info(1024, "annotations")
            return annots.warning, message

        return status, message

    # ------------------------------------------------------------------------

    @staticmethod
    def check_img_file(filename: str) -> tuple:
        """Check an image file.

        Are verified:

            opencv can open the file

        :param filename: (str) name of the input file
        :return: (tuple) status identifier, message

        """
        if cfg.feature_installed("video") is False:
            return annots.error, info(1004, "annotations") + str(sppasEnableFeatureError("video"))

        # only the header of the file is read: the image is not decoded
        if cv2.haveImageReader(filename) is False:
            return annots.error, info(1004, "annotations") + str(ImageReadError(filename))

        return annots.ok, info(1000, "annotations")

    # ------------------------------------------------------------------------

    @staticmethod
    def check_video_file(filename: str) -> tuple:
        """Check a video file.

        Are verified:

            opencv can open the file

        :param filename: (str) name of the input file
        :return: (tuple) status identifier, message

        """
        try:
            video = sppasVideoReader()
            video.open(filename)
            video.close()
        except Exception as e:
            return annots.error, info(1004, "annotations") + str(e)

        return annots.ok, info(1000, "annotations")
