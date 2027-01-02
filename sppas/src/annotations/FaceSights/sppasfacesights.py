# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.FaceSights.sppasfacesights.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  SPPAS integration of the automatic annotation FaceSights.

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
import os

from sppas.core.config import annots
from sppas.core.config import cfg
from sppas.core.coreutils import info
from sppas.core.coreutils import sppasEnableFeatureError
from sppas.core.coreutils import sppasError
from sppas.src.imgdata import sppasImage
from sppas.src.imgdata import sppasCoords
from sppas.src.imgdata import sppasSights
from sppas.src.imgdata import image_extensions
from sppas.src.imgdata import sppasCoordsReader
from sppas.src.videodata import video_extensions

from ..annotationsexc import AnnotationOptionError
from ..annotationsexc import EmptyOutputError
from ..annotationsexc import NoInputError
from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport
from ..autils import sppasFiles

from .imgfacemark import ImageFaceLandmark
from .imgsightswriter import sppasFaceSightsImageWriter
from .videofacemark import VideoFaceLandmark
from .kidsightswriter import sppasKidsSightsVideoWriter

# ---------------------------------------------------------------------------

ERR_NO_FACE = "No face detected in the image."

# ---------------------------------------------------------------------------


class sppasFaceSights(sppasBaseAnnotation):
    """SPPAS integration of the automatic face sights annotation.

    Requires both an image/video and an XRA or CSV file with faces or
    face identities.

    """

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new sppasFaceSights instance.

        :param log: (sppasAnnReport) Human-readable logs.
        :raises: sppasEnableFeatureError: The feature to detect faces or the one of the landmarks is not installed

        """
        if cfg.feature_installed("facedetect") is False:
            raise sppasEnableFeatureError("facedetect")

        if cfg.feature_installed("facemark") is False:
            raise sppasEnableFeatureError("facemark")

        super(sppasFaceSights, self).__init__("facesights.json", log)
        
        # Face sights detection on an image
        self.__fli = ImageFaceLandmark()
        self.__img_writer = sppasFaceSightsImageWriter()

        # Face sights detection on a video
        self.__flv = VideoFaceLandmark(self.__fli)
        self.__video_img_writer = sppasFaceSightsImageWriter()
        self.__video_writer = sppasKidsSightsVideoWriter(self.__video_img_writer)

    # -----------------------------------------------------------------------

    def load_resources(self, *args, **kwargs) -> None:
        """Fix the model files.

        :param args: (str) Filenames of the models for landmark (Kazemi/LBF/AAM, or MediaPipe)

        """
        for model in args:
            self.__fli.add_model(model)

    # -----------------------------------------------------------------------
    # Methods to fix options
    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        Available options are:

            - csv
            - tag
            - crop
            - folder
            - width
            - height

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            key = opt.get_key()
            if key == "csv":
                self.set_out_csv(opt.get_value())

            elif key == "tag":
                self.set_img_tag(opt.get_value())

            elif key == "crop":
                self.set_img_crop(opt.get_value())

            elif key == "folder":
                self.set_out_folder(opt.get_value())

            elif key == "width":
                self.set_img_width(opt.get_value())

            elif key == "height":
                self.set_img_height(opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------
    # Getters and Setters
    # -----------------------------------------------------------------------

    def set_out_csv(self, out_csv: bool = False) -> None:
        """The result includes a CSV file instead of an XRA one.

        :param out_csv: (bool) Create a CSV file with the coordinates

        """
        out_csv = bool(out_csv)
        self.__img_writer.set_options(csv=out_csv)
        self.__video_writer.set_options(csv=out_csv)
        self._options["csv"] = out_csv

        self.__img_writer.set_options(xra=not out_csv)
        self.__video_writer.set_options(xra=not out_csv)
        self._options["xra"] = not out_csv

    # ----------------------------------------------------------------------

    def set_img_tag(self, value: bool = True) -> None:
        """Draw the landmark points to the image.

        :param value: (bool) Tag the images

        """
        value = bool(value)
        self.__img_writer.set_options(tag=value)
        self.__video_writer.set_options(tag=value)
        self._options["tag"] = value
        self.__enable_out_folder()

    # -----------------------------------------------------------------------

    def set_out_folder(self, out_folder: bool = False) -> None:
        """The result includes a folder with image files -- if video input.

        :param out_folder: (bool) Create a folder with image files when detecting

        """
        self._options["folder"] = bool(out_folder)
        self.__enable_out_folder()

    # -----------------------------------------------------------------------

    def __enable_out_folder(self) -> None:
        """Create a folder only if there are images to save.

        They are the tagged images, if the folder is requested, and the
        cropped ones.

        """
        tag_folder = self._options["folder"] and self._options["tag"]
        self.__video_writer.set_options(folder=tag_folder or self._options["crop"])

    # -----------------------------------------------------------------------

    def set_img_crop(self, value: bool = True) -> None:
        """Create an image for each detected person.

        If the input is a video, the cropped images are saved in a folder.
        If it is an image, the sights are not enough to crop: the writer
        needs the coordinates of the face, see __write_face().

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
        self.__img_writer.set_options(width=value)
        self.__video_writer.set_options(width=value)
        self._options["width"] = value

    # -----------------------------------------------------------------------

    def set_img_height(self, value: int) -> None:
        """Height of the resulting images/video.

        :param value: (int) Number of pixel

        """
        self.__img_writer.set_options(height=value)
        self.__video_writer.set_options(height=value)
        self._options["height"] = value

    # ----------------------------------------------------------------------
    # Apply the annotation on a given file
    # -----------------------------------------------------------------------

    def image_face_sights(self, image_file: str, annot_faces: str | None = None, output: str | None = None) -> list:
        """Get the image, get or detect faces, eval sights and write results.

        :param image_file: (str) Image filename
        :param annot_faces: (str|None) CSV/XRA filename with the faces
        :param output: (str|None) The output name for the image
        :raises: sppasError: The coordinates of the faces can't be read
        :raises: EmptyOutputError: No sights to save in the output files
        :return: (list) The sights of all detected faces or created filenames

        """
        # Get the image from the input
        image = sppasImage(filename=image_file)

        # Get the coordinates of the face(s) into the image
        coords = list()
        if annot_faces is not None:
            try:
                cr = sppasCoordsReader(annot_faces)
                if len(cr.coords) > 0:
                    coords = cr.coords
                else:
                    raise Exception("No coordinates found")
            except Exception as e:
                logging.error(str(e))
                raise sppasError(ERR_NO_FACE)

        all_sights = list()
        all_faces = list()
        for face_coord in coords:
            if self.__fli.is_inside(image, face_coord) is False:
                logging.warning("Ignored a face outside the image: {!s:s}.".format(face_coord))
                continue
            # Search for the sights
            success = self.__fli.detect_sights(image, face_coord)
            if success is True:
                # Get the output list of sights
                sights = self.__fli.get_sights()
                all_sights.append(sights)
                all_faces.append(face_coord)

        # Save result as a list of sights (csv) and/or a tagged image
        if output is not None:
            if len(all_sights) == 0:
                raise EmptyOutputError
            new_files = list()
            output_file = self.fix_out_file_ext(output, out_format="IMAGE")
            if len(all_sights) > 1:
                # Write one file/face
                for i, sights in enumerate(all_sights):
                    # Fix the image filename
                    fn, fe = os.path.splitext(output_file)
                    pattern = self.get_output_pattern()
                    if len(pattern) > 0 and fn.endswith(pattern):
                        # the output_file is already including the pattern
                        fn = fn[:len(fn) - len(pattern)]
                    out_name = "{:s}_{:d}{:s}{:s}".format(fn, i + 1, pattern, fe)
                    _files = self.__write_face(image, all_faces[i], sights, out_name)
                    new_files.extend(_files)

            else:
                new_files = self.__write_face(image, all_faces[0], all_sights[0], output_file)

            return new_files

        return all_sights

    # -----------------------------------------------------------------------

    def __write_face(self, image: sppasImage, face_coord: sppasCoords, sights: sppasSights, output_file: str) -> list:
        """Write the sights of a face of an image, and its cropped image.

        :param image: (sppasImage)
        :param face_coord: (sppasCoords) Coordinates of the face in the image
        :param sights: (sppasSights) Sights of the face
        :param output_file: (str) The output name for the image
        :return: (list of str) Created filenames

        """
        self.__img_writer.put_coords_into_trash(output_file)
        new_files = self.__img_writer.write(image, [sights], output_file)
        if self._options["crop"] is True:
            img = self.__img_writer.tag_image(image, [sights])
            new_files.extend(self.__img_writer.write_cropped_img(
                img, [face_coord], output_file, self.get_output_pattern()))

        return new_files

    # -----------------------------------------------------------------------

    def get_inputs(self, input_files: list) -> tuple:
        """Return the media and the annotated filenames.

        :param input_files: (list of str) Names of the files
        :raises: NoInputError: No image, no video or no file with the faces
        :return: (str, str) Names of the 2 expected files

        """
        ext = self.get_input_extensions()
        media_ext = ext[0]
        annot_ext = ext[1]
        media = None
        annot = None
        for filename in input_files:
            fn, fe = os.path.splitext(filename)
            if media is None and fe.lower() in media_ext:
                # The video or the image is found.
                media = filename
            elif annot is None and fe.lower() in annot_ext:
                annot = filename

        if media is None:
            logging.error("Neither a video nor an image was found.")
            raise NoInputError

        if annot is None:
            logging.error("The CSV or XRA file with identities/faces was not found.")
            raise NoInputError

        return media, annot

    # -----------------------------------------------------------------------

    def run(self, input_files: list, output: str | None = None) -> list:
        """Run the automatic annotation process on an input.

        :param input_files: (list of str) Image or video file, XRA or CSV file with the faces
        :param output: (str|None) The output file name
        :raises: NoInputError: No image, no video or no file with the faces
        :raises: EmptyOutputError: No sights are found, no file is created
        :return: (list) Detected sights or created filenames.
        The sights of a video are a list for each image, with the identifier
        and the sights of each face.

        """
        media_file, annot_file = self.get_inputs(input_files)

        # Input is either a video or an image
        fn, ext = os.path.splitext(media_file)
        ext = ext.lower()
        self.__video_writer.set_image_extension(self._out_extensions["IMAGE"])
        self.__video_writer.set_video_extension(self._out_extensions["VIDEO"])

        result_files = list()
        try:
            if ext in video_extensions:
                try:
                    result_files = self.__flv.video_face_sights(media_file, annot_file, self.__video_writer, output)
                    self.__video_writer.close()
                except EmptyOutputError:
                    raise
                except:
                    import traceback
                    print(traceback.format_exc())
                    # The sights of this video are not complete: they must not
                    # be written when the writer is closed
                    self.__video_writer = sppasKidsSightsVideoWriter(self.__video_img_writer)
                    self.__enable_out_folder()
                    raise

            if ext in image_extensions:
                result_files = self.image_face_sights(media_file, annot_file, output)

        except EmptyOutputError:
            self.logfile.print_message(info(1334, "annotations"), indent=2, status=annots.warning)
            raise

        return result_files

    # -----------------------------------------------------------------------

    def get_output_pattern(self) -> str:
        """Return the pattern this annotation uses in an output filename.

        :return: (str)

        """
        return self._options.get("outputpattern", "-sights")

    # -----------------------------------------------------------------------

    def get_input_patterns(self) -> list:
        """Return the patterns this annotation expects for its input filenames.

        :return: (list of str) Pattern of the media, pattern of the faces

        """
        return [
            self._options.get("inputpattern1", ""),
            self._options.get("inputpattern2", "-ident")
            ]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_extensions() -> list:
        """Return the extensions this annotation expects for its input filenames.

        Priority is given to video files, then image files.

        :return: (list of list of str) Extensions of the media, extensions of the faces

        """
        out_ext = list(sppasFiles.get_informat_extensions("VIDEO"))
        for img_ext in sppasFiles.get_informat_extensions("IMAGE"):
            out_ext.append(img_ext)
        return [out_ext, [".xra", ".csv"]]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_filetypes() -> list:
        """Types of file the annotation expects for its inputs, one list per input.

        The types are those of sppasFiles, and the inputs are in the order of
        get_input_extensions().

        :return: (list of list of str)

        """
        return [["VIDEO", "IMAGE"], ["ANNOT_ANNOT"]]
