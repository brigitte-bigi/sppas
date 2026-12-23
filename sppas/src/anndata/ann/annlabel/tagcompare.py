# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.anndata.annlabel.tagcompare.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Comparison methods for a tag, used by the filter system.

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

    Copyright (C) 2011-2021  Brigitte Bigi, CNRS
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

from sppas.core.coreutils import text_type
from sppas.src.utils.datatype import sppasType
from sppas.src.filters import sppasBaseComparator

from ...anndataexc import AnnDataTypeError

from .tag import sppasTag

# ---------------------------------------------------------------------------


class sppasTagCompare(sppasBaseComparator):
    """Comparison methods for sppasTag.

    Label'tags can be of 3 types in anndata (str, num, bool) so
    that this class allows to create different comparison methods
    depending on the type of the tags.

    :Example: Two different ways to compare a tag content to a given string

        >>> tc = sppasTagCompare()
        >>> tc.exact(sppasTag("abc"), u("abc"))
        >>> tc.get('exact')(sppasTag("abc"), u("abc"))

    """

    def __init__(self):
        """Create a sppasTagCompare instance."""
        super(sppasTagCompare, self).__init__()

        # Methods on strings
        self._methods['exact'] = sppasTagCompare.exact
        self._methods['iexact'] = sppasTagCompare.iexact
        self._methods['startswith'] = sppasTagCompare.startswith
        self._methods['istartswith'] = sppasTagCompare.istartswith
        self._methods['endswith'] = sppasTagCompare.endswith
        self._methods['iendswith'] = sppasTagCompare.iendswith
        self._methods['contains'] = sppasTagCompare.contains
        self._methods['icontains'] = sppasTagCompare.icontains
        self._methods['regexp'] = sppasTagCompare.regexp

        # Methods on numerical values
        self._methods['greater'] = sppasTagCompare.greater
        self._methods['lower'] = sppasTagCompare.lower
        self._methods['equal'] = sppasTagCompare.equal

        # Methods on boolean values
        self._methods['bool'] = sppasTagCompare.bool

    # -----------------------------------------------------------------------
    # Methods for unicode string tags
    # -----------------------------------------------------------------------

    @staticmethod
    def exact(tag, text):
        """Test if two texts strictly contain the same characters.

        :param tag: (sppasTag) Tag to compare.
        :param text: (unicode) Unicode string to be compared with.
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if not isinstance(text, text_type):
            raise AnnDataTypeError(text, text_type)

        return tag.get_content() == text

    # -----------------------------------------------------------------------

    @staticmethod
    def iexact(tag, text):
        """Case-insensitive exact.

        :param tag: (sppasTag) Tag to compare.
        :param text: (unicode) Unicode string to be compared with.
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if not isinstance(text, text_type):
            raise AnnDataTypeError(text, text_type)

        return tag.get_content().lower() == text.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def startswith(tag, text):
        """Test if first text starts with the characters of the second text.

        :param tag: (sppasTag) Tag to compare.
        :param text: (unicode) Unicode string to be compared with.
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if not isinstance(text, text_type):
            raise AnnDataTypeError(text, text_type)

        return tag.get_content().startswith(text)

    # -----------------------------------------------------------------------

    @staticmethod
    def istartswith(tag, text):
        """Case-insensitive startswith.

        :param tag: (sppasTag) Tag to compare.
        :param text: (unicode) Unicode string to be compared with.
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if not isinstance(text, text_type):
            raise AnnDataTypeError(text, text_type)

        return tag.get_content().lower().startswith(text.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def endswith(tag, text):
        """Test if first text ends with the characters of the second text.

        :param tag: (sppasTag) Tag to compare.
        :param text: (unicode) Unicode string to be compared with.
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if not isinstance(text, text_type):
            raise AnnDataTypeError(text, text_type)

        return tag.get_content().endswith(text)

    # -----------------------------------------------------------------------

    @staticmethod
    def iendswith(tag, text):
        """Case-insensitive endswith.

        :param tag: (sppasTag) Tag to compare.
        :param text: (unicode) Unicode string to be compared with.
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if not isinstance(text, text_type):
            raise AnnDataTypeError(text, text_type)

        return tag.get_content().lower().endswith(text.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def contains(tag, text):
        """Test if the first text contains the second text.

        :param tag: (sppasTag) Tag to compare.
        :param text: (unicode) Unicode string to be compared with.
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if not isinstance(text, text_type):
            raise AnnDataTypeError(text, text_type)

        return text in tag.get_content()

    # -----------------------------------------------------------------------

    @staticmethod
    def icontains(tag, text):
        """Case-insensitive contains.

        :param tag: (sppasTag) Tag to compare.
        :param text: (unicode) Unicode string to be compared with.
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if not isinstance(text, text_type):
            raise AnnDataTypeError(text, text_type)

        return text.lower() in tag.get_content().lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def regexp(tag, pattern):
        """Test if the pattern is found anywhere in the text.

        :param tag: (sppasTag) Tag to compare.
        :param pattern: (unicode) Pattern to search.
        :returns: (bool)
        :raises: AnnDataTypeError
        :raises: sppasValueError: the pattern is not a valid regular expression

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        text = tag.get_content()

        return sppasTagCompare._fix_regexp(pattern).search(text) is not None

    # -----------------------------------------------------------------------
    # Methods for numerical tags
    # -----------------------------------------------------------------------

    @staticmethod
    def equal(tag, x):
        """Return True if numerical value of the tag is equal to x.

        :param tag: (sppasTag) Tag to compare.
        :param x: (int, float)
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if tag.get_type() not in ["int", "float"]:
            raise AnnDataTypeError(tag, "int/float")
        if sppasType().is_number(x) is False:
            raise AnnDataTypeError(x, "int/float")

        return tag.get_typed_content() == sppasTagCompare._fix_number(x)

    # -----------------------------------------------------------------------

    @staticmethod
    def greater(tag, x):
        """Return True if numerical value of the tag is greater than x.

        :param tag: (sppasTag) Tag to compare.
        :param x: (int, float)
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if tag.get_type() not in ["int", "float"]:
            raise AnnDataTypeError(tag, "int/float")
        if sppasType().is_number(x) is False:
            raise AnnDataTypeError(x, "int/float")

        return tag.get_typed_content() > sppasTagCompare._fix_number(x)

    # -----------------------------------------------------------------------

    @staticmethod
    def lower(tag, x):
        """Return True if numerical value of the tag is lower than x.

        :param tag: (sppasTag) Tag to compare.
        :param x: (int, float)
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if tag.get_type() not in ["int", "float"]:
            raise AnnDataTypeError(tag, "int/float")
        if sppasType().is_number(x) is False:
            raise AnnDataTypeError(x, "int/float")

        return tag.get_typed_content() < sppasTagCompare._fix_number(x)

    # -----------------------------------------------------------------------
    # Methods for boolean tags
    # -----------------------------------------------------------------------

    @staticmethod
    def bool(tag, x):
        """Return True if boolean value of the tag is equal to boolean x.

        :param tag: (sppasTag) Tag to compare.
        :param x: (bool)
        :returns: (bool)
        :raises: AnnDataTypeError

        """
        if isinstance(tag, sppasTag) is False:
            raise AnnDataTypeError(tag, "sppasTag")
        if tag.get_type() != "bool":
            raise AnnDataTypeError(tag, "bool")
        if sppasType().is_bool(x) is False:
            raise AnnDataTypeError(x, "bool")

        return tag.get_typed_content() == x
