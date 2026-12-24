# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.analysis.tierfilters.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Filter system for annotations of a tier.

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

from __future__ import annotations
import logging
from collections.abc import Callable

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError
from sppas.core.coreutils import u
from sppas.src.filters import sppasBaseComparator
from sppas.src.filters import sppasBaseValueFilters
from sppas.src.filters import sppasListComparator
from sppas.src.anndata import sppasTier
from sppas.src.anndata.anndataexc import AnnDataTypeError
from sppas.src.anndata.ann.annset import sppasAnnSet
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ann.annlabel import sppasTagCompare
from sppas.src.anndata.ann.annlocation import sppasDurationCompare
from sppas.src.anndata.ann.annlocation import sppasLocalizationCompare
from sppas.src.anndata.ann.annlocation import sppasIntervalCompare
from sppas.src.anndata.ann.annlocation import sppasLocation

# ---------------------------------------------------------------------------


class SingleFilterTier(object):
    """This class applies predefined filters on a tier.

    Apply defined filters, as a list of tuples with:
        - name of the filter: one of "tag", "loc", "dur", "nlab"
        - name of the function in sppasCompare (equal, lt, ...)
        - list of values of the expected type (str, float, int, bool)

    With several values, an annotation is selected if it is matching any of
    them. If the name of the function is prefixed with "not_", it is selected
    if it is matching none of them. With the functions "ne" and "lne", it is
    selected if it is different from all of them.

    The functions on texts compare the text of the tags, whatever their type.

    """

    functions = ("tag", "loc", "dur", "nlab")

    def __init__(self, filters: list, annot_format: bool = False, match_all: bool = True):
        """Filter process of a tier.

        :param filters: (list) List of tuples (filter, function, [typed values])
        :param annot_format: (bool) The annotation result contains the \
            name of the filter (if True) or the original label (if False)
        :param match_all: (bool) The annotations must match all the filters \
            (if set to True) or any of them (if set to False)

        """
        self.__filters = filters
        self.__match_all = bool(match_all)
        self.__annot_format = bool(annot_format)

    # -----------------------------------------------------------------------

    def filter_tier(self, tier: sppasTier, out_tiername: str = "Filtered") -> sppasTier | None:
        """Apply the filters on the given tier.

        Applicable filters are "tag", "loc", "dur" and "nlab".

        :param tier: (sppasTier)
        :param out_tiername: (str) Name of the filtered tier
        :raises: ValueError: Invalid filter or invalid value for a filter
        :raises: sppasKeyError: Invalid function for a filter
        :return: (sppasTier|None) It is empty if no annotation is matching, and None if there's no filter

        """
        self.__check_filters()
        logging.info("Apply sppasTiersFilter() on tier: {:s}".format(tier.get_name()))

        # Apply each filter and append the result in a list of annotation sets
        ann_sets = list()
        sfilter = sppasTierFilters(tier)

        for f in self.__filters:

            if len(f[2]) == 0:
                raise ValueError("No value defined for filter {:s}".format(f[0]))

            value = SingleFilterTier.__cast_value(tier, f[0], f[1], f[2][0])

            # a little bit of doc:
            #   - getattr() returns the value of the named attributed of object:
            #     it returns f.tag if called like getattr(f, "tag")
            #   - func(**{'x': '3'}) is equivalent to func(x='3')
            logging.info(" >>> filter.{:s}({:s}={!s:s})".format(f[0], f[1], value))

            ann_set = getattr(sfilter, f[0])(**{f[1]: value})
            for i in range(1, len(f[2])):
                value = SingleFilterTier.__cast_value(tier, f[0], f[1], f[2][i])
                logging.info(" >>>    | filter.{:s}({:s}={!s:s})".format(f[0], f[1], value))
                if f[1].startswith("not_") is True or f[1] in ("ne", "lne"):
                    ann_set = ann_set & getattr(sfilter, f[0])(**{f[1]: value})
                else:
                    ann_set = ann_set | getattr(sfilter, f[0])(**{f[1]: value})
            ann_sets.append(ann_set)

        # no filter was applied
        if len(ann_sets) == 0:
            return None

        # Merge results (apply '&' or '|' on the resulting annotation sets)
        ann_set = ann_sets[0]
        if self.__match_all is True:
            for i in range(1, len(ann_sets)):
                ann_set = ann_set & ann_sets[i]
        else:
            for i in range(1, len(ann_sets)):
                ann_set = ann_set | ann_sets[i]

        # convert the annotation sets into a tier
        filtered_tier = ann_set.to_tier(name=out_tiername,
                                        annot_value=self.__annot_format)

        return filtered_tier

    # -----------------------------------------------------------------------

    @staticmethod
    def __cast_value(tier: sppasTier, sfilter: str, function: str, entry: str) -> str | int | float | bool:
        """Return a value into the type the function is comparing.

        :param tier: (sppasTier)
        :param sfilter: (str) Name of the filter (tag, loc, ...)
        :param function: (str) Name of the function, prefixed with "not_" or not
        :param entry: (str) The value to cast
        :return: (str|int|float|bool) typed value

        """
        if sfilter == "tag":
            if function.startswith("not_") is True:
                function = function[4:]
            if function == "bool":
                return sppasTag(entry, tag_type="bool").get_typed_content()
            if function not in ("equal", "greater", "lower"):
                return u(entry)

        return sppasTierFilters.cast_data(tier, sfilter, entry)

    # -----------------------------------------------------------------------

    def __check_filters(self) -> None:
        """Check the names of the filters.

        :raises: ValueError: Invalid filter

        """
        for f in self.__filters:
            if f[0] not in SingleFilterTier.functions:
                raise ValueError("{:s} is not a Single Filter and can't be "
                                 "applied".format(f[0]))

# ---------------------------------------------------------------------------


class RelationFilterTier(object):
    """This class applies predefined filters on a tier.

    Example:
    >>> ft = RelationFilterTier((["overlaps", "overlappedby"], [("overlap_min", 0.04)]), fit=False)
    >>> res_tier = ft.filter_tier(tier_x, tier_y)

    Example with the own options of each relation:
    >>> ft = RelationFilterTier(([("before", {"max_delay": 3.}), ("after", {"max_delay": 1.})], []))

    """

    functions = ("rel",)

    def __init__(self, filters: tuple, annot_format: bool = False, fit: bool = False):
        """Filter process of a tier.

        "annot_format" has an impact on the labels of the ann results but
        "fit" has an impact on their localizations.

        :param filters: (tuple) ([list of functions], [list of options]) \
            each function is a name, or a tuple with (name, dict of its own options); \
            each option is a tuple with (name, value), and is the one of all the functions
        :param annot_format: (bool) The annotation result contains the \
            name of the filter (if True) or the original label (if False)
        :param fit: (bool) The annotation result fits the other tier.

        """
        self.__filters = filters
        self.__annot_format = bool(annot_format)
        self.__fit = bool(fit)

    # -----------------------------------------------------------------------

    def filter_tier(self, tier: sppasTier, tier_y: sppasTier, out_tiername: str = "Filtered") -> sppasTier:
        """Apply the filters on the given tier.

        :param tier: (sppasTier) The tier to filter annotations
        :param tier_y: (sppasTier) The tier to be in relation with
        :param out_tiername: (str) Name of the filtered tier
        :raises: sppasKeyError: Invalid name of a relation
        :return: (sppasTier) It is empty if no annotation is matching

        """
        logging.info("Apply sppasTiersFilter() on tier: {:s}".format(tier.get_name()))
        sfilter = sppasTierFilters(tier)

        ann_set = sfilter.rel(
            tier_y,
            *(self.__filters[0]),
            **{self.__filters[1][i][0]: self.__filters[1][i][1] for i in range(len(self.__filters[1]))})

        # convert the set of annotations into a tier
        ft = ann_set.to_tier(name=out_tiername, annot_value=self.__annot_format)

        if self.__fit is True:
            result = ft.fit(tier_y)
            result.set_name(out_tiername)
            return result

        return ft

# ---------------------------------------------------------------------------


class sppasTierFilters(sppasBaseValueFilters):
    """This class implements the 'SPPAS tier filter system'.

    Search in tiers. The class sppasTierFilters() allows to apply several types
    of filter (tag, duration, ...), and the class sppasAnnSet() is a data set
    manager, i.e. it contains the annotations selected by a filter and a
    string representing the filter.

    :example:
    # Create a filter:
    >>> f = sppasTierFilters(tier)

    then, apply a filter with some pattern like in the following examples.
    sppasAnnSet() can be combined with operators & and |, like for any other
    'set' in Python, 'an unordered collection of distinct hashable objects'.

    :Example:
    # extract silences:
    >>> f.tag(exact=u('#'))

    :Example:
    # extract silences more than 200ms
    >>> f.tag(exact=u("#")) & f.dur(gt=0.2)

    :Example:
    # find the annotations with at least a label with a tag
    # starting by "pa" and ending by "a" like "pa", "papa", "pasta", etc:
    >>> f.tag(startswith="pa", endswith='a')
    # It's equivalent to write:
    >>> f.tag(startswith="pa", endswith='a', logic_bool="and")

    The classical "and" and "or" logical boolean predicates are accepted;
    "and" is the default one. It defines whether all the functions must
    be True ("and") or any of them ("or").

    The result of the two previous lines of code is the same, but two
    times faster, compared to use this one.

    :example:
    >>> f.tag(startswith="pa") & f.tag(endswith='a')

    In the first case, for each tag, the method applies the logical boolean
    between two predicates and creates the data set matching the combined
    condition. In the second case, each call to the method creates a data
    set matching each individual condition, then the data sets are
    combined.

    :Example:
    # find annotations with more than 1 label
    >>> f.nlab(lgt=1)

    """

    def __init__(self, obj: sppasTier):
        """Create a sppasTierFilters instance.

        :param obj: (sppasTier) The tier to be filtered.
        :raises: AnnDataTypeError: The object is not a tier

        """
        if isinstance(obj, sppasTier) is False:
            raise AnnDataTypeError(obj, "sppasTier")
        super(sppasTierFilters, self).__init__(obj)

    # -----------------------------------------------------------------------

    @staticmethod
    def test_args(comparator: sppasBaseComparator, **kwargs) -> None:
        """Raise an exception if any of the kwargs is not correct.

        Overridden to accept "logic_bool_label", the predicate between labels.

        :param comparator: (sppasBaseComparator)
        :raises: sppasKeyError: Invalid argument for the given comparator.

        """
        arguments = dict()
        for name in kwargs:
            if name != "logic_bool_label":
                arguments[name] = kwargs[name]
        sppasBaseValueFilters.test_args(comparator, **arguments)

    # -----------------------------------------------------------------------

    def tag(self, **kwargs) -> sppasAnnSet:
        """Apply functions on all tags of all labels of annotations.

        Each argument is made of a function name and its expected value.
        Each function can be prefixed with 'not_', like in the next example.

        :Example:
        >>> f.tag(startswith="pa", not_endswith='a', logic_bool="and")
        >>> f.tag(startswith="pa") & f.tag(not_endswith='a')
        >>> f.tag(startswith="pa") | f.tag(startswith="ta")

        The functions on numbers do not select the tags which are not numbers,
        and the function on booleans does not select the tags which are not
        booleans, even if they are prefixed with 'not_'.

        :param kwargs: logic_bool/logic_bool_label/any sppasTagCompare() method.
        :raises: sppasKeyError: Invalid name of a function
        :raises: sppasValueError: Invalid predicate, or invalid value of a function
        :return: (sppasAnnSet)

        """
        comparator = sppasTagCompare()

        # extract the information from the arguments
        sppasTierFilters.test_args(comparator, **kwargs)
        tag_logic_bool = sppasBaseValueFilters.fix_logic_bool(**kwargs)
        label_logic_bool = sppasTierFilters.__fix_logic_bool_label(**kwargs)
        tag_fct_values = sppasBaseValueFilters.fix_function_values(comparator, **kwargs)
        tag_functions = sppasBaseValueFilters.fix_functions(comparator, **kwargs)

        data = sppasAnnSet()

        # the functions which can't be applied on the type of the tags
        ignored = list()
        if self._obj.is_int() is False and self._obj.is_float() is False:
            ignored.extend([sppasTagCompare.equal, sppasTagCompare.greater, sppasTagCompare.lower])
        if self._obj.is_bool() is False:
            ignored.append(sppasTagCompare.bool)

        nb_functions = len(tag_functions)
        tag_functions = [f for f in tag_functions if f[0] not in ignored]
        if tag_logic_bool == "and" and len(tag_functions) < nb_functions:
            return data

        # search for the annotations to be returned:
        for annotation in self._obj:
            is_matching = False

            # "any" or "all" labels can match
            for label in annotation.get_labels():
                is_matching = label.match(tag_functions, tag_logic_bool)

                # do not test the next labels if...
                if is_matching is True and label_logic_bool == "any":
                    # if at least one is matching
                    break
                if is_matching is False and label_logic_bool == "all":
                    # if one is not matching
                    break

            if is_matching is True:
                data.append(annotation, tag_fct_values)

        return data

    # -----------------------------------------------------------------------

    def dur(self, **kwargs) -> sppasAnnSet:
        """Apply functions on durations of the location of annotations.

        :param kwargs: logic_bool/any sppasDurationCompare() method.
        :raises: sppasKeyError: Invalid name of a function
        :raises: sppasValueError: Invalid predicate, or invalid value of a function
        :return: (sppasAnnSet)

        :Example:
        >>> f.dur(ge=0.03) & f.dur(le=0.07)
        >>> f.dur(ge=0.03, le=0.07, logic_bool="and")

        """
        comparator = sppasDurationCompare()

        # extract the information from the arguments
        sppasTierFilters.test_args(comparator, **kwargs)
        logic_bool = sppasBaseValueFilters.fix_logic_bool(**kwargs)
        dur_fct_values = sppasBaseValueFilters.fix_function_values(comparator, **kwargs)
        dur_functions = sppasBaseValueFilters.fix_functions(comparator, **kwargs)

        data = sppasAnnSet()

        # search for the annotations to be returned:
        for annotation in self._obj:

            location = annotation.get_location()
            is_matching = location.match_duration(dur_functions, logic_bool)
            if is_matching is True:
                data.append(annotation, dur_fct_values)

        return data

    # -----------------------------------------------------------------------

    def loc(self, **kwargs) -> sppasAnnSet:
        """Apply functions on localizations of annotations.

        :param kwargs: logic_bool/any sppasLocalizationCompare() method.
        :raises: sppasKeyError: Invalid name of a function
        :raises: sppasValueError: Invalid predicate, or invalid value of a function
        :return: (sppasAnnSet)

        :Example:
        >>> f.loc(rangefrom=3.01) & f.loc(rangeto=10.07)
        >>> f.loc(rangefrom=3.01, rangeto=10.07, logic_bool="and")

        """
        comparator = sppasLocalizationCompare()

        # extract the information from the arguments
        sppasTierFilters.test_args(comparator, **kwargs)
        logic_bool = sppasBaseValueFilters.fix_logic_bool(**kwargs)
        loc_fct_values = sppasBaseValueFilters.fix_function_values(comparator, **kwargs)
        loc_functions = sppasBaseValueFilters.fix_functions(comparator, **kwargs)

        data = sppasAnnSet()

        # search for the annotations to be returned:
        for annotation in self._obj:

            location = annotation.get_location()
            is_matching = location.match_localization(loc_functions, logic_bool)
            if is_matching is True:
                data.append(annotation, loc_fct_values)

        return data

    # -----------------------------------------------------------------------

    def nlab(self, **kwargs) -> sppasAnnSet:
        """Apply functions on number of labels in annotations.

        :param kwargs: logic_bool/any sppasListComparator() method.
        :raises: sppasKeyError: Invalid name of a function
        :raises: sppasValueError: Invalid predicate, or invalid value of a function
        :return: (sppasAnnSet)

        :Example:
        >>> f.nlab(leq=1)

        """
        comparator = sppasListComparator()

        # extract the information from the arguments
        sppasTierFilters.test_args(comparator, **kwargs)
        logic_bool = sppasBaseValueFilters.fix_logic_bool(**kwargs)
        nlab_fct_values = sppasBaseValueFilters.fix_function_values(comparator, **kwargs)
        nlab_functions = sppasBaseValueFilters.fix_functions(comparator, **kwargs)

        data = sppasAnnSet()

        # search for the annotations to be returned:
        for annotation in self._obj:
            labels = annotation.get_labels()

            matches = list()
            for func, value, logical_not in nlab_functions:
                if logical_not is True:
                    matches.append(not func(labels, value))
                else:
                    matches.append(func(labels, value))
            if logic_bool == "and":
                is_matching = all(matches)
            else:
                is_matching = any(matches)

            if is_matching is True:
                data.append(annotation, nlab_fct_values)

        return data

    # -----------------------------------------------------------------------

    def rel(self, other_tier: sppasTier, *args, **kwargs) -> sppasAnnSet:
        """Apply functions of relations between localizations of annotations.

        An annotation is selected if it has at least one of the relations.
        Each function can be prefixed with 'not_': it means that the
        annotation has this relation with none of the ones of the other tier.

        The options of kwargs are the ones of all the relations. A relation
        can have its own options: it is then given with a dictionary, and its
        own options are used instead of the ones with the same name in kwargs.

        :param other_tier: (sppasTier) the tier to be in relation with.
        :param args: any sppasIntervalCompare() method, or a tuple with the method and the dict of its options.
        :param kwargs: any option of the methods.
        :raises: sppasKeyError: Invalid name of a relation
        :return: (sppasAnnSet)

        :Example:
        >>> f.rel(other_tier, "equals", "overlaps", "overlappedby",
        >>>       overlap_min=0.04, overlapped_min=0.02)

        :Example:
        >>> f.rel(other_tier, ("before", {"max_delay": 3.}), ("after", {"max_delay": 1.}))

        The options can be:

        - max_delay=value, used by before, after
        - overlap_min=value, used by overlaps
        - overlapped_min=value, used by overlappedby
        - percent=boolean, used by overlaps, overlappedby to define that the minimum value is a percentage

        """
        comparator = sppasIntervalCompare()

        # extract the information from the arguments
        rel_functions = sppasTierFilters.__fix_relation_functions(comparator, *args, **kwargs)

        data = sppasAnnSet()

        # search for the annotations to be returned:
        for annotation in self._obj:

            location = annotation.get_location()
            match_values = sppasTierFilters.__connect(location,
                                                      other_tier,
                                                      rel_functions)
            if len(match_values) > 0:
                data.append(annotation, list(dict.fromkeys(match_values)))

        return data

    # -----------------------------------------------------------------------
    # Utilities
    # -----------------------------------------------------------------------

    @staticmethod
    def cast_data(tier: sppasTier, sfilter: str, entry: str) -> str | int | float | bool:
        """Return an entry into the appropriate type.

        :param tier: (sppasTier)
        :param sfilter: (str) Name of the filter (tag, loc, ...)
        :param entry: (str) The entry to cast
        :raises: ValueError: The entry can't be cast
        :return: (str|int|float|bool) typed entry

        """
        if sfilter == "tag":
            if tier.is_float():
                return float(entry)
            elif tier.is_int():
                return sppasTierFilters.__cast_number(entry)
            elif tier.is_bool():
                return sppasTag(entry, tag_type="bool").get_typed_content()

        elif sfilter == "loc":
            p = tier.get_first_point()
            if p is not None and isinstance(p.get_midpoint(), int) is True:
                return sppasTierFilters.__cast_number(entry)
            else:
                return float(entry)

        elif sfilter == "dur":
            return float(entry)

        return u(entry)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __cast_number(entry: str) -> int | float:
        """Return an int, or a float if the entry has a decimal part.

        :param entry: (str) The entry to cast
        :raises: ValueError: The entry is not a number
        :return: (int|float)

        """
        value = float(entry)
        if value.is_integer() is True:
            return int(value)
        return value

    # -----------------------------------------------------------------------

    @staticmethod
    def __fix_logic_bool_label(**kwargs) -> str:
        """Return the value of the logic boolean predicate between labels.

        Expect the "logic_bool_label" argument.

        :raises: sppasValueError: Invalid logic bool label value.
        :return: (str) "all" or "any". By default, "any" is returned.

        """
        if "logic_bool_label" not in kwargs:
            return "any"

        value = kwargs["logic_bool_label"]
        if value not in ("all", "any"):
            raise sppasValueError("logic_bool_label", value)
        return value

    # -----------------------------------------------------------------------

    @staticmethod
    def __fix_relation_functions(comparator: sppasBaseComparator, *args, **kwargs) -> list:
        """Parse the arguments to get the list of function/complement/options.

        :param comparator: (sppasBaseComparator) What has the functions of the relations
        :param args: (str|tuple) The name of a relation, or a tuple with its name and the dict of its options
        :param kwargs: The options of all the relations
        :raises: sppasKeyError: Invalid name of a relation
        :return: (list) List of tuples with (function, complement, options)

        """
        f_functions = list()
        for arg in args:

            func_name = arg
            options = dict(kwargs)
            if isinstance(arg, tuple) is True:
                func_name = arg[0]
                options.update(arg[1])

            logical_not = False
            if func_name.startswith("not_") is True:
                logical_not = True
                func_name = func_name[4:]

            if func_name in comparator.get_function_names():
                f_functions.append((comparator.get(func_name),
                                    logical_not,
                                    options))
            else:
                raise sppasKeyError("rel filter args function name", func_name)

        return f_functions

    # -----------------------------------------------------------------------

    @staticmethod
    def __connect(location: sppasLocation, other_tier: sppasTier, rel_functions: list) -> list:
        """Find connections between location and the other tier.

        :param location: (sppasLocation) The location of an annotation
        :param other_tier: (sppasTier) The tier to be in relation with
        :param rel_functions: (list) List of tuples with (function, complement, options)
        :return: (list) The names of the relations

        """
        values = list()
        for func, complement, options in rel_functions:
            is_connected = sppasTierFilters.__is_connected(location, other_tier, func, **options)
            if complement is True and is_connected is False:
                values.append("not_" + func.__name__)
            elif complement is False and is_connected is True:
                values.append(func.__name__)

        return values

    # -----------------------------------------------------------------------

    @staticmethod
    def __is_connected(location: sppasLocation, other_tier: sppasTier, func: Callable, **kwargs) -> bool:
        """Return True if location is in relation with the other tier.

        :param location: (sppasLocation) The location of an annotation
        :param other_tier: (sppasTier) The tier to be in relation with
        :param func: (Callable) The function of the relation
        :param kwargs: The options of the relation
        :return: (bool)

        """
        for other_ann in other_tier:
            for localization, score in location:
                for other_loc, other_score in other_ann.get_location():
                    if func(localization, other_loc, **kwargs) is True:
                        return True

        return False
