# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.Momel.anchor.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Data structure of an anchor of Momel.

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


class Anchor(object):
    """Data structure to store a selected anchor.

    An anchor was initially called a "target". Daniel Hirst changed the name
    in 2017.

    An anchor is made of 2 or 3 values:
        - x: float : the number of the frame ; required
        - y: float ; the pitch value ; required
        - p: int   ; optional

    """

    def __init__(self):
        """Create a new Anchor instance with default values."""
        self.__x = 0.
        self.__y = 0.
        self.__p = 0

    # ------------------------------------------------------------------

    def set(self, x, y, p=0):
        """Set new values to an anchor.

        :param x: (float)
        :param y: (float)
        :param p: (int)

        """
        self.set_x(x)
        self.set_y(y)
        self.set_p(p)

    # ------------------------------------------------------------------

    def get_x(self):
        """Return the x value of an anchor."""
        return self.__x

    # ------------------------------------------------------------------

    def set_x(self, x):
        """Set a new x value to an anchor.

        :param x: (float)
        :raises: TypeError

        """
        self.__x = float(x)

    # ------------------------------------------------------------------

    def get_y(self):
        """Return the y value of an anchor."""
        return self.__y

    # ------------------------------------------------------------------

    def set_y(self, y):
        """Set a new y value to an anchor.

        :param y: (float)
        :raises: TypeError

        """
        self.__y = float(y)

    # ------------------------------------------------------------------

    def get_p(self):
        """Return the p value of an anchor."""
        return self.__p

    # ------------------------------------------------------------------

    def set_p(self, p):
        """Set a new p value to an anchor.

        :param p: (int)
        :raises: TypeError

        """
        self.__p = int(p)

    # ------------------------------------------------------------------

    x = property(get_x, set_x)
    y = property(get_y, set_y)
    p = property(get_p, set_p)

    # ------------------------------------------------------------------
    # overload
    # ------------------------------------------------------------------

    def __str__(self):
        return "(" + str(self.__x) + ", " + str(self.__y) + ")"
