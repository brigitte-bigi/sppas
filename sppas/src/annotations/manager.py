"""
:filename: sppas.src.annotations.manager.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Automatic annotations manager for SPPAS integrated classes.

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
import logging
import traceback
import sys
import os
from threading import Thread

from sppas.src.utils import sppasFileUtils
from sppas.src.wkps import States
from sppas.src.wkps import FileRoot
from sppas.src.wkps import sppasWorkspace
from sppas.src.anndata import sppasTranscription, sppasTrsRW

from .autils import sppasFiles
from .baseannot import sppasBaseAnnotation
from .infotier import sppasMetaInfoTier
from .param import sppasParam
from .report import sppasAnnReport
# Import of all annotations integrated into SPPAS
from .imports import *

# ----------------------------------------------------------------------------


MSG_ANN_DISABLED = "Annotation {:s} is disabled due to the following error: {}"
MSG_LOAD_RESOURCES = "Loading resources..."
MSG_GET_FILES = "Create the list of files to be processed."
MSG_NO_FILE = "No file to process."
MSG_ONE_FILE = "One file will be processed."
MSG_N_FILES = "A list of {:d} files will be processed."

# ----------------------------------------------------------------------------


class sppasAnnotationsManager(Thread):
    """Parent class for running annotation processes.

    Run annotations on a set of files.

    """

    def __init__(self, parameters: sppasParam | None = None, progress=None,
                 do_merge: bool = False) -> None:
        """Create a new instance.

        Initialize a Thread. When parameters are given, the thread executes
        the activated annotations: is_alive() is True until they have been
        executed. Otherwise, the thread has nothing to execute, and
        annotate() executes them in the thread of its caller.

        :param parameters: (sppasParam|None) The parameters of the annotations to execute in the thread
        :param progress: (sppasBaseProgress) The progress the thread sets where it stands on
        :param do_merge: (bool) if set to True, a merged file will be created

        """
        Thread.__init__(self)

        # fix members that are required to run annotations
        self._parameters = parameters
        self._progress = progress
        self._logfile = sppasAnnReport()

        # fix optional members
        self.__do_merge = do_merge

        # the files the last execution wrote, the merged ones included
        self.__out_files = list()

        # start threading
        self.start()

    # -----------------------------------------------------------------------

    def run(self) -> None:
        """Execute the activated annotations, if parameters were given at creation.

        Override the method of the Thread.

        """
        if self._parameters is not None:
            self.annotate(self._parameters, self._progress)

    # -----------------------------------------------------------------------

    def get_out_files(self) -> list:
        """Return the names of the files the last execution wrote, the merged ones included.

        A file which stood already and was written again is one of them.

        :return: (list of str) Empty before the first execution

        """
        return list(self.__out_files)

    # -----------------------------------------------------------------------
    # Options of the manager
    # -----------------------------------------------------------------------

    def set_do_merge(self, do_merge: bool) -> None:
        """Fix if the 'annotate' method have to create a merged file or not.

        :param do_merge: (bool) if set to True, a merged file will be created

        """
        self.__do_merge = do_merge

    # ------------------------------------------------------------------------
    # Run annotations
    # ------------------------------------------------------------------------

    def annotate(self, parameters: sppasParam, progress=None) -> None:
        """Execute the activated annotations.

        Get execution information from the 'parameters' object.
        Create a Procedure Outcome Report if a filename is set in the
        parameters.

        :param parameters: (sppasParam) The parameters of the annotations to execute
        :param progress: (sppasBaseProgress) The progress to set, if any

        """
        self._parameters = parameters
        self._progress = progress
        self.__out_files = list()

        # Print header message in the log-report file or in the logging
        report_file = self._parameters.get_report_filename()
        if report_file:
            try:
                self._logfile = sppasAnnReport(self._parameters)
                self._logfile.create(report_file)
            except:
                self._logfile = sppasAnnReport()
        self._logfile.print_header()
        self._logfile.print_annotations_header()

        # Run all enabled annotations -- store stats on successes
        ann_stats = [-1] * self._parameters.get_step_numbers()
        for i in range(self._parameters.get_step_numbers()):

            # ignore disabled annotations
            if self._parameters.get_step_status(i) is False:
                continue

            # ok, this annotation is enabled.
            annotation_key = self._parameters.get_step_key(i)
            self._logfile.print_step(i)
            if self._progress:
                self._progress.set_new()
                self._progress.set_header(self._parameters.get_step_name(i))

            try:
                ann_stats[i] = self._run_annotation(annotation_key)
            except Exception as e:
                self._logfile.print_message("{:s}".format(str(e)), indent=1, status=-1)
                logging.info(traceback.format_exc())
                ann_stats[i] = 0

        # Log file & Merge
        self._logfile.print_newline()
        if self.__do_merge:
            self._merge()
        self._logfile.print_separator()
        self._logfile.print_stats(ann_stats)
        self._logfile.close()

        # Clean end
        self._parameters = None
        self._progress = None

    # -----------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------------

    def __get_instance_name(self, annotation_key: str) -> type:
        """Return the class of an automatic annotation.

        :param annotation_key: (str) Key of an annotation
        :raises: KeyError: Unknown annotation key
        :return: (type)

        """
        class_name = None
        for i in range(self._parameters.get_step_numbers()):
            a = self._parameters.get_step(i)
            if a.get_key() == annotation_key:
                class_name = a.get_api()
                break
        if class_name is None:
            raise KeyError('Unknown annotation key: {:s}'.format(annotation_key))

        return getattr(sys.modules[__name__], class_name)

    # ------------------------------------------------------------------------

    def __create_ann_instance(self, annotation_key: str) -> sppasBaseAnnotation | None:
        """Create and configure an instance of an automatic annotation.

        :param annotation_key: (str) Key of an annotation
        :return: (sppasBaseAnnotation|None) None if the annotation was disabled by an error

        """
        # Find the index of this annotation
        step_idx = self._parameters.get_step_idx(annotation_key)

        # Create the instance and fix options
        try:
            auto_annot = self.__get_instance_name(annotation_key)(self._logfile)
        except Exception as e:
            self._parameters.disable_step(step_idx)
            self._logfile.print_message(MSG_ANN_DISABLED.format(annotation_key, str(e)))
            print(str(e))
            return None

        self._fix_ann_options(annotation_key, auto_annot)
        self._fix_ann_extensions(auto_annot)
        # Load language resources
        if self._progress:
            self._progress.set_text(MSG_LOAD_RESOURCES)
        step = self._parameters.get_step(step_idx)
        try:
            auto_annot.load_resources(*step.get_langresource(), lang=step.get_lang())
        except Exception as e:
            self._parameters.disable_step(step_idx)
            self._logfile.print_message(MSG_ANN_DISABLED.format(annotation_key, str(e)))
            logging.warning(MSG_ANN_DISABLED)
            return None

        return auto_annot

    # -----------------------------------------------------------------------

    def _fix_ann_options(self, annotation_key: str, auto_annot: sppasBaseAnnotation) -> None:
        """Set the options to an automatic annotation.

        :param annotation_key: (str) Key of an annotation
        :param auto_annot: (sppasBaseAnnotation)

        """
        # Find the index of this annotation
        step_idx = self._parameters.get_step_idx(annotation_key)

        # Get options from the parameters
        options = self._parameters.get_options(step_idx)

        # Set options to the automatic annotation
        if len(options) > 0:
            auto_annot.fix_options(options)

    # -----------------------------------------------------------------------

    def _fix_ann_extensions(self, auto_annot: sppasBaseAnnotation) -> None:
        """Set the output extensions to an automatic annotation.

        :param auto_annot: (sppasBaseAnnotation)

        """
        for out_format in sppasFiles.OUT_FORMATS:
            # Get the output extension defined in the parameters
            ext = self._parameters.get_output_extension(out_format)
            # Set this output extension to the annotation instance
            auto_annot.set_out_extension(ext, out_format)

    # -----------------------------------------------------------------------

    def _run_annotation(self, annotation_key: str) -> int:
        """The generic solution to run any automatic annotation.

        :param annotation_key: (str) Key of an annotation
        :return: (int) number of files processed successfully

        """
        # Create the annotation instance
        a = self.__create_ann_instance(annotation_key)
        if a is None:
            self._logfile.print_message("Annotation is un-available. "
                                        "No files processed.", indent=0)
            return 0

        # Fix the list of input files to be processed
        self._logfile.print_message(MSG_GET_FILES, indent=0)
        files_to_process = self.get_annot_files(a)
        if len(files_to_process) == 0:
            self._logfile.print_message(MSG_NO_FILE, indent=1)
        elif len(files_to_process) == 1:
            self._logfile.print_message(MSG_ONE_FILE, indent=1)
        else:
            self._logfile.print_message(MSG_N_FILES.format(len(files_to_process)), indent=1)

        # Run the automatic annotation on all the listed files
        out_files = a.batch_processing(files_to_process, self._progress)

        # Add newly created files to the workspace
        self._parameters.add_to_workspace(out_files)
        self.__out_files.extend(out_files)
        return len(out_files)

    # -----------------------------------------------------------------------
    # Manage annotations:
    # -----------------------------------------------------------------------

    def _merge(self) -> None:
        """Merge all annotated files."""
        self._logfile.print_separator()
        self._logfile.print_message("Merge files", indent=0)
        self._logfile.print_separator()
        if self._progress:
            self._progress.set_header("Merge annotations in a file")
            self._progress.update(0, "")

        # get the default output extension of any annotation of type ANNOT.
        output_format = sppasFiles.get_default_extension("ANNOT_ANNOT")

        # Get the list of checked roots
        wkp = self._parameters.get_workspace()
        roots = wkp.get_fileroot_from_state(States().CHECKED) + wkp.get_fileroot_from_state(States().AT_LEAST_ONE_CHECKED)
        if len(roots) == 0:
            return
        total = len(roots)

        for i, root in enumerate(roots):
            nb_files = 0
            trs = sppasTranscription()
            self._logfile.print_message("Merge checked files with root: " + root.id, indent=1)
            if self._progress:
                self._progress.set_text(os.path.basename(root.id) + " (" + str(i+1) + "/" + str(total)+")")

            for fn in root:
                if root.pattern(fn.id) == "-merge":
                    continue
                is_expected = False
                for e in sppasFiles.get_informat_extensions("ANNOT_ANNOT"):
                    if fn.get_extension().lower() == e.lower():
                        is_expected = True
                        break
                if is_expected is True:
                    if fn.get_state() == States().CHECKED:
                        nb = self.__add_trs(trs, fn.id)
                        if nb > 0:
                            self._logfile.print_message("[   ADD   ] "+fn.get_name()+" "+fn.get_extension(), indent=2)
                            nb_files += nb
                        else:
                            # An error occurred
                            self._logfile.print_message(fn.get_name()+" "+fn.get_extension(), indent=2, status=-1)
                else:
                    # Ignore this file: not checked
                    self._logfile.print_message(fn.get_name() + " " + fn.get_extension(), indent=2, status=2)

            if nb_files > 1:
                try:
                    # Add the information tier, except if all the tiers are empty
                    min_loc = trs.get_min_loc()
                    max_loc = trs.get_max_loc()
                    if min_loc is not None and max_loc is not None:
                        info_tier = sppasMetaInfoTier(trs)
                        tier = info_tier.create_time_tier(min_loc.get_midpoint(), max_loc.get_midpoint())
                        trs.append(tier)
                    # Save merged file
                    out_file = root.id + "-merge" + output_format
                    parser = sppasTrsRW(out_file)
                    parser.write(trs)
                    self._logfile.print_message(out_file, indent=1, status=0)
                    self._parameters.add_to_workspace([out_file])
                    self.__out_files.append(out_file)
                except Exception as e:
                    self._logfile.print_message(str(e), indent=1, status=-1)
            else:
                self._logfile.print_message("Not enough files.", indent=2, status=0)

            if self._progress:
                self._progress.set_fraction(float((i+1))/float(total))
            self._logfile.print_newline()

            # Python should do it
            del trs

        if self._progress:
            self._progress.update(1, "Completed.")
            # self._progress.set_header("")

    # -----------------------------------------------------------------------
    # Manage files:
    # -----------------------------------------------------------------------

    def get_annot_files(self, annotation: sppasBaseAnnotation) -> list:
        """Search for files of the workspace to be annotated by the given ann.

        If the annotation requires the files of two roots, both of them must
        have at least one file.

        :param annotation: (sppasBaseAnnotation) Annotation instance
        :raises: TypeError: The patterns are not a list, or not as many as the extensions
        :return: (list) File names matching patterns and extensions

        """
        # Get the list of checked roots of the workspace.
        wkp = self._parameters.get_workspace()
        roots = wkp.get_fileroot_from_state(States().CHECKED) + wkp.get_fileroot_from_state(States().AT_LEAST_ONE_CHECKED)
        if len(roots) == 0:
            logging.info("None of the roots is checked in the workspace.")
            return []

        # Get the list of patterns and the list of extensions
        all_patterns = annotation.get_input_patterns()
        all_extensions = annotation.get_input_extensions()

        if isinstance(all_patterns, (list, tuple)) is False:
            raise TypeError("A list of patterns was expected")
        # We should have the same number of patterns than extensions
        if len(all_patterns) != len(all_extensions):
            raise TypeError("List lengths differ: {:d} != {:d}".format(len(all_patterns), len(all_extensions)))

        files = list()
        types = annotation.get_types()
        for root in roots:
            # Search for the files: 0 or 1 for each defined -pattern.extension
            founded_files = self.__search_for_files(root.id, all_patterns, all_extensions)
            if len(founded_files) > 0:
                if len(types) == 0 or "STANDALONE" in types:
                    files.append(founded_files)

                if "SPEAKER" in types:
                    other_files = self.__search_for_other_files(wkp, root, "SPEAKER", all_patterns, all_extensions)
                    for other_root_id in other_files:
                        if len(other_files[other_root_id]) > 0:
                            files.append((founded_files, other_files[other_root_id]))

                if "INTERACTION" in types:
                    other_files = self.__search_for_other_files(wkp, root, "INTERACTION", all_patterns, all_extensions)
                    for other_root_id in other_files:
                        if len(other_files[other_root_id]) > 0:
                            files.append((founded_files, other_files[other_root_id]))

        return files

    # ------------------------------------------------------------------------

    @staticmethod
    def _get_filename(rootname: str, extensions: list) -> str | None:
        """Return a filename corresponding to one of extensions.

        :param rootname: (str) input file name
        :param extensions: (list) the expected extensions
        :return: (str|None) name of the first existing file with an expected extension

        """
        #base_name = os.path.splitext(filename)[0]
        for ext in extensions:
            ext_filename = rootname + ext
            new_filename = sppasFileUtils(ext_filename).exists()
            if new_filename is not None and os.path.isfile(new_filename):
                return new_filename

        logging.warning("No file is matching the root {:s} with one of: {}".format(rootname, extensions))
        return None

    # ------------------------------------------------------------------------

    def __search_for_files(self, root_id: str, all_patterns: list, all_extensions: list) -> list:
        """Search for the files: 0 or 1 for each defined -pattern.extension.

        :param root_id: (str) Identifier of a root
        :param all_patterns: (list of str) Patterns of the input files
        :param all_extensions: (list of list) Extensions of each pattern
        :return: (list of str) File names

        """
        founded_files = list()
        for pattern, extensions in zip(all_patterns, all_extensions):
            # Create a list with the pattern followed by each possible extension
            if len(pattern) > 0:
                # pat_ext = [pattern + self._parameters.get_output_format()]
                pat_ext = list()
                for e in extensions:
                    pat_ext.append(pattern + e)
            else:
                pat_ext = extensions
            new_file = sppasAnnotationsManager._get_filename(root_id, pat_ext)
            if new_file is not None:
                founded_files.append(new_file)
        return founded_files

    # ------------------------------------------------------------------------

    def __search_for_other_files(self, wkp: sppasWorkspace, root: FileRoot, ann_type: str, all_patterns: list,
                                 all_extensions: list) -> dict:
        """Search for the files in the references if SPEAKER/INTERACTIONS.

        :param wkp: (sppasWorkspace) The workspace with the files
        :param root: (FileRoot) The root to get the references
        :param ann_type: (str) Type of the references: SPEAKER or INTERACTION
        :param all_patterns: (list of str) Patterns of the input files
        :param all_extensions: (list of list) Extensions of each pattern
        :return: (dict) key=identifier of a root, value=list of file names

        """
        other_files = dict()
        for ref in root.get_references():
            if ref.get_type() == ann_type:
                for fr in wkp.get_fileroot_with_ref(ref):
                    if fr.id != root.id:
                        other_files[fr.id] = self.__search_for_files(fr.id, all_patterns, all_extensions)

        return other_files

    # ------------------------------------------------------------------------

    def __add_trs(self, trs: sppasTranscription, trs_inputfile: str) -> int:
        """Add the content of an annotated file to a transcription.

        :param trs: (sppasTranscription) The one to add the tiers and the metadata
        :param trs_inputfile: (str) Name of the file to read
        :return: (int) 1, or 0 if the file can't be read

        """
        try:
            parser = sppasTrsRW(trs_inputfile)
            trs_input = parser.read(trs_inputfile)
        except Exception:
            return 0

        # Add tiers
        for tier in trs_input:
            already_in = False
            if trs.is_empty() is False:
                tier_name = tier.get_name()
                for t in trs:
                    if t.get_name() == tier_name:
                        already_in = True
            if already_in is False:
                trs.append(tier)

        # Add metadata
        for key in trs_input.get_meta_keys():
            if trs.get_meta(key, default=None) is None:
                trs.set_meta(key, trs_input.get_meta(key))

        # TODO: Add media in merged trs

        # TODO: Add controlled vocab in merged trs

        # TODO: Add hierarchy links in merged trs

        return 1
