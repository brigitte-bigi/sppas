"""
:filename: sppas.src.annotations.Formants.audio_segment_loader.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Extract, convert, and validate audio segments from a reader.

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
from audioopy import AudioPCM

from sppas.src.annotations.Formants.audio_processing_pipeline import AudioProcessingPipeline

# ---------------------------------------------------------------------------


class SegmentLoader:
    """Extract and process audio segments using a pipeline.

    This class loads a segment of raw frames from an audio stream,
    applies a pipeline of processing steps, and optionally filters
    out segments that are too quiet.

    :example:
    >>> loader = SegmentLoader(audio_reader, pipeline)
    >>> result = loader.load(1.0, 1.05, rms_threshold=0)
    >>> if result is not None:
    >>>     signal, sr = result

    """

    def __init__(self, audio_reader: AudioPCM, pipeline: AudioProcessingPipeline) -> None:
        """Initialize the segment loader.

        :param audio_reader: (AudioPCM) Open audio file with read/seek interface.
        :param pipeline: (AudioProcessingPipeline) Configured processing steps.
        :raises: TypeError: On invalid arguments.

        """
        if not hasattr(audio_reader, "seek") or not hasattr(audio_reader, "read_frames"):
            raise TypeError("audio_reader must implement seek() and read_frames().")

        if isinstance(pipeline, AudioProcessingPipeline) is False:
            raise TypeError("pipeline must be an instance of AudioPipeline or a subclass of AudioPipeline.")

        self._reader = audio_reader
        self._pipeline = pipeline

    # -----------------------------------------------------------------------

    def load(self, start_time: float, end_time: float, rms_threshold: float = 0.) -> tuple | None:
        """Load and preprocess the segment, or return None if too silent.

        None is also returned if the segment is out of the audio file.

        :param start_time: (float) Start of the segment in seconds.
        :param end_time: (float) End of the segment in seconds.
        :param rms_threshold: (float) Minimum RMS to consider the segment usable.
        :return: (tuple|None) The signal and its sample rate, or None if segment is silent.

        """
        # Extract segment from channel
        _frames, framerate = self.extract_segment(start_time, end_time)
        if len(_frames) == 0:
            return None

        # Run pipeline
        signal, sr, rms = self._pipeline.run(_frames, self._reader.get_sampwidth(), framerate)

        return (signal, sr) if rms > rms_threshold else None

    # -----------------------------------------------------------------------

    def is_truncated(self, start_time: float, end_time: float) -> bool:
        """Return True if a part of the segment is out of the audio file.

        :param start_time: (float) Start of the segment in seconds.
        :param end_time: (float) End of the segment in seconds.
        :return: (bool)

        """
        framerate = self._reader.get_framerate()
        if int(start_time * framerate) < 0:
            return True

        return int(end_time * framerate) > self._reader.get_nframes()

    # -----------------------------------------------------------------------

    def extract_segment(self, start_time: float, end_time: float) -> tuple:
        """Extract a signal segment from an AudioPCM-compatible object.

        Only the part of the segment which is inside the audio file is
        extracted, so there's no frame if it is entirely out of the file.

        :param start_time: (float) Start time in seconds.
        :param end_time: (float) End time in seconds.
        :return: (bytes, int) The frames and their sample rate

        """
        # Compute sample indices
        framerate = self._reader.get_framerate()
        start_frame = max(0, int(start_time * framerate))
        end_frame = min(self._reader.get_nframes(), int(end_time * framerate))
        if start_frame >= end_frame:
            return b"", framerate

        # Read raw frames
        self._reader.seek(start_frame)
        nframes = end_frame - start_frame
        frames = self._reader.read_frames(nframes)

        return frames, framerate

