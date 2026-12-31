#!/usr/bin/env python
"""
:filename: sppas.bin.momel.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Run the momel automatic annotation.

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

from sppas import sg, lgs

from sppas.src.annotations import sppasMomel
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

    group_io1 = parser.add_argument_group('Files (manual)')

    group_io1.add_argument(
        "-i",
        metavar="file",
        help='Input filename (extension: .hz or .PitchTier)')

    group_io1.add_argument(
        "-o",
        metavar="file",
        help="Output filename (default: stdout)")

    group_io2 = parser.add_argument_group('Files (auto)')

    group_io2.add_argument(
        "-W",
        metavar="wkp",
        help='Workspace filename')

    group_io2.add_argument(
        "-I",
        metavar="file",
        action='append',
        help='Input filename or folder (append).')

    group_io2.add_argument(
        "-e",
        metavar=".ext",
        default=parameters.get_output_extension("ANNOT"),
        choices=sppasFiles.get_outformat_extensions("ANNOT"),
        help='Output file extension. One of: {:s}'
             ''.format(" ".join(sppasFiles.get_outformat_extensions("ANNOT"))))

    # Add arguments from the options of the annotation
    # ------------------------------------------------

    group_opt = parser.add_argument_group('Options')

    for opt in ann_options:
        group_opt.add_argument(
            "--" + opt.get_key(),
            type=opt.type_mappings[opt.get_type()],
            default=opt.get_value(),
            help=opt.get_text()+" (default: {:s})".format(opt.get_untypedvalue()))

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

    return args

# ---------------------------------------------------------------------------


def momel():

    # ------------------------------------------------------------------------
    # Fix initial annotation parameters
    # ------------------------------------------------------------------------

    parameters = sppasParam(["momel.json"])
    ann_step_idx = parameters.activate_annotation("momel")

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
        if a not in ('W', 'i', 'o', 'I', 'e', 'quiet', 'log'):
            parameters.set_option_value(ann_step_idx, a, arguments[a])

    if args.i:

        # Perform the annotation on a single file
        # ---------------------------------------

        melodie = sppasMomel(log=None)
        melodie.fix_options(parameters.get_options(ann_step_idx))
        if args.o:
            melodie.run([args.i], output=args.o)
        else:
            trs = melodie.run([args.i])
            for a in trs[0]:
                print("{} {:f}".format(
                    a.get_location().get_best().get_midpoint(),
                    a.get_best_tag().get_typed_content()))

    elif args.W or args.I:

        # Perform the annotation on a set of files
        # ----------------------------------------

        # Fix input files
        if args.W:
            wp = sppasWkpRW(args.W)
            wkp = wp.read()
            parameters.set_workspace(wkp)

        if args.I:
            for f in args.I:
                parameters.add_to_workspace(os.path.abspath(f))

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
    momel()
