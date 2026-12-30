#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
:filename: sppas.bin.formants.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Run the Formants estimator(s) on phonemes' intervals.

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

import logging
import sys
import os
from argparse import ArgumentParser

PROGRAM = os.path.abspath(__file__)
SPPAS = os.path.dirname(os.path.dirname(os.path.dirname(PROGRAM)))
sys.path.append(SPPAS)

from sppas.core.config import sg
from sppas.core.config import lgs
from sppas.core import sppasPythonFeatureError
from sppas.src.annotations import sppasFormants
from sppas.src.annotations import sppasParam
from sppas.src.annotations import sppasFiles
from sppas.src.annotations import sppasAnnotationsManager
from sppas.src.wkps import sppasWkpRW

# ---------------------------------------------------------------------------


def get_args_from_cmd(parameters, ann_step_idx):
    """Get args from the command-line interface with ArgumentParser.

    The arguments of the options of the annotation are added to the ones of
    the files, so the parser requires the annotation parameters.

    :param parameters: (sppasParam) Parameters of the annotations
    :param ann_step_idx: (int) Index of the activated annotation
    :return: (Namespace) The parsed arguments

    """
    ann_options = parameters.get_options(ann_step_idx)
    parser = ArgumentParser(
        usage="%(prog)s [files] [options]",
        description=
        parameters.get_step_name(ann_step_idx) + ": " +
        parameters.get_step_descr(ann_step_idx),
        epilog="This program is part of {:s} version {:s}. {:s}. Contact the "
               "author at: {:s}".format(sg.__name__, sg.__version__,
                                        sg.__copyright__, sg.__contact__)
    )

    parser.add_argument(
        "--quiet",
        action='store_true',
        help="Disable the verbosity")

    parser.add_argument(
        "--log",
        metavar="file",
        help="Filename of the Procedure Outcome Report (default: None)")

    # Add arguments for input/output files
    # ------------------------------------

    group_io = parser.add_argument_group('Files (manual)')

    group_io.add_argument(
        "-i",
        metavar="file",
        help='Input wav file name.')

    group_io.add_argument(
        "-t",
        metavar="file",
        help='Input annotated file name.')

    group_io.add_argument(
        "-o",
        metavar="file",
        help='Annotated file with F1/F2 formants values '
             '(default: None)')

    group_wkp = parser.add_argument_group('Files (auto)')

    group_wkp.add_argument(
        "-W",
        metavar="wkp",
        help='Workspace filename')

    group_wkp.add_argument(
        "-I",
        metavar="file",
        action='append',
        help='Input filename or folder (append).')

    group_wkp.add_argument(
        "-e",
        metavar=".ext",
        default=parameters.get_output_extension("ANNOT"),
        choices=sppasFiles.get_outformat_extensions("ANNOT_ANNOT"),
        help='Output file extension. One of: {:s}'
             ''.format(" ".join(sppasFiles.get_outformat_extensions("ANNOT_ANNOT"))))

    # Add arguments from the options of the annotation
    # ------------------------------------------------

    group_opt = parser.add_argument_group('Options')

    for opt in ann_options:
        group_opt.add_argument(
            "--" + opt.get_key(),
            type=opt.type_mappings[opt.get_type()],
            default=opt.get_value(),
            help=opt.get_text() + " (default: {:s})"
                                  "".format(opt.get_untypedvalue()))

    # Force to print help if no argument is given then parse
    # ------------------------------------------------------

    if len(sys.argv) <= 1:
        sys.argv.append('-h')

    args = parser.parse_args()

    # Mutual exclusion of inputs
    # --------------------------

    if args.i and args.W:
        parser.error("argument -W: not allowed with argument -i")

    if args.i and args.I:
        parser.error("argument -I: not allowed with argument -i")


    # Required combinations of inputs
    # -------------------------------

    if args.i and not args.t:
        parser.error("option -t is required with option -i")

    return args

# ---------------------------------------------------------------------------


def print_formants(trs):
    """Print the estimated values of each formant on stdout.

    The tier of a formant is storing one value for each of the methods which
    estimated it, so the values are separated by a pipe. The tiers don't have
    the same number of annotations: a formant which was not estimated in an
    interval is not printed.

    :param trs: (sppasTranscription) The result of the annotation

    """
    tiers = list()
    for tier in trs:
        if tier.get_name().startswith("F") is True and "-" not in tier.get_name():
            tiers.append(tier)

    # Gather the values of all the formants of an interval
    phonemes = dict()
    formants_values = dict()
    for tier in tiers:
        for ann in tier:
            interval = (ann.get_lowest_localization().get_midpoint(),
                        ann.get_highest_localization().get_midpoint())
            label = ann.get_labels()[0]
            if interval not in phonemes:
                phonemes[interval] = str(label.get_key())
                formants_values[interval] = list()
            formants_values[interval].append("{:s}={:s}".format(
                tier.get_name(), "|".join([tag.get_content() for tag, score in label])))

    for interval in sorted(phonemes):
        print("{:.3f} {:.3f} {:s} {:s}".format(
            interval[0], interval[1], phonemes[interval], " ".join(formants_values[interval])))

# ---------------------------------------------------------------------------


def formants():

    # Try to instantiate.
    try:
        ann = sppasFormants(log=None)
    except sppasPythonFeatureError as e:
        print(str(e))
        sys.exit(-1)

    # -----------------------------------------------------------------------
    # Fix initial annotation parameters
    # -----------------------------------------------------------------------

    parameters = sppasParam([ann.get_config_filename()])
    ann_step_idx = parameters.activate_annotation("formants")

    args = get_args_from_cmd(parameters, ann_step_idx)

    # -----------------------------------------------------------------------
    # The automatic annotation is here:
    # -----------------------------------------------------------------------

    # Redirect all messages to logging
    # --------------------------------

    if args.quiet:
        lgs.set_log_level(30)

    # Get options from arguments
    # --------------------------

    arguments = vars(args)
    for a in arguments:
        if a not in ('W', 'i', 'o', 't', 'I', 'e', 'quiet', 'log'):
            parameters.set_option_value(ann_step_idx, a, arguments[a])

    if args.i:

        # Perform the annotation on a single file
        # ---------------------------------------

        ann = sppasFormants(log=None)
        ann.fix_options(parameters.get_options(ann_step_idx))
        if args.o:
            ann.run((args.i, args.t), output=args.o)
        else:
            trs = ann.run((args.i, args.t))
            if not args.quiet:
                print_formants(trs)

    elif args.W or args.I:

        # Fix input files
        # ---------------

        if args.W:
            wp = sppasWkpRW(args.W)
            wkp = wp.read()
            parameters.set_workspace(wkp)

        if args.I:
            for f in args.I:
                parameters.add_to_workspace(os.path.abspath(f))
                logging.info("File {:s} added to the workspace.".format(f))

        # Perform the annotation on a set of files
        # ----------------------------------------

        # Fix the output file extension
        parameters.set_output_extension(args.e, "ANNOT")
        parameters.set_report_filename(args.log)

        # Perform the annotation
        process = sppasAnnotationsManager()
        process.annotate(parameters)

    else:

        if not args.quiet:
            logging.info("No file was given to be annotated. Nothing to do!")

# ---------------------------------------------------------------------------


if __name__ == "__main__":
    formants()
