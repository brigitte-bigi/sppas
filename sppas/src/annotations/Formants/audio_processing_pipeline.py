"""
:filename: sppas.src.annotations.Formants.audio_processing_pipeline.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Customizable pipeline of audio processing.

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
import logging
import numpy as np

from audioopy import AudioConverter
from audioopy import AudioFrames

# ---------------------------------------------------------------------------
# Processing steps (each as a class with `apply()` method)
# ---------------------------------------------------------------------------


class Resampler:
    """Resample audio to a target sample rate.

    """

    def __init__(self, target_sr: int) -> None:
        """Create a Resampler instance.

        :param target_sr: (int) The sample rate to resample to, in Hz

        """
        self._target_sr = target_sr

    # -----------------------------------------------------------------------

    def get_target_sr(self) -> int:
        """Return the sample rate the signal is resampled to.

        :return: (int) Sample rate, in Hz

        """
        return self._target_sr

    # -----------------------------------------------------------------------

    def apply(self, frames: bytes, orig_sr: int, sampwidth: int = 2) -> tuple:
        """Resample the frames if needed.

        :param frames: (bytes) Audio segment.
        :param orig_sr: (int) Original sample rate.
        :param sampwidth: (int) Sample width in bytes.
        :return: (bytes, int) Resampled frames and new sample rate.

        """
        if orig_sr == self._target_sr:
            return frames, orig_sr

        resampled = AudioFrames(frames, sampwidth).resample_poly(orig_sr, self._target_sr)
        return resampled, self._target_sr

# ---------------------------------------------------------------------------


class PreEmphasizer:
    """Apply high-pass pre-emphasis filter."""

    def __init__(self, coeff: float = 0.97) -> None:
        """Create a PreEmphasizer instance.

        :param coeff: (float) Coefficient of the filter

        """
        self._coeff = coeff

    def apply(self, frames: bytes, sampwidth: int = 2) -> bytes:
        """Apply pre-emphasis filter.

        :param frames: (bytes) Audio segment.
        :param sampwidth: (int) Sample width in bytes.
        :return: (bytes) Emphasized frames.

        """
        return AudioFrames(frames, sampwidth).pre_emphasis(self._coeff)

# ---------------------------------------------------------------------------


class HammingWindow:
    """Apply a Hamming window to the frames.

    This class is intended as a processing step in an audio pipeline,
    preparing the signal for spectral analysis or LPC estimation.

    """

    def apply(self, frames: bytes, sampwidth: int = 2) -> bytes:
        """Return the windowed frames using a Hamming window.

        :param frames: (bytes) Audio segment to window.
        :param sampwidth: (int) Sample width in bytes.
        :return: (bytes) Windowed frames.

        """
        return AudioFrames(frames, sampwidth).hamming()

# ---------------------------------------------------------------------------


class RmsComputer:
    """Compute RMS energy of frames.

    """

    def apply(self, frames: bytes, sampwidth: int = 2) -> float:
        """Return root mean square energy.

        :param frames: (bytes) Audio segment.
        :param sampwidth: (int) Sample width in bytes.
        :raises: TypeError: The given frames are not bytes.
        :raises: ValueError: There is no frame.
        :return: (float) RMS value.

        """
        if type(frames) is not bytes:
            raise TypeError("frames must be bytes. Got {} instead.".format(str(type(frames))))
        if len(frames) == 0:
            raise ValueError("The RMS value of an empty segment can't be computed.")

        samples = AudioConverter.unpack_data(frames, sampwidth)
        signal = np.asarray(samples, dtype=np.float64)
        return round(float(np.sqrt(np.mean(np.square(signal)))), 2)

# ---------------------------------------------------------------------------
# Orchestrator: AudioPipeline
# ---------------------------------------------------------------------------


class AudioProcessingPipeline:
    """Pipeline to apply audio transformations in sequence.

    The steps are applied to 32 bits frames, whatever the sample width of the
    audio segment: the rounding of the samples by each step is negligible.

    """

    # Sample width of the frames the steps are applied to, in bytes.
    __STEPS_SAMPWIDTH = 4

    # The amplitude is divided by this value before the steps are applied.
    # The re-sampling and the pre-emphasis can increase the highest samples:
    # the ones of a full-scale audio would be truncated.
    __HEADROOM = 4.

    # -----------------------------------------------------------------------

    def __init__(self, steps: list) -> None:
        """Initialize the pipeline with a list of processing steps.

        :param steps: (list) List of step instances with `.apply(...)` method.
        :raises: TypeError: If any step is not callable via .apply.

        """
        for step in steps:
            if not hasattr(step, "apply") or not callable(step.apply):
                raise TypeError(f"Pipeline step {step.__class__.__name__} "
                                f"must define an 'apply' method.")
        self._steps = steps

    # -----------------------------------------------------------------------

    def get_target_sr(self) -> int:
        """Return the sample rate the pipeline is resampling to, or zero.

        :return: (int) Target sample rate of the resampling step

        """
        for step in self._steps:
            if isinstance(step, Resampler) is True:
                return step.get_target_sr()

        return 0

    # -----------------------------------------------------------------------

    @staticmethod
    def frames_2_array(frames: bytes, sampwidth: int) -> np.ndarray:
        """Convert frames into an array of samples.

        :param frames: (bytes) Raw audio frames
        :param sampwidth: (int) Sample width, in bytes
        :return: (np.ndarray) 1-D array of the samples

        """
        samples = AudioConverter.unpack_data(frames, sampwidth)
        signal = np.asarray(samples, dtype=np.float32).flatten()
        return signal

    # -----------------------------------------------------------------------

    def run(self, frames: bytes, sampwidth: int, orig_sr: int, *args, **kwargs) -> tuple:
        """Execute the pipeline with safety checks.

        :param frames: (bytes) Raw audio segment.
        :param sampwidth: (int) Sample width in bytes.
        :param orig_sr: (int) Original sample rate.
        :raises: TypeError, ValueError: If arguments are malformed.
        :return: (tuple) (processed_signal, final_sr, rms_value)

        """
        if type(frames) is not bytes or len(frames) == 0:
            raise TypeError("frames must be non-empty bytes.")

        if type(sampwidth) is not int or sampwidth <= 0:
            raise ValueError("sampwidth must be a strictly positive integer.")

        if type(orig_sr) is not int or orig_sr <= 0:
            raise ValueError("orig_sr must be a strictly positive integer.")

        rms = 0.
        for step in self._steps:
            if isinstance(step, RmsComputer) is True:
                rms = RmsComputer().apply(frames, sampwidth)
                break

        # Convert the segment into the frames the steps are applied to
        steps_width = AudioProcessingPipeline.__STEPS_SAMPWIDTH
        gain = 2. ** (8 * (steps_width - sampwidth)) / AudioProcessingPipeline.__HEADROOM
        signal = self.frames_2_array(frames, sampwidth) * gain
        steps_frames = signal.astype("<i4").tobytes()

        sr = orig_sr
        for step in self._steps:
            if isinstance(step, Resampler) is True:
                steps_frames, sr = step.apply(steps_frames, orig_sr, steps_width)

            elif isinstance(step, PreEmphasizer) is True:
                steps_frames = step.apply(steps_frames, steps_width)

            elif isinstance(step, HammingWindow) is True:
                steps_frames = step.apply(steps_frames, steps_width)

            elif isinstance(step, RmsComputer) is True:
                pass

            else:
                logging.error(f"Step {step.__class__.__name__} is not supported.")

        # Restore the amplitude of the audio segment
        signal = np.frombuffer(steps_frames, dtype="<i4") / gain

        return signal, sr, rms
