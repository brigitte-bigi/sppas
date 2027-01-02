"""
:filename: sppas.src.annotations.Formants.lpc_formants.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: LPC-based classes for F1/F2 formant estimators.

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

import numpy as np

from audioopy import AudioFrames

from .base_formants import LPCFormantEstimator

# ---------------------------------------------------------------------------
# Auto Correlation method
# ---------------------------------------------------------------------------


class AutocorrelationLPCFormantEstimator(LPCFormantEstimator):
    """Formant estimator using autocorrelation LPC and NumPy roots.

    This estimator computes LPC coefficients using the autocorrelation method,
    then estimates formants by extracting resonant frequencies from roots.

    Recommended preprocessing pipeline is AudioProcessingPipeline() with:
        - AudioResampler(target_rate=8000)
        - PreEmphasis(coefficient=0.98)
        - Windowing(duration=0.025)

    """

    def compute(self, floor_freq: float = 90., formants: tuple = (1, 2)) -> list | None:
        """Estimate the frequencies of the given formants.

        The signal is pre-emphasized, windowed, LPC-analyzed, and the
        roots of the LPC polynomial are used to compute the resonant
        frequencies. Frequencies below 90 Hz are discarded.

        :param floor_freq: (float) Minimum frequency (in Hz) to consider a peak as a valid formant. Defaults to 90 Hz.
        :param formants: (tuple) Ranks of the formants to be returned, i.e. (1, 2).
        :raises: ValueError: If LPC analysis fails or no valid roots are found.
        :return: (list|None) Estimated formant frequencies in Hz, i.e. [F1, F2].

        """
        # LPC coefficients from autocorrelation
        a, _ = self._compute_lpc_coefficients(self._signal, self._order)

        # Extract the roots and turn the resonant ones into formants
        roots = np.roots(a)
        if len(roots) == 0:
            return None

        return self._roots_to_formants(roots, floor_freq, formants)

    # -----------------------------------------------------------------------


    @staticmethod
    def _compute_lpc_coefficients(signal: np.ndarray, order: int) -> np.ndarray | tuple:
        """Compute LPC coefficients using autocorrelation and Levinson-Durbin recursion.

        :param signal: (ndarray) Windowed, pre-emphasized signal.
        :param order: (int) LPC order, typically between 10 and 16.
        :raises: ValueError: If autocorrelation length is insufficient.
        :return: (np.ndarray|tuple) LPC coefficients including leading 1.

        """
        # autocorr = np.correlate(signal, signal, mode='full')
        # autocorr = autocorr[len(autocorr) // 2:]
        #
        # if len(autocorr) <= order:
        #     raise ValueError("Autocorrelation vector too short for requested LPC order.")
        #
        # autocorr_values = autocorr[:order + 1]
        # rhs = -autocorr_values[1:]
        # toeplitz_col = autocorr_values[:-1]
        # a = solve_toeplitz((toeplitz_col, toeplitz_col), rhs)
        #
        # return np.concatenate(([1.0], a))

        a = np.zeros(order + 1)

        R = AutocorrelationLPCFormantEstimator._compute_autocorrelation(signal, order)

        e = R[0]
        if e == 0:
            return a, e

        a[0] = 1.0
        for i in range(1, order + 1):
            acc = R[i]
            for j in range(1, i):
                acc += a[j] * R[i - j]
            k = -acc / e
            a_old = a.copy()
            for j in range(1, i):
                a[j] = a_old[j] + k * a_old[i - j]
            a[i] = k
            e *= 1.0 - k * k
            if e <= 0:
                break
        return a, e

    # -----------------------------------------------------------------------

    @staticmethod
    def _compute_autocorrelation(signal: np.ndarray, order: int) -> list:
        """Return the autocorrelation of the signal, from the lag 0 to the order.

        The signal is turned into 32 bits frames. Its amplitude is increased
        in order to not lose the decimals of the samples.

        :param signal: (ndarray) Windowed, pre-emphasized signal.
        :param order: (int) LPC order, i.e. the highest lag.
        :return: (list of float) The order+1 values

        """
        highest = float(np.max(np.abs(signal)))
        if highest == 0.:
            return [0.] * (order + 1)

        gain = AudioFrames.get_maxval(4) / highest
        frames = (signal * gain).astype("<i4").tobytes()
        values = AudioFrames(frames, 4).autocorrelation(order)

        return [value / (gain * gain) for value in values]

# ---------------------------------------------------------------------------
# Burg method
# ---------------------------------------------------------------------------


class BurgLPCFormantEstimator(LPCFormantEstimator):
    """Formant estimator using Burg LPC analysis with NumPy roots.

    This estimator applies the Burg algorithm to compute LPC
    coefficients and extract F1/F2 from the roots.

    Recommended preprocessing pipeline is AudioProcessingPipeline() with:
        - AudioResampler(16000),
        - PreEmphasis(0.97),
        - Windowing(0.030)

    """

    def compute(self, floor_freq: float = 90., formants: tuple = (1, 2)) -> list | None:
        """Estimate the frequencies of the given formants.

        The signal is pre-emphasized, windowed, LPC-analyzed using
        the Burg method, and the roots of the LPC polynomial are used
        to compute resonant frequencies. Frequencies below 90 Hz are
        discarded.

        :param floor_freq: (float) Minimum frequency (in Hz) to consider as formant.
        :param formants: (tuple) Ranks of the formants to be returned, i.e. (1, 2).
        :raises: ValueError: If Burg algorithm fails or no roots are found.
        :return: (list|None) Estimated formant frequencies in Hz (float values).

        """
        a = self._compute_burg_coefficients(self._signal, self._order)
        if a is None or len(a) == 0:
            return None

        roots = np.roots(a)
        if len(roots) == 0:
            return None

        return self._roots_to_formants(roots, floor_freq, formants)

    # -----------------------------------------------------------------------

    @staticmethod
    def _compute_burg_coefficients(signal: np.ndarray, order: int) -> np.ndarray | None:
        """Compute LPC coefficients using the Burg algorithm.

        This method implements the Burg recursion, which minimizes
        forward and backward prediction errors. It is more stable
        than autocorrelation for short signals.

        :param signal: (np.ndarray) The input signal, pre-emphasized and windowed.
        :param order: (int) LPC analysis order.
        :raises: ValueError: If signal is too short.
        :return: (np.ndarray|None) LPC coefficients (leading 1 included).

        """
        # Create LPC coefficients and check signal length
        a = np.zeros(order + 1)
        n = len(signal)
        if n <= order:
            raise ValueError(f"Signal too short ({n} samples) for a Burg LPC of order {order}.")

        # Initialize LPC coefficient array with leading 1
        a[0] = 1.0

        # Initialize forward and backward prediction errors
        ef = signal[1:].copy()
        eb = signal[:-1].copy()

        # Total prediction error energy
        energy = np.dot(signal, signal) / n
        if energy <= 0.0:
            return None

        # Main Burg recursion loop
        for k in range(1, order + 1):

            # Compute reflection coefficient (minimizing error)
            num = -2.0 * np.dot(eb, ef)
            den = np.dot(ef, ef) + np.dot(eb, eb)
            if den == 0:
                # Cannot divide by zero, stop the recursion
                break
            gamma = num / den

            # Save previous coefficients before updating
            a_prev = a.copy()

            # Update LPC coefficients using the recursion formula:
            # a_j^{(i)} = a_j^{(i-1)} + k * a_{i-j}^{(i-1)} for j=1 to i-1
            for i in range(1, k):
                a[i] = a_prev[i] + gamma * a_prev[k - i]
            # Add the new coefficient at the current order
            a[k] = gamma

            # Update forward and backward errors for the next iteration
            ef, eb = ef[1:] + gamma * eb[1:], eb[:-1] + gamma * ef[:-1]

            # Update total error energy
            energy *= 1.0 - gamma ** 2
            if energy <= 0:
                break
            if energy <= 0.0:
                # Numerical instability or silence
                break

        return a


