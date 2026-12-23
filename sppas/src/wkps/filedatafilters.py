# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.wkps.filedatafilters.py
:author:   Barthélémy Drabczuk, Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Filter system of the workspace.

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

A comparator must be implemented to define comparison functions. Then
the method 'match' of the FileBase class can be invoked.
The FileDataFilter() class is based on the use of this solution. It allows
to combine results and is a simplified way to write a request.
The use of the FileBase().match() is described in the next examples.

:Example: Search if a FilePath() is exactly matching "my_path":

    >>> cmp = sppasFileBaseCompare()
    >>> fp.match([(cmp.exact, "my_path", False)])

:Example: Search if a FilePath() is starting with "my_path" and is checked:

    >>> fp.match(
    >>>     [(cmp.startswith, "my_path", False),
    >>>      (cmp.state, True, False)],
    >>>     logic_bool="and")


:Example: Search if a FileRoot() is exactly matching "my_path/toto":

    >>> cmp = sppasFileBaseCompare()
    >>> fr.match([(cmp.exact, "my_path", False)])

:Example: Search if a FileRoot() is starting with "my_path/toto"
and is checked:

    >>> fr.match(
    >>>     [(cmp.startswith, "my_path/toto", False),
    >>>      (cmp.state, True, False)],
    >>>     logic_bool="and")

:Example: Search if a FileName() is starting with "toto" and is not
a TextGrid and is checked:

    >>> cmpn = sppasFileNameCompare()
    >>> cmpe = sppasFileExtCompare()
    >>> cmpp = sppasFileBaseCompare()
    >>> fn.match(
    >>>    [(cmpn.startswith, "toto", False),
    >>>     (cmpe.iexact, "textgrid", True),
    >>>     (cmpp.state, True, False)],
    >>>    logic_bool="and")

"""

from __future__ import annotations
from sppas.core.coreutils import sppasTypeError
from sppas.src.filters import sppasBaseComparator
from sppas.src.filters import sppasBaseValueFilters
from sppas.src.filters import sppasBaseValueSet

from .fileref import sppasRefAttribute
from .workspace import sppasWorkspace
from .filedatacompare import sppasFileBaseCompare
from .filedatacompare import sppasFileNameCompare
from .filedatacompare import sppasFileExtCompare
from .filedatacompare import sppasFileRefCompare
from .filedatacompare import sppasRefAttributeCompare

# ---------------------------------------------------------------------------


class sppasFileDataFilters(sppasBaseValueFilters):
    """The 'SPPAS file data filter system'.

    Search in file data.

    :Example:

        >>> # Search for all checked TextGrid files in a path containing 'corpus'
        >>> f = sppasFileDataFilters(data)
        >>> f.path(contains='corpus') & f.file(state=True) & f.extension(iexact='textgrid')

    """

    def __init__(self, obj: sppasWorkspace):
        """Create a sppasFileDataFilters instance.

        :param obj: (sppasWorkspace) The object to be filtered.

        """
        super(sppasFileDataFilters, self).__init__(obj)

    # -----------------------------------------------------------------------
    # Paths/Roots/Files
    # -----------------------------------------------------------------------

    def path(self, **kwargs) -> sppasBaseValueSet:
        """Apply functions on all paths of the object.

        Each argument is made of a function name and its expected value.
        Each function can be prefixed with 'not_', like in the next example.

        :Example:

            >>> f.path(startswith="c:\\users\\myname", not_endswith='a', logic_bool="and")
            >>> f.path(startswith="c:\\users\\myname") & f.path(not_endswith='a')
            >>> f.path(startswith="c:\\users\\myname") | f.path(startswith="ta")

        :param kwargs: logic_bool/any sppasFileBaseCompare() method.
        :return: (sppasBaseValueSet) Set of FileName() instances

        """
        comparator = sppasFileBaseCompare()

        # extract the information from the arguments
        sppasBaseValueFilters.test_args(comparator, **kwargs)
        logic_bool = sppasBaseValueFilters.fix_logic_bool(**kwargs)
        path_fct_values = sppasBaseValueFilters.fix_function_values(comparator, **kwargs)
        path_functions = sppasBaseValueFilters.fix_functions(comparator, **kwargs)

        # the set of results
        data = sppasBaseValueSet()

        # search for the data to be returned:
        for path in self._obj.get_paths():

            is_matching = path.match(path_functions, logic_bool)
            if is_matching is True:
                # append all files of the path
                for fr in path:
                    for fn in fr:
                        data.append(fn, path_fct_values)

        return data

    # -----------------------------------------------------------------------

    def root(self, **kwargs) -> sppasBaseValueSet:
        """Apply functions on all roots of the object.

        Each argument is made of a function name and its expected value.
        Each function can be prefixed with 'not_', like in the next example.

        :Example:

            >>> f.root(startswith="myfile", not_endswith='a', logic_bool="and")
            >>> f.root(startswith="myfile") & f.root(not_endswith='a')
            >>> f.root(startswith="myfile") | f.root(startswith="ta")

        :param kwargs: logic_bool/any sppasFileBaseCompare() method.
        :return: (sppasBaseValueSet) Set of FileName() instances

        """
        comparator = sppasFileBaseCompare()

        # extract the information from the arguments
        sppasBaseValueFilters.test_args(comparator, **kwargs)
        logic_bool = sppasBaseValueFilters.fix_logic_bool(**kwargs)
        path_fct_values = sppasBaseValueFilters.fix_function_values(comparator, **kwargs)
        path_functions = sppasBaseValueFilters.fix_functions(comparator, **kwargs)

        # the set of results
        data = sppasBaseValueSet()

        # search for the data to be returned:
        for path in self._obj.get_paths():
            for root in path:
                is_matching = root.match(path_functions, logic_bool)
                if is_matching is True:
                    # append all files of the path
                    for fn in root:
                        data.append(fn, path_fct_values)

        return data

    # -----------------------------------------------------------------------

    def __search_fn(self, comparator: sppasBaseComparator, **kwargs) -> sppasBaseValueSet:
        """Apply functions on files.

        Each argument is made of a function name and its expected value.
        Each function can be prefixed with 'not_', like in the next example.

        :param comparator: (sppasBaseComparator)
        :param kwargs: logic_bool/any sppasFileNameCompare() method.
        :return: (sppasBaseValueSet) Set of FileName() instances

        """
        # extract the information from the arguments
        sppasBaseValueFilters.test_args(comparator, **kwargs)
        logic_bool = sppasBaseValueFilters.fix_logic_bool(**kwargs)
        path_fct_values = sppasBaseValueFilters.fix_function_values(comparator, **kwargs)
        path_functions = sppasBaseValueFilters.fix_functions(comparator, **kwargs)

        # the set of results
        data = sppasBaseValueSet()

        # search for the data to be returned:
        for path in self._obj.get_paths():
            # append all files of the path
            for fr in path:
                for fn in fr:
                    is_matching = fn.match(path_functions, logic_bool)
                    if is_matching is True:
                        data.append(fn, path_fct_values)

        return data

    # -----------------------------------------------------------------------

    def file(self, **kwargs) -> sppasBaseValueSet:
        """Apply functions on all files of the object.

        Each argument is made of a function name and its expected value.
        Each function can be prefixed with 'not_', like in the next example.

        :Examples:

            >>> f.file(state=State().UNUSED)
            >>> f.file(contains="dlg")

        :param kwargs: logic_bool/any sppasFileStateCompare() method.
        :return: (sppasBaseValueSet)

        """
        comparator = sppasFileBaseCompare()
        return self.__search_fn(comparator, **kwargs)

    # -----------------------------------------------------------------------

    def name(self, **kwargs) -> sppasBaseValueSet:
        """Apply functions on all names of the files of the object.

        Each argument is made of a function name and its expected value.
        Each function can be prefixed with 'not_', like in the next example.

        :Example:

            >>> f.name(iexact="myfile-phon", not_startswith='a', logic_bool="and")
            >>> f.name(iexact="myfile-phon") & f.name(not_startswith='a')
            >>> f.name(iexact="myfile-phon") | f.name(startswith="ta")

        :param kwargs: logic_bool/any sppasFileNameCompare() method.
        :return: (sppasBaseValueSet) Set of FileName() instances

        """
        comparator = sppasFileNameCompare()
        return self.__search_fn(comparator, **kwargs)

    # -----------------------------------------------------------------------

    def extension(self, **kwargs) -> sppasBaseValueSet:
        """Apply functions on all extensions of the files of the object.

        Each argument is made of a function name and its expected value.
        Each function can be prefixed with 'not_', like in the next example.

        :Example:

            >>> f.extension(startswith=".TEXT", not_endswith='a', logic_bool="and")
            >>> f.extension(startswith=".TEXT") & f.extension(not_endswith='a')
            >>> f.extension(startswith=".TEXT") | f.extension(startswith="ta")

        :param kwargs: logic_bool/any sppasFileExtCompare() method.
        :return: (sppasBaseValueSet)

        """
        comparator = sppasFileExtCompare()
        return self.__search_fn(comparator, **kwargs)

    # -----------------------------------------------------------------------
    # References/Attributes
    # -----------------------------------------------------------------------

    def ref(self, **kwargs) -> sppasBaseValueSet:
        """Apply functions on all file properties of the object.

        Return any fileroot for which at least one of its references is
        matching the filter.

        :Example:

            >>> f.ref(startswith="toto", endswith="tutu", logic_bool="and")
            >>> f.ref(startswith="toto") & f.ref(endswith="tutu")
            >>> f.ref(startswith="toto") | f.ref(contains="tutu")

        :param kwargs: logic_bool/any sppasFileStateCompare() method.
        :return: (sppasBaseValueSet) Set of FileName() instances

        """
        comparator = sppasFileRefCompare()

        # extract the information from the arguments
        sppasBaseValueFilters.test_args(comparator, **kwargs)
        logic_bool = sppasBaseValueFilters.fix_logic_bool(**kwargs)
        ref_fct_values = sppasBaseValueFilters.fix_function_values(comparator, **kwargs)
        ref_functions = sppasBaseValueFilters.fix_functions(comparator, **kwargs)

        # the set of results
        data = sppasBaseValueSet()

        # search for the data to be returned:
        for path in self._obj.get_paths():
            # append all files of the path
            for fr in path:
                # Find if one of the references of this root is matching one
                # of the requested function
                for ref in fr.references:
                    is_matching = ref.match(ref_functions, logic_bool)
                    if is_matching is True:
                        for fn in fr:
                            data.append(fn, ref_fct_values)

        return data

    # -----------------------------------------------------------------------

    def att(self, **kwargs) -> sppasBaseValueSet:
        """Apply functions on attributes of references of files of the object.

        Each argument is made of a function name and its expected value.
        Each function can be prefixed with 'not_', like in the next example.

        The given value is a tuple with (identifier, value) of the attribute.

        The functions on texts compare the text of the value, whatever the
        type of the attribute. The functions on numbers ignore an attribute
        whose value is not of the expected type.

        :Example:

        >>> f.att(equals=("age", "14"))

        :param kwargs: logic_bool/any sppasRefAttributeCompare() method.
        :return: (sppasBaseValueSet) Set of FileName() instances

        """
        comparator = sppasRefAttributeCompare()

        # extract the information from the arguments
        sppasBaseValueFilters.test_args(comparator, **kwargs)
        logic_bool = sppasBaseValueFilters.fix_logic_bool(**kwargs)
        att_fct_values = sppasBaseValueFilters.fix_function_values(comparator, **kwargs)
        att_functions = sppasBaseValueFilters.fix_functions(comparator, **kwargs)

        # the set of results
        data = sppasBaseValueSet()

        # search for the data to be returned:
        for fp in self._obj.get_paths():
            # does this root have references with all/any attributes matching the given ones?
            for fr in fp:

                # each given att is False until we really know!
                matches = [False]*len(att_functions)

                for ref in fr.get_references():
                    # Find if one of the attributes of this reference is matching one
                    # of the requested attributes
                    for i, a in enumerate(att_functions):
                        func, value, logical_not = a
                        for att in ref:
                            mm = sppasFileDataFilters.__compare_attribute(att, func, value)
                            if mm is None:
                                continue
                            if logical_not is True:
                                mm = not mm
                            if mm is True:
                                matches[i] = True
                                break

                if logic_bool == "and":
                    is_matching = all(matches)
                else:
                    is_matching = any(matches)

                if is_matching is True:
                    for fn in fr:
                        data.append(fn, att_fct_values)

        return data

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __compare_attribute(att: sppasRefAttribute, func, value: tuple) -> bool | None:
        """Return the result of a function on an attribute.

        :param att: (sppasRefAttribute) The attribute to compare
        :param func: (function) A function of sppasRefAttributeCompare
        :param value: (tuple) The identifier and the value to compare with
        :raises: sppasValueError: the value is not a valid regular expression
        :return: (bool|None) None if the attribute can't be compared

        """
        number_functions = (
            sppasRefAttributeCompare.equals,
            sppasRefAttributeCompare.iequals,
            sppasRefAttributeCompare.fequals,
            sppasRefAttributeCompare.gt,
            sppasRefAttributeCompare.ge,
            sppasRefAttributeCompare.lt,
            sppasRefAttributeCompare.le
        )

        try:
            searched = sppasRefAttribute(value[0], value[1])
        except ValueError:
            return None
        if att.get_id() != searched.get_id():
            return None

        if func not in number_functions:
            return func(att, searched.get_typed_value())

        # the value to compare with is converted into the type of the attribute
        try:
            searched.set_value_type(att.get_value_type())
            return func(att, searched.get_typed_value())
        except (ValueError, sppasTypeError):
            return None
