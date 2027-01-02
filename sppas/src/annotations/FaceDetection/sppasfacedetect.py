# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.FaceDetection.sppasfacedetect.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  SPPAS integration of the Face detection automatic annotation.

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
import os
import logging
import traceback

from sppas.core.config import cfg
from sppas.core.config import annots
from sppas.core.coreutils import sppasEnableFeatureError

from sppas.src.imgdata import image_extensions
from sppas.src.imgdata import sppasImage
from sppas.src.imgdata import sppasCoordsImageWriter
from sppas.src.videodata import video_extensions
from sppas.src.videodata import sppasCoordsVideoWriter

from ..annotationsexc import AnnotationOptionError
from ..annotationsexc import NoInputError
from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport
from ..autils import sppasFiles

from .imgfacedetect import ImageFaceDetection
from .videofacedetect import VideoFaceDetection

# ---------------------------------------------------------------------------


class sppasFaceDetection(sppasBaseAnnotation):
    """SPPAS integration of the automatic face detection systems.

    Can detect faces in an image or in all images of a video.

    For this annotation, the user can't change the output pattern; it is
    intentional. The pattern is either '-face' or '-portrait' if the option
    portrait is enabled.

    """

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new automatic annotation instance.

        :param log: (sppasAnnReport) Human-readable logs.
        :raises: sppasEnableFeatureError: The feature to detect faces is not installed

        """
        if cfg.feature_installed("facedetect") is False:
            raise sppasEnableFeatureError("facedetect")

        super(sppasFaceDetection, self).__init__("facedetect.json", log)

        # Face detection in an image
        self.__fdi = ImageFaceDetection()
        self.__img_writer = sppasCoordsImageWriter()

        # Face detection in a video -- actually in all images of a video
        self.__fdv = VideoFaceDetection(self.__fdi)
        self.__fdv.set_portrait(self._options["portrait"])
        self.__video_writer = sppasCoordsVideoWriter(self.__img_writer)

    # -----------------------------------------------------------------------

    def load_resources(self, model1: str, *args, **kwargs) -> None:
        """Fix the model files.

        Currently, both HaarCascade classifiers and DNN are supported. Add
        as many models as wished; their results are combined.
        The given model(s) is/are enabled if there's an option to indicate it,
        i.e. one starting by "model:".

        :param model1: (str) Filename of a model
        :param args: (str) Filenames of the other models for face detection

        """
        # By default, all loaded models are enabled.
        self.__fdi.load_model(model1, *args)

        # Enable those of the configuration file. Only if they were loaded.
        all_models = [model1]
        for filename in args:
            all_models.append(filename)
        for key in self._options:
            if key.startswith("model:"):
                model_name = key.split(":")[1]
                if any([model_name in m for m in all_models]) is True:
                    self.set_enable_model(model_name, self._options[key])

    # -----------------------------------------------------------------------
    # Methods to fix options
    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        Available options are:

            - nbest
            - score
            - csv
            - tag
            - crop
            - portrait
            - folder
            - width
            - height
            - model:name

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            key = opt.get_key()
            if key == "nbest":
                self.set_max_faces(opt.get_value())

            elif key == "score":
                self.set_min_score(opt.get_value())

            elif key == "csv":
                self.set_out_csv(opt.get_value())

            elif key == "tag":
                self.set_img_tag(opt.get_value())

            elif key == "crop":
                self.set_img_crop(opt.get_value())

            elif key == "portrait":
                self.set_img_portrait(opt.get_value())

            elif key == "folder":
                self.set_out_folder(opt.get_value())

            elif key == "width":
                self.set_img_width(opt.get_value())

            elif key == "height":
                self.set_img_height(opt.get_value())

            elif key.startswith("model:"):
                self._options[key] = opt.get_value()
                self.set_enable_model(key.split(":")[1], opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------
    # Getters and Setters
    # -----------------------------------------------------------------------

    def set_max_faces(self, value: int) -> None:
        """Fix the maximum number of expected faces in an image.

        :param value: (int) Number of faces

        """
        value = int(value)
        self.__fdv.set_filter_best(value)
        self._options["nbest"] = value

    # -----------------------------------------------------------------------

    def set_min_score(self, value: float) -> None:
        """Fix the minimum score to accept a face in an image.

        :param value: (float) Min confidence score of face detection result

        """
        value = float(value)
        # A higher score than the default one of the detectors is applied only
        # when their results are combined, because the scores are added
        self.__fdi.set_min_score(min(value, ImageFaceDetection.DEFAULT_MIN_SCORE))
        self.__fdv.set_filter_confidence(value)
        self._options["score"] = value

    # -----------------------------------------------------------------------

    def set_out_csv(self, out_csv: bool = False) -> None:
        """The result includes a CSV file instead of an XRA one.

        :param out_csv: (bool) Create a CSV file when detecting

        """
        self.__img_writer.set_options(csv=out_csv)
        self.__video_writer.set_options(csv=out_csv)
        self._options["csv"] = out_csv

        self.__img_writer.set_options(xra=not out_csv)
        self.__video_writer.set_options(xra=not out_csv)
        self._options["xra"] = not out_csv

    # -----------------------------------------------------------------------

    def set_img_tag(self, value: bool = True) -> None:
        """Surround the faces with a square.

        :param value: (bool) Tag the images

        """
        value = bool(value)
        self.__video_writer.set_options(tag=value)
        self._options["tag"] = value

    # -----------------------------------------------------------------------

    def set_img_crop(self, value: bool = True) -> None:
        """Create an image for each detected person.

        The cropped images of a video are saved in a folder.

        :param value: (bool) Crop the images

        """
        value = bool(value)
        self.__video_writer.set_options(crop=value)
        self._options["crop"] = value
        self.__enable_out_folder()

    # -----------------------------------------------------------------------

    def set_img_width(self, value: int) -> None:
        """Width of the resulting images/video.

        :param value: (int) Number of pixels

        """
        self.__video_writer.set_options(width=value)
        self._options["width"] = value

    # -----------------------------------------------------------------------

    def set_img_height(self, value: int) -> None:
        """Height of the resulting images/video.

        :param value: (int) Number of pixel

        """
        self.__video_writer.set_options(height=value)
        self._options["height"] = value

    # -----------------------------------------------------------------------

    def set_img_portrait(self, value: bool) -> None:
        """Result is the portrait instead of the face.

        :param value: (bool) True for the portrait, False for the face

        """
        value = bool(value)
        self._options["portrait"] = value
        self.__fdv.set_portrait(value)

    # -----------------------------------------------------------------------

    def set_out_folder(self, out_folder: bool = False) -> None:
        """The result includes a folder with image files -- if video input.

        :param out_folder: (bool) Create a folder with image files when detecting

        """
        self._options["folder"] = bool(out_folder)
        self.__enable_out_folder()

    # -----------------------------------------------------------------------

    def __enable_out_folder(self) -> None:
        """Create a folder if it is requested or if the images are cropped."""
        self.__video_writer.set_options(folder=self._options["folder"] or self._options["crop"])

    # -----------------------------------------------------------------------

    def set_enable_model(self, model_name: str, value: bool = True) -> None:
        """Enable or disable the use of a detection model.

        The options are fixed before the models are loaded, so this method
        is invoked a first time when no model is loaded yet: enabling can't
        be done and it's not an error. The models are then enabled from the
        options by 'load_resources()'. The warning is consequently reported
        only if some models were already loaded.

        :param model_name: (str) model filename without path (model basename).
        :param value: (bool) True to enable.

        """
        value = bool(value)
        success = self.__fdi.enable_recognizer(model_name, value)
        if success is False and value is True and self.__fdi.get_nb_recognizers() > 0:
            self.logfile.print_message(
                "Model {:s} can't be enabled.".format(model_name),
                indent=2, status=annots.warning)

    # -----------------------------------------------------------------------

    def get_nb_recognizers(self) -> int:
        """Return the number of initialized object recognizers.

        :return: (int)

        """
        return self.__fdi.get_nb_recognizers()

    def get_nb_enabled_recognizers(self) -> int:
        """Return the number of enabled object recognizers.

        :return: (int)

        """
        return self.__fdi.get_nb_enabled_recognizers()

    def get_recognizer_names(self) -> list:
        """Return the name of all the initialized recognizers.

        :return: (list of str)

        """
        return self.__fdi.get_recognizer_names()

    def get_enabled_recognizer_names(self) -> list:
        """Return the name of all the enabled recognizers.

        :return: (list of str)

        """
        return self.__fdi.get_enabled_recognizer_names()

    # -----------------------------------------------------------------------
    # Apply the annotation on a given file
    # -----------------------------------------------------------------------

    def image_face_detect(self, image: str | sppasImage, output: str | None = None) -> list:
        """Get the image, detect faces and write results.

        :param image: (str|sppasImage) Image filename or image
        :param output: (str|None) The output name for the image

        :return: (list) The coordinates of all detected faces or created filenames

        """
        # Get the image from the input
        if isinstance(image, sppasImage) is False:
            image = sppasImage(filename=image)

        # Search for coordinates of faces
        self.__fdi.detect(image)

        # Apply the same filters as the ones of a video to keep the better ones
        nbest = self.__fdv.get_filter_best()
        if nbest > 0:
            self.__fdi.filter_best(nbest)
        self.__fdi.filter_confidence(self.__fdv.get_filter_confidence())

        # Make the output list of coordinates
        if self._options["portrait"] is True:
            try:
                self.__fdi.to_portrait(image)
            except Exception as e:
                self.logfile.print_message(
                    "Faces can't be scaled to portrait: {}".format(str(e)),
                    indent=2, status=annots.error)
        coords = [c.copy() for c in self.__fdi]

        # Save result as a list of coordinates (csv), a tagged image
        # and/or a list of images (face or portrait) in a folder
        if output is not None:
            output_file = self.fix_out_file_ext(output, out_format="IMAGE")
            self.__img_writer.put_coords_into_trash(output_file)
            new_files = self.__img_writer.write(image, coords, output_file, self.get_output_pattern())
            return new_files

        return coords

    # -----------------------------------------------------------------------

    def get_inputs(self, input_files: list) -> str:
        """Return the media filename.

        :param input_files: (list of str) Names of the files
        :raises: NoInputError: Neither a video nor an image
        :return: (str) Name of the media file

        """
        media_ext = self.get_input_extensions()
        media = None
        for filename in input_files:
            fn, fe = os.path.splitext(filename)
            if media is None and fe.lower() in media_ext[0]:
                return filename

        logging.error("Neither a video nor an image was found.")
        raise NoInputError

    # -----------------------------------------------------------------------

    def run(self, input_files: list, output: str | None = None) -> list:
        """Run the automatic annotation process on a single input.

        :param input_files: (list of str) Video or image file
        :param output: (str|None) The output name
        :raises: NoInputError: Neither a video nor an image
        :return: (list) Names of the created files or, without output, coordinates of the detected faces

        """
        media_file = self.get_inputs(input_files)

        # Input is either a video or an image
        self.__video_writer.set_image_extension(self._out_extensions["IMAGE"])
        self.__video_writer.set_video_extension(self._out_extensions["VIDEO"])
        self.__video_writer.close()

        fn, ext = os.path.splitext(media_file)
        ext = ext.lower()
        result = list()

        if ext in video_extensions:
            try:
                result = self.__fdv.video_face_detect(media_file, self.__video_writer, output)
            except:
                print(traceback.format_exc())
                # The coordinates of this video are not complete: they must
                # not be written when the writer is closed
                self.__video_writer = sppasCoordsVideoWriter(self.__img_writer)
                self.__enable_out_folder()
                raise
            self.__video_writer.close()

        elif ext in image_extensions:
            result = self.image_face_detect(media_file, output)

        return result

    # -----------------------------------------------------------------------

    def get_output_pattern(self) -> str:
        """Return the pattern this annotation uses in an output filename.

        :return: (str)

        """
        pattern = "-face"
        if self._options["portrait"] is True:
            pattern = "-portrait"
        return self._options.get("outputpattern", pattern)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_extensions() -> list:
        """Return the extensions this annotation expects for its input filename.

        Priority is given to video files, then image files.

        :return: (list of list of str)

        """
        out_ext = list(sppasFiles.get_informat_extensions("VIDEO"))
        for img_ext in sppasFiles.get_informat_extensions("IMAGE"):
            out_ext.append(img_ext)
        return [out_ext]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_filetypes() -> list:
        """Types of file the annotation expects for its inputs, one list per input.

        The types are those of sppasFiles, and the inputs are in the order of
        get_input_extensions().

        :return: (list of list of str)

        """
        return [["VIDEO", "IMAGE"]]
