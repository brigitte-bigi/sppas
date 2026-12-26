# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.anndata.annlabel.tagtypes.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Represent custom types of tags (point/rect)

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

from ...anndataexc import AnnDataTypeError
from ...anndataexc import AnnDataNegValueError

# ---------------------------------------------------------------------------


class sppasFuzzyPoint(object):
    """Data structure to represent a point (x,y) with a radius (r).

    The point can have an optional z coordinate, which is None if not used.

    Mainly used to represent a point in an image with a vagueness around
    the midpoint. The fuzzy point is then representing a rectangle area.
    The radius is half of the vagueness.

        + - - - - - - - - +
        |                 |
        |       (x,y)     |
        |   r    .        |
        |<------>         |
        |                 |
        + - - - - - - - - +

    Two fuzzy points are equals if their area overlaps, i.e. if the difference
    of their x and the one of their y are both lower or equal than the sum of
    their radius. Without radius, their coordinates have to be the same.
    The z is compared like x and y. A point with a z and a point without z are
    not equals.

    A point is represented by one of the strings: "(x,y)", "(x,y,r)" or
    "(x,y,z,r)". The radius is 0 in the last one if the point has no radius.

    """

    def __init__(self, coord, radius=None):
        """Create a sppasFuzzyPoint instance.

        The given coordinates of the midpoint can be a tuple of int values
        or a string representing it.

        :param coord: (int,int) x,y coords of the midpoint value.
        :param radius: (int) the radius around the midpoint.

        """
        super(sppasFuzzyPoint, self).__init__()

        self.__x = 0
        self.__y = 0
        self.__z = None
        self.__radius = None

        self.set_midpoint(coord)
        self.set_radius(radius)

    # -----------------------------------------------------------------------

    def set(self, other):
        """Set self members from another sppasFuzzyPoint instance.

        :param other: (sppasFuzzyPoint)

        """
        if isinstance(other, sppasFuzzyPoint) is False:
            raise AnnDataTypeError(other, "sppasFuzzyPoint")

        self.__radius = None
        self.set_midpoint(other.get_midpoint())
        self.set_z(other.get_z())
        self.set_radius(other.get_radius())

    # -----------------------------------------------------------------------

    def copy(self):
        """Return a deep copy of self."""
        # The values of self are already checked: the constructor is not called
        other = sppasFuzzyPoint.__new__(sppasFuzzyPoint)
        other.__x = self.__x
        other.__y = self.__y
        other.__z = self.__z
        other.__radius = self.__radius
        return other

    # -----------------------------------------------------------------------

    def get_midpoint(self):
        """Return the midpoint coords (x,y)."""
        return self.__x, self.__y

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(str_point):
        """Return a tuple (x,y,z,r).

        The z and the radius are None if they are not in the string.

        :param str_point: (str) A string representing a fuzzy point.
        :raises: AnnDataTypeError: the string is not between parentheses
        :return: (tuple)

        """
        if str_point.startswith("(") is False or str_point.endswith(")") is False:
            raise AnnDataTypeError(str_point, "(x,y) or (x,y,r) or (x,y,z,r)")

        # remove the first and the last parenthesis
        tc = str_point.lower()[1:-1]
        # split at the comma to get only x, y and eventually z and the radius
        tab = tc.split(",")
        # create the point with (x,y)
        x = int(tab[0])
        y = int(tab[1])
        # set the z and the radius, if any
        if len(tab) == 4:
            return x, y, int(tab[2]), int(tab[3])
        if len(tab) == 3:
            return x, y, None, int(tab[2])
        return x, y, None, None

    # -----------------------------------------------------------------------

    def set_midpoint(self, midpoint):
        """Set the midpoint value.

        :param midpoint: (tuple(int,int), str) the new midpoint coords.
        :raise: AnnDataTypeError

        """
        if isinstance(midpoint, str) is True:
            x, y, z, r = sppasFuzzyPoint.parse(midpoint)
            midpoint = (x, y)

        self.__check_coords(midpoint)
        self.__x = int(midpoint[0])
        self.__y = int(midpoint[1])

    # -----------------------------------------------------------------------

    def __check_coords(self, midpoint):
        """Check if given midpoint is a valid coord.

        """
        if isinstance(midpoint, tuple) is False:
            raise AnnDataTypeError(midpoint, "tuple")

        if len(midpoint) != 2:
            raise AnnDataTypeError(midpoint, "tuple(int, int)")
        if isinstance(midpoint[0], (int, float)) is False:
            raise AnnDataTypeError(midpoint, "tuple(int, int)")
        if isinstance(midpoint[1], (int, float)) is False:
            raise AnnDataTypeError(midpoint, "tuple(int, int)")

    # -----------------------------------------------------------------------

    def get_z(self):
        """Return the z coordinate (int or None)."""
        return self.__z

    # -----------------------------------------------------------------------

    def set_z(self, z=None):
        """Set the z coordinate.

        :param z: (int, None) the z value, or None if the point has no z
        :raises: AnnDataTypeError: the given z is not a number

        """
        if z is None:
            self.__z = None
        else:
            if isinstance(z, (int, float)) is False:
                raise AnnDataTypeError(z, "int")
            self.__z = int(z)

    # -----------------------------------------------------------------------

    def get_radius(self):
        """Return the radius value (float or None)."""
        return self.__radius

    # -----------------------------------------------------------------------

    def set_radius(self, radius=None):
        """Fix the radius value, ie. the vagueness of the point.

        The midpoint value must be set first.

        :param radius: (int, str, None) the radius value
        :raise: AnnDataTypeError, AnnDataNegValueError

        """
        if radius is not None:
            if isinstance(radius, str) is True:
                try:
                    radius = int(radius)
                except ValueError:
                    raise AnnDataTypeError(radius, "int")
            if isinstance(radius, (int, float)) is False:
                raise AnnDataTypeError(radius, "int")
            if radius < 0:
                raise AnnDataNegValueError(radius)

        if radius is None:
            self.__radius = None
        else:
            self.__radius = int(radius)

    # -----------------------------------------------------------------------

    def contains(self, coord):
        """Check if the given midpoint is inside the vagueness of self.

        :param coord: (tuple) An (x, y) coordinates

        """
        self.__check_coords(coord)
        rs = self.__radius
        if self.__radius is None:
            rs = 0

        # x is too small
        if coord[0] < (self.__x - rs):
            return False
        # x is too high
        if coord[0] > (self.__x + rs):
            return False
        # y is too small
        if coord[1] < (self.__y - rs):
            return False
        # y is too high
        if coord[1] > (self.__y + rs):
            return False

        return True

    # -----------------------------------------------------------------------
    # overloads
    # -----------------------------------------------------------------------

    def __format__(self, fmt):
        return str(self).__format__(fmt)

    # -----------------------------------------------------------------------

    def __repr__(self):
        if self.__z is not None:
            return "sppasFuzzyPoint: " + str(self)
        if self.__radius is None:
            return "sppasFuzzyPoint: ({:d},{:d})".format(self.__x, self.__y)
        return "sppasFuzzyPoint: ({:d},{:d},{:d})) ".format(self.__x, self.__y, self.__radius)

    # -----------------------------------------------------------------------

    def __str__(self):
        if self.__z is not None:
            radius = 0
            if self.__radius is not None:
                radius = self.__radius
            return "({:d},{:d},{:d},{:d})".format(self.__x, self.__y, self.__z, radius)

        if self.__radius is None:
            return "({:d},{:d})".format(self.__x, self.__y)
        return "({:d},{:d},{:d})".format(self.__x, self.__y, self.__radius)

    # -----------------------------------------------------------------------

    def __eq__(self, other):
        """Test equality of self with other.

        Two fuzzy points are equals if the area of one of them overlaps the
        area of the other. A point with a z and a point without z are not
        equals.

        :param other: (sppasFuzzyPoint, tuple, str)
        :raises: AnnDataTypeError: other can't represent a fuzzy point
        :return: (bool)

        """
        point = None
        if isinstance(other, str) is True:
            x, y, z, r = sppasFuzzyPoint.parse(other)
            point = sppasFuzzyPoint((x, y), r)
            point.set_z(z)
        elif isinstance(other, tuple) is True:
            if len(other) in (2, 3, 4):
                point = sppasFuzzyPoint((other[0], other[1]))
                if len(other) == 3:
                    point.set_radius(other[2])
                elif len(other) == 4:
                    point.set_z(other[2])
                    point.set_radius(other[3])
        elif isinstance(other, sppasFuzzyPoint) is True:
            point = other

        if point is None:
            raise AnnDataTypeError("sppasFuzzyPoint", "tuple(int,int)")

        other_x, other_y = point.get_midpoint()
        vagueness = 0
        if self.__radius is not None:
            vagueness += self.__radius
        if point.get_radius() is not None:
            vagueness += point.get_radius()

        if abs(self.__x - other_x) > vagueness:
            return False
        if abs(self.__y - other_y) > vagueness:
            return False

        other_z = point.get_z()
        if self.__z is None or other_z is None:
            return self.__z is None and other_z is None

        return abs(self.__z - other_z) <= vagueness

    # -----------------------------------------------------------------------

    def __hash__(self):
        # use the hashcode of self (x,y,z,r) points
        return hash((self.__x, self.__y, self.__z, self.__radius))

# ---------------------------------------------------------------------------


class sppasFuzzyRect(object):
    """Data structure to represent an area (x,y,w,h) with a radius (r).

    Mainly used to represent a rectangle in an image with a vagueness around
    the midpoint, which is a rectangle.
    The radius is half of the vagueness.

    Two rects without radius, or with a radius of 0, are equals only if they
    have the same coordinates. If at least one of them has a radius, they are
    also equals if they are overlapping enough: more than 50 percent of the
    area of one of them is overlapped by the other one. The radius is included
    into the area.

    """

    # Percentage of overlapped area above which two rects are equals
    _MIN_OVERLAP = 50.

    def __init__(self, coord, radius=None):
        """Create a sppasFuzzyRect instance.

        The given coordinates of the midpoint can be a tuple of int values
        or a string representing it.

        :param coord: (int,int,int,int) x,y,w,h coords of the midpoint value.
        :param radius: (int) the radius around the midpoint.

        """
        super(sppasFuzzyRect, self).__init__()

        self.__x = 0
        self.__y = 0
        self.__w = 0
        self.__h = 0
        self.__radius = None

        self.set_midpoint(coord)
        self.set_radius(radius)

    # -----------------------------------------------------------------------

    def set(self, other):
        """Set self members from another sppasFuzzyRect instance.

        :param other: (sppasFuzzyRect)

        """
        if isinstance(other, sppasFuzzyRect) is False:
            raise AnnDataTypeError(other, "sppasFuzzyRect")

        self.__radius = None
        self.set_midpoint(other.get_midpoint())
        self.set_radius(other.get_radius())

    # -----------------------------------------------------------------------

    def copy(self):
        """Return a deep copy of self."""
        # The values of self are already checked: the constructor is not called
        other = sppasFuzzyRect.__new__(sppasFuzzyRect)
        other.__x = self.__x
        other.__y = self.__y
        other.__w = self.__w
        other.__h = self.__h
        other.__radius = self.__radius
        return other

    # -----------------------------------------------------------------------

    def get_midpoint(self):
        """Return the midpoint coords (x,y,w,h)."""
        return self.__x, self.__y, self.__w, self.__h

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(str_rect):
        """Return a tuple (x,y,w,h) or (x,y,w,h,r).

        :param str_rect: (str) A string representing a fuzzy rect.
        :raises: AnnDataTypeError: the string is not between parentheses

        """
        if str_rect.startswith("(") is False or str_rect.endswith(")") is False:
            raise AnnDataTypeError(str_rect, "(x,y,w,h) or (x,y,w,h,r)")

        # remove the first and the last parenthesis
        tc = str_rect.lower()[1:-1]
        # split at the comma to get only x, y, w, h and eventually the radius
        tab = tc.split(",")
        # create the rect with (x,y,w,h)
        x = int(tab[0])
        y = int(tab[1])
        w = int(tab[2])
        h = int(tab[3])
        # set the radius, if any
        if len(tab) == 5:
            return x, y, w, h, int(tab[4])
        return x, y, w, h, None

    # -----------------------------------------------------------------------

    def set_midpoint(self, midpoint):
        """Set the midpoint value.

        :param midpoint: (tuple(int,int,int,int), str) the new midpoint coords.
        :raise: AnnDataTypeError

        """
        if isinstance(midpoint, str) is True:
            x, y, w, h, r = sppasFuzzyRect.parse(midpoint)
            midpoint = (x, y, w, h)

        self.__check_coords(midpoint)
        self.__x = int(midpoint[0])
        self.__y = int(midpoint[1])
        self.__w = int(midpoint[2])
        self.__h = int(midpoint[3])

    # -----------------------------------------------------------------------

    def __check_coords(self, midpoint):
        if isinstance(midpoint, tuple) is False:
            raise AnnDataTypeError(midpoint, "tuple")

        if len(midpoint) != 4:
            raise AnnDataTypeError(midpoint, "tuple(int, int, int, int)")
        for i in range(4):
            if isinstance(midpoint[i], (int, float)) is False:
                raise AnnDataTypeError(midpoint, "tuple(int, int, int, int)")
            if midpoint[i] < 0:
                raise AnnDataNegValueError(midpoint[i])

    # -----------------------------------------------------------------------

    def get_radius(self):
        """Return the radius value (float or None)."""
        return self.__radius

    # -----------------------------------------------------------------------

    def set_radius(self, radius=None):
        """Fix the radius value, ie. the vagueness of the point.

        The midpoint value must be set first.

        :param radius: (int, str, None) the radius value
        :raise: AnnDataTypeError, AnnDataNegValueError

        """
        if radius is not None:
            if isinstance(radius, str) is True:
                try:
                    radius = int(radius)
                except ValueError:
                    raise AnnDataTypeError(radius, "int")
            if isinstance(radius, int) is False:
                raise AnnDataTypeError(radius, "int")
            if radius < 0:
                raise AnnDataNegValueError(radius)

        self.__radius = radius

    # -----------------------------------------------------------------------

    def contains(self, coord):
        """Check if the given point is inside the vagueness of self.

        :param coord: (tuple) An (x, y) coordinates

        """
        # test if coord is of an appropriate type
        p = sppasFuzzyPoint(coord)
        cx, cy = p.get_midpoint()

        r = self.__radius
        if self.__radius is None:
            r = 0
        # coord_x is too small
        if cx < (self.__x - r):
            return False
        # coord_x is too high
        if cx > (self.__x + self.__w + r):
            return False
        # coord_y is too small
        if cy < (self.__y - r):
            return False
        # coord_y is too high
        if cy > (self.__y + self.__h + r):
            return False

        return True

    # -----------------------------------------------------------------------
    # overloads
    # -----------------------------------------------------------------------

    def __format__(self, fmt):
        return str(self).__format__(fmt)

    # -----------------------------------------------------------------------

    def __repr__(self):
        if self.__radius is None:
            return "sppasFuzzyRect: ({:d},{:d},{:d},{:d})" \
                   "".format(self.__x, self.__y, self.__w, self.__h)
        return "sppasFuzzyRect: ({:d},{:d},{:d},{:d},{:d})) " \
               "".format(self.__x, self.__y, self.__w, self.__h, self.__radius)

    # -----------------------------------------------------------------------

    def __str__(self):
        if self.__radius is None:
            return "({:d},{:d},{:d},{:d})".format(self.__x, self.__y, self.__w, self.__h)
        return "({:d},{:d},{:d},{:d},{:d})".format(self.__x, self.__y, self.__w, self.__h, self.__radius)

    # -----------------------------------------------------------------------

    def __eq__(self, other):
        """Test equality of self with other.

        Two fuzzy rects are equals if they have the same coordinates or, if at
        least one of them has a radius greater than 0, if more than 50 percent
        of the area of one of them is overlapped by the other one.

        :param other: (sppasFuzzyRect, tuple, str)
        :raises: AnnDataTypeError: other can't represent a fuzzy rect
        :return: (bool)

        """
        rect = None
        if isinstance(other, str) is True:
            x, y, w, h, r = sppasFuzzyRect.parse(other)
            rect = sppasFuzzyRect((x, y, w, h), r)
        elif isinstance(other, tuple) is True:
            if len(other) in (4, 5):
                rect = sppasFuzzyRect((other[0], other[1], other[2], other[3]))
                if len(other) == 5:
                    rect.set_radius(other[4])
        elif isinstance(other, sppasFuzzyRect) is True:
            rect = other

        if rect is None:
            raise AnnDataTypeError("sppasFuzzyRect", "tuple(int,int,int,int)")

        if self.get_midpoint() == rect.get_midpoint():
            return True

        # None of them has a vagueness: they have to be exactly the same
        if self.__radius in (None, 0) and rect.get_radius() in (None, 0):
            return False

        x_min, y_min, x_max, y_max = self.__get_area_bounds()
        other_x_min, other_y_min, other_x_max, other_y_max = rect.__get_area_bounds()

        overlap_w = min(x_max, other_x_max) - max(x_min, other_x_min)
        overlap_h = min(y_max, other_y_max) - max(y_min, other_y_min)
        if overlap_w <= 0 or overlap_h <= 0:
            return False

        area = (x_max - x_min) * (y_max - y_min)
        other_area = (other_x_max - other_x_min) * (other_y_max - other_y_min)
        overlap = 100. * float(overlap_w * overlap_h) / float(min(area, other_area))

        return overlap > sppasFuzzyRect._MIN_OVERLAP

    # -----------------------------------------------------------------------

    def __get_area_bounds(self):
        """Return the bounds of the area, including the radius.

        :return: (tuple) x_min, y_min, x_max, y_max

        """
        r = self.__radius
        if self.__radius is None:
            r = 0

        return self.__x - r, self.__y - r, self.__x + self.__w + r, self.__y + self.__h + r
