# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.calculus.stats.linear_fct.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Linear functions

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

A linear function from the real numbers to the real numbers is a function
whose graph - in Cartesian coordinates with uniform scales, is a line in
the plane.

The equation y = ax + b is referred to as the slope-intercept form of a
linear equation.

"""

from __future__ import annotations
import math

# ---------------------------------------------------------------------------


def slope(p1: tuple, p2: tuple) -> float:
    """Estimate the slope between 2 points.

    The slope of a vertical line is not defined: 0 is returned.

    :param p1: (tuple) first point as (x1, y1)
    :param p2: (tuple) second point as (x2, y2)
    :return: (float)

    """
    x1 = float(p1[0])
    y1 = float(p1[1])
    x2 = float(p2[0])
    y2 = float(p2[1])

    # test values (p1 and p2 must be different)
    if x1 == x2:
        return 0.

    x_diff = x2 - x1
    y_diff = y2 - y1

    return y_diff / x_diff

# ---------------------------------------------------------------------------


def intercept(p1: tuple, p2: tuple) -> float:
    """Estimate the intercept between 2 points.

    :param p1: (tuple) first point as (x1, y1)
    :param p2: (tuple) second point as (x2, y2)
    :return: (float)

    """
    a = slope(p1, p2)
    b = float(p2[1]) - (a * float(p2[0]))

    return b

# ---------------------------------------------------------------------------


def slope_intercept(p1: tuple, p2: tuple) -> tuple:
    """Return the slope and the intercept.

    :param p1: (tuple) first point as (x1, y1)
    :param p2: (tuple) second point as (x2, y2)
    :return: (tuple) slope, intercept

    """
    a = slope(p1, p2)
    # if a == 0.:
        # we should raise a warning
        # return 0., 0.
    b = float(p2[1]) - (a * float(p2[0]))

    return a, b

# ---------------------------------------------------------------------------


def linear_fct(x: float, a: float, b: float) -> float:
    """Return f(x) of the linear function f(x) = ax + b.

    :param x: (float) X-coord
    :param a: (float) slope
    :param b: (float) intercept
    :return: (float) Y-coord

    """
    x = float(x)
    a = float(a)
    b = float(b)
    return (a * x) + b

# ---------------------------------------------------------------------------


def reflect_point_from_points(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> tuple:
    """Reflect a point (px, py) across the line passing through 2 points.

    x1, y1, x2, y2 -- Coordinates of two points defining the reflection axis.

    :param px: (int or float) x-axes coordinate of the point to reflect
    :param py: (int or float) y-axes coordinate of the point to reflect
    :param x1: (int or float) x-axes coordinate of the 1st point defining the reflection axis
    :param y1: (int or float) y-axes coordinate of the 1st point defining the reflection axis
    :param x2: (int or float) x-axes coordinate of the 2nd point defining the reflection axis
    :param y2: (int or float) y-axes coordinate of the 2nd point defining the reflection axis
    :raises: ZeroDivisionError: The two points of the reflection axis are the same
    :return: (tuple) Reflected point coordinates

    """
    # Line equation coefficients: ax + by + c = 0
    a = y2 - y1
    b = x1 - x2
    c = x2 * y1 - x1 * y2

    # Compute reflected point
    factor = 2 * (a * px + b * py + c) / (a**2 + b**2)
    xr = px - factor * a
    yr = py - factor * b

    return xr, yr

# ---------------------------------------------------------------------------


def reflect_point(px: float, py: float, slope: float, intercept: float) -> tuple:
    """Reflect a point (px, py) across the line y = slope * x + intercept.

    :param px: (int or float) x-axes coordinate of the point to reflect
    :param py: (int or float) y-axes coordinate of the point to reflect
    :param slope: (float) Slope of the reflection axis
    :param intercept: (float) Y-intercept of the reflection axis
    :return: (tuple) Reflected point coordinates

    """
    # Line equation coefficients: ax + by + c = 0
    a = slope
    b = -1
    c = intercept

    # Compute reflected point
    factor = 2 * (a * px + b * py + c) / (a**2 + b**2)
    xr = px - factor * a
    yr = py - factor * b

    return xr, yr

# ---------------------------------------------------------------------------


def ylinear_fct(y: float, a: float, b: float) -> float:
    """Return x of the linear function y = ax + b.

    :param y: (float) Y-coord
    :param a: (float) slope
    :param b: (float) intercept
    :raises: ZeroDivisionError: The slope is 0
    :return: (float) X-coord

    """
    y = float(y)
    a = float(a)
    b = float(b)
    return (y - b) / a

# ---------------------------------------------------------------------------


def linear_values(delta: float, p1: tuple, p2: tuple, rounded: int = 6) -> list:
    """Estimate the values between 2 points, step-by-step.

    Two different points p1=(x1,y1) and p2=(x2,y2) determine a line. It is
    enough to substitute two different values for 'x' in the linear function
    and determine 'y' for each of these values.

        a = (y2 − y1) / (x2 − x1)    <= slope
        b = y1 - a * x1              <= intercept

    Values for p1 and p2 are added into the result.

    :param delta: (float) Step range between values, negative if x2 < x1
    :param p1: (tuple) first point as (x1, y1)
    :param p2: (tuple) second point as (x2, y2)
    :param rounded: (int) Number of decimal places of the returned values
    :raises: ValueError: No step of delta goes from p1 to p2
    :raises: MemoryError: Too many values have to be returned
    :return: (list) all the y float values, including the ones of p1 and p2

    """
    delta = float(delta)
    # linear function parameters
    a, b = slope_intercept(p1, p2)

    x1 = float(p1[0])
    x2 = float(p2[0])
    if delta == 0. or (x2 - x1) / delta < 0.:
        raise ValueError("No step of {:f} goes from {:f} to {:f}.".format(delta, x1, x2))

    # number of values to add in the array. The rounding error of the division
    # must not add a value: 0.07 / 0.01 is 7.000000000000001.
    nb_deltas = (x2 - x1) / delta
    if math.isclose(nb_deltas, round(nb_deltas), rel_tol=0., abs_tol=0.000001) is True:
        nb_deltas = round(nb_deltas)
    steps = int(math.ceil(nb_deltas)) + 1
    array = [0.] * steps

    # values to add in the array, from p1 to previous-p2
    for step in range(1, steps):
        x = (step*delta) + x1
        y = linear_fct(x, a, b)
        array[step] = round(y, rounded)

    # first and last values (i.e. p1 and p2)
    y = linear_fct(x1, a, b)
    array[0] = round(y, rounded)
    y = linear_fct(x2, a, b)
    array[-1] = round(y, rounded)

    return array
