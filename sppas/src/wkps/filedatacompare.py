# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.wkps.filedatacompare.py
:author:   Barthélémy Drabczuk, Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Comparison classes to filter data structures of the workspace.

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

This file includes:

    - sppasFileBaseCompare() to search for a value in the identifier or in
      the state of a path, a root or a file

    - sppasFileStateCompare() to search for a state

    - sppasFileNameCompare() to search for a value in a file name
      (FileName.name)

    - sppasFileExtCompare() to search for a value in the extension of a
      file name (FileName.extension)

    - sppasFileRefCompare() to search for a value in the identifier of a
      reference

    - sppasRefAttributeCompare() to search for a value in an attribute of
      a reference

"""

from __future__ import annotations
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import text_type
from sppas.src.filters import sppasBaseComparator

from .filebase import FileBase
from .filestructure import FilePath, FileName
from .fileref import sppasCatReference, sppasRefAttribute
from .filebase import States

# ---------------------------------------------------------------------------


class sppasFileBaseCompare(sppasBaseComparator):
    """Comparison methods for any FileBase.

    :Example:
    Two different ways to compare a file data content to a given string

        >>> tc = sppasFileBaseCompare()
        >>> tc.exact(FilePath("c:\\Users"), u("c:\\Users"))
        >>> tc.get('exact')(FilePath("c:\\Users"), u("c:\\Users"))

    """

    def __init__(self):
        """Create a sppasFileBaseCompare instance."""
        super(sppasFileBaseCompare, self).__init__()

        # Compare the id to a text value
        self._methods['exact'] = sppasFileBaseCompare.exact
        self._methods['iexact'] = sppasFileBaseCompare.iexact
        self._methods['startswith'] = sppasFileBaseCompare.startswith
        self._methods['istartswith'] = sppasFileBaseCompare.istartswith
        self._methods['endswith'] = sppasFileBaseCompare.endswith
        self._methods['iendswith'] = sppasFileBaseCompare.iendswith
        self._methods['contains'] = sppasFileBaseCompare.contains
        self._methods['icontains'] = sppasFileBaseCompare.icontains
        self._methods['regexp'] = sppasFileBaseCompare.regexp

        # Compare state/expand to a boolean value
        self._methods['state'] = sppasFileBaseCompare.state
        self._methods['check'] = sppasFileBaseCompare.check
        self._methods['lock'] = sppasFileBaseCompare.lock

    # -----------------------------------------------------------------------
    # Identifier
    # -----------------------------------------------------------------------

    @staticmethod
    def exact(fb: FileBase, value: str) -> bool:
        """Test if fb strictly matches value.

        :param fb: (FileBase) Instance to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        # perhaps we should test with all systems separators ( '/' or '\' )
        return fb.id == value

    # -----------------------------------------------------------------------

    @staticmethod
    def iexact(fb: FileBase, value: str) -> bool:
        """Test if fb matches value without case sensitive.

        :param fb: (FileBase) Instance to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fb.id.lower() == value.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def startswith(fb: FileBase, value: str) -> bool:
        """Test if fb starts with the characters of the value.

        :param fb: (FileBase) Instance to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fb.id.startswith(value)

    # -----------------------------------------------------------------------

    @staticmethod
    def istartswith(fb: FileBase, value: str) -> bool:
        """Case-insensitive startswith.

        :param fb: (FileBase) Instance to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fb.id.lower().startswith(value.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def endswith(fb: FileBase, value: str) -> bool:
        """Test if fb ends with the characters of the value.

        :param fb: (FileBase) Instance to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fb.id.endswith(value)

    # -----------------------------------------------------------------------

    @staticmethod
    def iendswith(fb: FileBase, value: str) -> bool:
        """Case-insensitive endswith.

        :param fb: (FileBase) Instance to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fb.id.lower().endswith(value.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def contains(fb: FileBase, value: str) -> bool:
        """Test if fb contains the value.

        :param fb: (FileBase) Instance to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return value in fb.id

    # -----------------------------------------------------------------------

    @staticmethod
    def icontains(fb: FileBase, value: str) -> bool:
        """Case-insensitive contains.

        :param fb: (FileBase) Instance to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return value.lower() in fb.id.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def regexp(fb: FileBase, pattern: str) -> bool:
        """Test if the pattern is found anywhere in the text.

        :param fb: (FileBase) Instance to compare.
        :param pattern: (str) Pattern to search.
        :raises: sppasTypeError: An argument is not of the expected type
        :raises: sppasValueError: the pattern is not a valid regular expression
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")
        text = fb.id

        return sppasFileBaseCompare._fix_regexp(pattern).search(text) is not None

    # -----------------------------------------------------------------------
    # State
    # -----------------------------------------------------------------------

    @staticmethod
    def state(fb: FileBase, state: int) -> bool:
        """Compare the state to the given one.

        :param fb: (FileBase) Instance to compare.
        :param state: (int) One of the States()
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")
        if isinstance(state, int) is False:
            raise sppasTypeError(state, 'States')

        return fb.get_state() == state

    @staticmethod
    def check(fb: FileBase, value: bool) -> bool:
        """Compare state member to the given value.

        :param fb: (FileBase) Instance to compare.
        :param value: (bool) Boolean to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")

        #return (fb.state is States().CHECKED) == value
        return (fb.state in (States().CHECKED, States().AT_LEAST_ONE_CHECKED)) == value

    @staticmethod
    def lock(fb: FileBase, value: bool) -> bool:
        """Compare state member to the given value.

        :param fb: (FileBase) Instance to compare.
        :param value: (bool) Boolean to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")

        return (fb.state in (States().LOCKED, States().AT_LEAST_ONE_LOCKED)) == value

# ---------------------------------------------------------------------------


class sppasFileStateCompare(sppasBaseComparator):
    """Comparison methods for state of a FileBase.

    :Example: 
    
    Two different ways to compare a file data content to a given string

    >>> tc = sppasFileStateCompare()
    >>> tc.state(FileName("oriana1"), States().UNUSED)
    >>> tc.get('state')(FileName("oriana1"), States().UNUSED)

    """

    def __init__(self):
        """Create a sppasFileStateCompare instance."""
        super(sppasFileStateCompare, self).__init__()

        # Compare the state to a given value
        self._methods['state'] = sppasFileStateCompare.state

    @staticmethod
    def state(fb: FileBase, state: int) -> bool:
        """Compare the state to the given one.

        :param fb: (FileBase) Instance to compare.
        :param state: (int) One of the States()
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fb, FileBase) is False:
            raise sppasTypeError(fb, "FileBase")
        if isinstance(state, int) is False:
            raise sppasTypeError(state, 'States')

        return fb.get_state() == state

# ---------------------------------------------------------------------------


class sppasFileNameCompare(sppasBaseComparator):
    """Comparison methods for FileName id.

    :Example: Two different ways to compare a file data content to a given string

    >>> tc = sppasFileNameCompare()
    >>> tc.exact(FileName("oriana1"), u("oriana1"))
    >>> tc.get('exact')(FileName("oriana1"), u("oriana1"))

    """

    def __init__(self):
        """Create a sppasFileNameCompare instance."""
        super(sppasFileNameCompare, self).__init__()

        # Compare the id to a text value
        self._methods['exact'] = sppasFileNameCompare.exact
        self._methods['iexact'] = sppasFileNameCompare.iexact
        self._methods['startswith'] = sppasFileNameCompare.startswith
        self._methods['istartswith'] = sppasFileNameCompare.istartswith
        self._methods['endswith'] = sppasFileNameCompare.endswith
        self._methods['iendswith'] = sppasFileNameCompare.iendswith
        self._methods['contains'] = sppasFileNameCompare.contains
        self._methods['icontains'] = sppasFileNameCompare.icontains
        self._methods['regexp'] = sppasFileNameCompare.regexp

    # -----------------------------------------------------------------------
    # FileName name
    # -----------------------------------------------------------------------

    @staticmethod
    def exact(fn: FileName, value: str) -> bool:
        """Test if name strictly matches value.

        :param fn: (FileName) Name to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        # perhaps we should test with all systems separators ( '/' or '\' )
        return fn.name == value

    # -----------------------------------------------------------------------

    @staticmethod
    def iexact(fn: FileName, value: str) -> bool:
        """Test if name matches value without case sensitive.

        :param fn: (FileName) Name to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fn.name.lower() == value.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def startswith(fn: FileName, value: str) -> bool:
        """Test if name starts with the characters of the value.

        :param fn: (FileName) Name to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fn.name.startswith(value)

    # -----------------------------------------------------------------------

    @staticmethod
    def istartswith(fn: FileName, value: str) -> bool:
        """Case-insensitive startswith.

        :param fn: (FileName) Name to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fn.name.lower().startswith(value.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def endswith(fn: FileName, value: str) -> bool:
        """Test if name ends with the characters of the value.

        :param fn: (FileName) Name to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fn.name.endswith(value)

    # -----------------------------------------------------------------------

    @staticmethod
    def iendswith(fn: FileName, value: str) -> bool:
        """Case-insensitive endswith.

        :param fn: (FileName) Name to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fn.name.lower().endswith(value.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def contains(fn: FileName, value: str) -> bool:
        """Test if the name contains the value.

        :param fn: (FileName) Name to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return value in fn.name

    # -----------------------------------------------------------------------

    @staticmethod
    def icontains(fn: FileName, value: str) -> bool:
        """Case-insensitive contains.

        :param fn: (FileName) Name to compare.
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return value.lower() in fn.name.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def regexp(fn: FileName, pattern: str) -> bool:
        """Test if the pattern is found anywhere in the text.

        :param fn: (FileName) Name to compare.
        :param pattern: (str) Pattern to search.
        :raises: sppasTypeError: An argument is not of the expected type
        :raises: sppasValueError: the pattern is not a valid regular expression
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        text = fn.name

        return sppasFileNameCompare._fix_regexp(pattern).search(text) is not None

# ---------------------------------------------------------------------------


class sppasFileExtCompare(sppasBaseComparator):
    """Comparison methods for FileName extension.

    :Example:
    Two different ways to compare a file data content to a given string

    >>> tc = sppasFileExtCompare()
    >>> tc.exact(FileName("oriana1"), u("oriana1"))
    >>> tc.get('exact')(FileName("oriana1"), u("oriana1"))

    """

    def __init__(self):
        """Create a sppasFileExtCompare instance."""
        super(sppasFileExtCompare, self).__init__()

        # Compare the id to a text value
        self._methods['exact'] = sppasFileExtCompare.exact
        self._methods['iexact'] = sppasFileExtCompare.iexact
        self._methods['startswith'] = sppasFileExtCompare.startswith
        self._methods['istartswith'] = sppasFileExtCompare.istartswith
        self._methods['endswith'] = sppasFileExtCompare.endswith
        self._methods['iendswith'] = sppasFileExtCompare.iendswith
        self._methods['contains'] = sppasFileExtCompare.contains
        self._methods['icontains'] = sppasFileExtCompare.icontains
        self._methods['regexp'] = sppasFileExtCompare.regexp

    # -----------------------------------------------------------------------
    # FileName Extension
    # -----------------------------------------------------------------------

    @staticmethod
    def exact(fn: FileName, value: str) -> bool:
        """Test if name strictly matches value.

        :param fn: (FileName) 
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        # perhaps we should test with all systems separators ( '/' or '\' )
        return fn.extension == value

    # -----------------------------------------------------------------------

    @staticmethod
    def iexact(fn: FileName, value: str) -> bool:
        """Test if extension matches value without case sensitive.

        :param fn: (FileName) 
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fn.extension.lower() == value.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def startswith(fn: FileName, value: str) -> bool:
        """Test if extension starts with the characters of the value.

        :param fn: (FileName) 
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fn.extension.startswith(value)

    # -----------------------------------------------------------------------

    @staticmethod
    def istartswith(fn: FileName, value: str) -> bool:
        """Case-insensitive startswith.

        :param fn: (FileName) 
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fn.extension.lower().startswith(value.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def endswith(fn: FileName, value: str) -> bool:
        """Test if extension ends with the characters of the value.

        :param fn: (FileName) 
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fn.extension.endswith(value)

    # -----------------------------------------------------------------------

    @staticmethod
    def iendswith(fn: FileName, value: str) -> bool:
        """Case-insensitive endswith.

        :param fn: (FileName) 
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return fn.extension.lower().endswith(value.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def contains(fn: FileName, value: str) -> bool:
        """Test if the name contains the value.

        :param fn: (FileName) 
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return value in fn.extension

    # -----------------------------------------------------------------------

    @staticmethod
    def icontains(fn: FileName, value: str) -> bool:
        """Case-insensitive contains.

        :param fn: (FileName) 
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return value.lower() in fn.extension.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def regexp(fn: FileName, pattern: str) -> bool:
        """Test if the pattern is found anywhere in the text.

        :param fn: (FileName) 
        :param pattern: (str) Pattern to search.
        :raises: sppasTypeError: An argument is not of the expected type
        :raises: sppasValueError: the pattern is not a valid regular expression
        :return: (bool)

        """
        if isinstance(fn, FileName) is False:
            raise sppasTypeError(fn, "FileName")
        text = fn.extension

        return sppasFileExtCompare._fix_regexp(pattern).search(text) is not None

# ---------------------------------------------------------------------------


class sppasFileRefCompare(sppasBaseComparator):
    """Comparison methods for sppasCatReference id.

    :Example:
    Two different ways to compare a file data content to a given string

    >>> tc = sppasFileRefCompare()
    >>> tc.exact(sppasCatReference("mic"), u("mic"))
    >>> tc.get('exact')(sppasCatReference("mic"), u("mic"))

    """

    def __init__(self):
        """Create a sppasFileRefCompare instance."""
        super(sppasFileRefCompare, self).__init__()

        # Compare the id to a text value
        self._methods['exact'] = sppasFileRefCompare.exact
        self._methods['iexact'] = sppasFileRefCompare.iexact
        self._methods['startswith'] = sppasFileRefCompare.startswith
        self._methods['istartswith'] = sppasFileRefCompare.istartswith
        self._methods['endswith'] = sppasFileRefCompare.endswith
        self._methods['iendswith'] = sppasFileRefCompare.iendswith
        self._methods['contains'] = sppasFileRefCompare.contains
        self._methods['icontains'] = sppasFileRefCompare.icontains
        self._methods['regexp'] = sppasFileRefCompare.regexp

    # -----------------------------------------------------------------------
    # Reference Id
    # -----------------------------------------------------------------------

    @staticmethod
    def exact(cat: sppasCatReference, value: str) -> bool:
        """Test if the id strictly matches value.

        :param cat: (sppasCatReference)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(cat, sppasCatReference) is False:
            raise sppasTypeError(cat, "Reference")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        # perhaps we should test with all systems separators ( '/' or '\' )
        return cat.id == value

    # -----------------------------------------------------------------------

    @staticmethod
    def iexact(cat: sppasCatReference, value: str) -> bool:
        """Test if the id matches value without case sensitive.

        :param cat: (sppasCatReference)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(cat, sppasCatReference) is False:
            raise sppasTypeError(cat, "Reference")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return cat.id.lower() == value.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def startswith(cat: sppasCatReference, value: str) -> bool:
        """Test if the id starts with the characters of the value.

        :param cat: (sppasCatReference)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(cat, sppasCatReference) is False:
            raise sppasTypeError(cat, "Reference")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return cat.id.startswith(value)

    # -----------------------------------------------------------------------

    @staticmethod
    def istartswith(cat: sppasCatReference, value: str) -> bool:
        """Case-insensitive startswith.

        :param cat: (sppasCatReference)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(cat, sppasCatReference) is False:
            raise sppasTypeError(cat, "Reference")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return cat.id.lower().startswith(value.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def endswith(cat: sppasCatReference, value: str) -> bool:
        """Test if the id ends with the characters of the value.

        :param cat: (sppasCatReference)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(cat, sppasCatReference) is False:
            raise sppasTypeError(cat, "Reference")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return cat.id.endswith(value)

    # -----------------------------------------------------------------------

    @staticmethod
    def iendswith(cat: sppasCatReference, value: str) -> bool:
        """Case-insensitive endswith.

        :param cat: (sppasCatReference)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(cat, sppasCatReference) is False:
            raise sppasTypeError(cat, "Reference")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return cat.id.lower().endswith(value.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def contains(cat: sppasCatReference, value: str) -> bool:
        """Test if the id contains the value.

        :param cat: (sppasCatReference)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(cat, sppasCatReference) is False:
            raise sppasTypeError(cat, "Reference")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return value in cat.id

    # -----------------------------------------------------------------------

    @staticmethod
    def icontains(cat: sppasCatReference, value: str) -> bool:
        """Case-insensitive contains.

        :param cat: (sppasCatReference)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(cat, sppasCatReference) is False:
            raise sppasTypeError(cat, "Reference")
        if isinstance(value, text_type) is False:
            raise sppasTypeError(value, text_type)

        return value.lower() in cat.id.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def regexp(cat: sppasCatReference, pattern: str) -> bool:
        """Test if the pattern is found anywhere in the id.

        :param cat: (sppasCatReference)
        :param pattern: (str) Pattern to search.
        :raises: sppasTypeError: An argument is not of the expected type
        :raises: sppasValueError: the pattern is not a valid regular expression
        :return: (bool)

        """
        if isinstance(cat, sppasCatReference) is False:
            raise sppasTypeError(cat, "Reference")
        text = cat.id

        return sppasFileRefCompare._fix_regexp(pattern).search(text) is not None

# ---------------------------------------------------------------------------


class sppasRefAttributeCompare(sppasBaseComparator):
    """Comparison methods for sppasRefAttribute.

    """

    def __init__(self):
        """Create a sppasRefAttributeCompare instance."""
        super(sppasRefAttributeCompare, self).__init__()

        # Compare the value to a text value
        self._methods['exact'] = sppasRefAttributeCompare.exact
        self._methods['iexact'] = sppasRefAttributeCompare.iexact
        self._methods['startswith'] = sppasRefAttributeCompare.startswith
        self._methods['istartswith'] = sppasRefAttributeCompare.istartswith
        self._methods['endswith'] = sppasRefAttributeCompare.endswith
        self._methods['iendswith'] = sppasRefAttributeCompare.iendswith
        self._methods['contains'] = sppasRefAttributeCompare.contains
        self._methods['icontains'] = sppasRefAttributeCompare.icontains
        self._methods['regexp'] = sppasRefAttributeCompare.regexp

        # Compare the value to a numeric value
        self._methods['equal'] = sppasRefAttributeCompare.equals
        self._methods['iequal'] = sppasRefAttributeCompare.iequals
        self._methods['fequal'] = sppasRefAttributeCompare.fequals
        self._methods['gt'] = sppasRefAttributeCompare.gt
        self._methods['ge'] = sppasRefAttributeCompare.ge
        self._methods['lt'] = sppasRefAttributeCompare.lt
        self._methods['le'] = sppasRefAttributeCompare.le

    # -----------------------------------------------------------------------
    # Reference sppasRefAttribute
    # -----------------------------------------------------------------------

    @staticmethod
    def exact(att: sppasRefAttribute, value: str) -> bool:
        """Test if the attribute value strictly matches value.

        :param att: (sppasRefAttribute)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if not isinstance(value, text_type):
            raise sppasTypeError(value, text_type)

        return att.get_value() == value

    # -----------------------------------------------------------------------

    @staticmethod
    def iexact(att: sppasRefAttribute, value: str) -> bool:
        """Test if the att matches value without case sensitive.

        :param att: (sppasRefAttribute)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if not isinstance(value, text_type):
            raise sppasTypeError(value, text_type)

        return att.get_value().lower() == value.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def startswith(att: sppasRefAttribute, value: str) -> bool:
        """Test if the att starts with the characters of the value.

        :param att: (sppasRefAttribute)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if not isinstance(value, text_type):
            raise sppasTypeError(value, text_type)

        return att.get_value().startswith(value)

    # -----------------------------------------------------------------------

    @staticmethod
    def istartswith(att: sppasRefAttribute, value: str) -> bool:
        """Case-insensitive startswith.

        :param att: (sppasRefAttribute)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if not isinstance(value, text_type):
            raise sppasTypeError(value, text_type)

        return att.get_value().lower().startswith(value.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def endswith(att: sppasRefAttribute, value: str) -> bool:
        """Test if the att ends with the characters of the value.

        :param att: (sppasRefAttribute)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if not isinstance(value, text_type):
            raise sppasTypeError(value, text_type)

        return att.get_value().endswith(value)

    # -----------------------------------------------------------------------

    @staticmethod
    def iendswith(att: sppasRefAttribute, value: str) -> bool:
        """Case-insensitive endswith.

        :param att: (sppasRefAttribute)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if not isinstance(value, text_type):
            raise sppasTypeError(value, text_type)

        return att.get_value().lower().endswith(value.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def contains(att: sppasRefAttribute, value: str) -> bool:
        """Test if the att contains the value.

        :param att: (sppasRefAttribute)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if not isinstance(value, text_type):
            raise sppasTypeError(value, text_type)

        return value in att.get_value()

    # -----------------------------------------------------------------------

    @staticmethod
    def icontains(att: sppasRefAttribute, value: str) -> bool:
        """Case-insensitive contains.

        :param att: (sppasRefAttribute)
        :param value: (str) String to be compared with.
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if not isinstance(value, text_type):
            raise sppasTypeError(value, text_type)

        return value.lower() in att.get_value().lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def regexp(att: sppasRefAttribute, pattern: str) -> bool:
        """Test if the pattern is found anywhere in the value of att.

        :param att: (sppasRefAttribute)
        :param pattern: (str) Pattern to search.
        :raises: sppasTypeError: An argument is not of the expected type
        :raises: sppasValueError: the pattern is not a valid regular expression
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        text = att.get_value()

        return sppasRefAttributeCompare._fix_regexp(pattern).search(text) is not None

    # -----------------------------------------------------------------------

    @staticmethod
    def equals(att: sppasRefAttribute, value: int | float) -> bool:
        """Test if att equals the given value.

        :param att: (sppasRefAttribute)
        :param value: (int|float) Number to be compared with
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if isinstance(value, (int, float)) is False:
            raise sppasTypeError(value, "int, float")

        return att.get_typed_value() == value

    # -----------------------------------------------------------------------

    @staticmethod
    def iequals(att: sppasRefAttribute, value: int) -> bool:
        """Test if att equals the given value.

        :param att: (sppasRefAttribute)
        :param value: (int|float) Number to be compared with
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if isinstance(value, int) is False:
            raise sppasTypeError(value, "int")

        return att.get_typed_value() == value

    # -----------------------------------------------------------------------

    @staticmethod
    def fequals(att: sppasRefAttribute, value: float, precision: float = 0.) -> bool:
        """Test if att equals the given value.

        :param att: (sppasRefAttribute)
        :param value: (int|float) Number to be compared with
        :param precision: (float) Vagueness around the value
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if isinstance(value, float) is False:
            raise sppasTypeError(value, "float")

        return value - precision <= att.get_typed_value() <= value + precision

    # -----------------------------------------------------------------------

    @staticmethod
    def gt(att: sppasRefAttribute, value: int | float) -> bool:
        """Test if att is strictly greater than the given value.

        :param att: (sppasRefAttribute)
        :param value: (int|float) Number to be compared with
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if isinstance(value, (int, float)) is False:
            raise sppasTypeError(value, "int, float")

        return att.get_typed_value() > value

    # -----------------------------------------------------------------------

    @staticmethod
    def ge(att: sppasRefAttribute, value: int | float) -> bool:
        """Test if att is greater than or equal to the given value.

        :param att: (sppasRefAttribute)
        :param value: (int|float) Number to be compared with
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if isinstance(value, (int, float)) is False:
            raise sppasTypeError(value, "int, float")

        return att.get_typed_value() >= value

    # -----------------------------------------------------------------------

    @staticmethod
    def lt(att: sppasRefAttribute, value: int | float) -> bool:
        """Test if att is less than the given value.

        :param att: (sppasRefAttribute)
        :param value: (int|float) Number to be compared with
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if isinstance(value, (int, float)) is False:
            raise sppasTypeError(value, "int, float")

        return att.get_typed_value() < value

    # -----------------------------------------------------------------------

    @staticmethod
    def le(att: sppasRefAttribute, value: int | float) -> bool:
        """Test if att is less than or equal to the given value.

        :param att: (sppasRefAttribute)
        :param value: (int|float) Number to be compared with
        :raises: sppasTypeError: An argument is not of the expected type
        :return: (bool)

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")
        if isinstance(value, (int, float)) is False:
            raise sppasTypeError(value, "int, float")

        return att.get_typed_value() <= value
