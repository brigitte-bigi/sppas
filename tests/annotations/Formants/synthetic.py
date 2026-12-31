# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.Formants.synthetic.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Synthetic audio signals to test the estimation of formants.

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

    ---------------------------------------------------------------------

"""

import math
import random
import struct
import wave

# ---------------------------------------------------------------------------

# Bandwidth of each of the formants of a vowel, in Hz.
BANDWIDTHS = (60, 80, 110, 140)

# ---------------------------------------------------------------------------


def create_vowel(formants, duration, amplitude=0.5, rate=16000):
    """Return the samples of a vowel, ranging [-1; 1].

    A pulse train at 120Hz is filtered by one resonator for each formant.
    Neither numpy nor scipy is used, so that the signal does not depend on
    the libraries.

    :param formants: (tuple) Frequencies of the formants, in Hz
    :param duration: (float) Duration in seconds
    :param amplitude: (float) Highest absolute value of the samples
    :param rate: (int) Sample rate, in Hz
    :return: (list of float)

    """
    signal = [0.] * int(duration * rate)
    for i in range(0, len(signal), rate // 120):
        signal[i] = 1.

    for frequency, bandwidth in zip(formants, BANDWIDTHS):
        radius = math.exp(-math.pi * bandwidth / rate)
        cosine = 2. * radius * math.cos(2. * math.pi * frequency / rate)
        previous = 0.
        before = 0.
        for i in range(len(signal)):
            signal[i] = signal[i] + (cosine * previous) - (radius * radius * before)
            before = previous
            previous = signal[i]

    highest = max([abs(value) for value in signal])

    return [amplitude * value / highest for value in signal]

# ---------------------------------------------------------------------------


def create_noise(duration, amplitude=0.0005, rate=16000):
    """Return the samples of a noise, always the same one.

    :param duration: (float) Duration in seconds
    :param amplitude: (float) Standard deviation of the samples
    :param rate: (int) Sample rate, in Hz
    :return: (list of float)

    """
    generator = random.Random(1)

    return [amplitude * generator.gauss(0., 1.) for _ in range(int(duration * rate))]

# ---------------------------------------------------------------------------


def to_frames(signal, sampwidth=2):
    """Return the frames of the given samples.

    :param signal: (list of float) Samples ranging [-1; 1]
    :param sampwidth: (int) Sample width in bytes: 1, 2 or 4
    :return: (bytes)

    """
    samples = [int(value * (2 ** (8 * sampwidth - 1) - 1)) for value in signal]
    if sampwidth == 1:
        # The samples of 8 bits are unsigned
        return bytes([sample + 128 for sample in samples])
    if sampwidth == 2:
        return struct.pack("<%dh" % len(samples), *samples)

    return struct.pack("<%di" % len(samples), *samples)

# ---------------------------------------------------------------------------


def write_audio(filename, signal, sampwidth=2, rate=16000):
    """Write the given samples in a mono wav file.

    :param filename: (str) Name of the file to be created
    :param signal: (list of float) Samples ranging [-1; 1]
    :param sampwidth: (int) Sample width in bytes: 1, 2 or 4
    :param rate: (int) Sample rate, in Hz

    """
    with wave.open(filename, "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(sampwidth)
        audio.setframerate(rate)
        audio.writeframes(to_frames(signal, sampwidth))
