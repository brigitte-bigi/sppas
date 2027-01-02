"""
:filename: annotations.Align.models.acm.channelmfcc.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Estimate MFCC with HCopy.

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

Requires HTK to be installed.

Mel-frequency cepstrum (MFC) is a representation of the short-term power
spectrum of a sound, based on a linear cosine transform of a log power
spectrum on a nonlinear mel scale of frequency.

MFCCs are commonly derived as follows:

    1. Take the Fourier transform of (a windowed excerpt of) a signal.
    2. Map the powers of the spectrum obtained above onto the mel scale, using triangular overlapping windows.
    3. Take the logs of the powers at each of the mel frequencies.
    4. Take the discrete cosine transform of the list of mel log powers, as if it were a signal.
    5. The MFCCs are the amplitudes of the resulting spectrum.

"""

from __future__ import annotations
import subprocess

from sppas.core.config import sppasExecProcess
from audioopy import Channel

# ---------------------------------------------------------------------------


class sppasChannelMFCC(object):
    """A channel MFCC extractor class.

    """

    def __init__(self, channel: Channel | None = None) -> None:
        """Create a sppasChannelMFCC instance.

        :param channel: (Channel|None) The channel to work on. Currently not used...!!!

        """
        self._channel = channel

    # ----------------------------------------------------------------------

    def hcopy(self, wavconfigfile: str, scpfile: str) -> bool:
        """Create MFCC files from features described in the config file.

        Requires HCopy to be installed.

        :param wavconfigfile: (str) Name of the file with the features
        :param scpfile: (str) Name of the file with the list of audio and mfcc files
        :return: (bool) False if HCopy is not installed or if it failed

        """
        if sppasExecProcess().test_command("HCopy") is False:
            return False

        try:
            subprocess.check_call(["HCopy", "-T", "0",
                                   "-C", wavconfigfile,
                                   "-S", scpfile])
        except subprocess.CalledProcessError:
            return False

        return True

    # ----------------------------------------------------------------------

    def evaluate(self, features) -> None:
        """Evaluate MFCC of the given channel.

        :param features: Not used, the method is not implemented
        :raises: NotImplementedError: The method is not implemented

        """

        raise NotImplementedError
