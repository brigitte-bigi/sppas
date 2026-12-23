## Purpose

The main principle is to create base classes and methods to allow the definition of a predicate, or a combination of predicates, that will be used as parameters to create a filter of a set of entries, 
for example with name `SomeFilter.predicate(comparator=value)`.

Comparators are implemented to filter strings, dates or numbers. Other comparators can be added further.

### Pattern selection

Pattern selection is an important part to extract data and is obviously an important part of any filtering system. 
Thus, the following functions are proposed:

- exact match: predicate(exact = P) is true if the string strictly corresponds to the pattern P;
- contains: predicate(contains = P) is true if the string contains the expected pattern P;
- starts with, predicate(startswith = P) is true if the string starts with the expected pattern P;
- ends with, predicate(endswith = P) is true if the string ends with the expected pattern P.

All these matches can be reversed to represent respectively: not exactly match, not contains, not starts with or not ends with.
Moreover, this pattern matching can be either case-sensitive or not: the prefix 'i' makes it case-insensitive, like in predicate(iexact = P), and the prefix 'a' makes it both case-insensitive and diacritics-insensitive, like in predicate(aexact = P). And for complex search, a selection based on regular expressions is available for advanced users, as predicate(regexp = R), where R is the expected regexp. It is true if R is found anywhere in the string. 

### Filtering dates

The following comparators allow to compare dates:

- equal to compare equality between two dates
- lt to compare if the first date is lower than the second one
- either 'le' or 'before' can be used to test if the first datetime is before or equal to the second datetime
- gt to compare if the first date is greater than the second one
- 'ge', or 'after' can be used to test if the first datetime is after or equal to the second datetime

### Filtering numbers

The comparators equal, lt, le, gt and ge allow to compare numbers. Both numbers must be of the same type:
either 'int' or 'float'.

### Filtering lists

The comparators leq, lne, lgt, llt, lle and lge allow to compare the number of elements of a list with a number.

### Multiple selections

A multiple pattern selection as well as dates can be expressed with the operator ”|” to represent the logical ”or” and the operator ”&” to represent the logical ”and”, with for example the filters of the class `PersonFilter`, described below:

```python
>>> f.name(startswith="pa") & f.birthdate(after=datetime.date(2000, 1, 1))
```

### Values of the filtered data

The result of a filter is a `sppasFilteredSet`: it contains the data which were selected. With a `sppasBaseValueSet`,
each data has a list of values, for example the strings representing the filters which selected it. When two sets are
combined with "|" or "&", the values of a data which is in both sets are merged.
These strings are given by `fix_function_values()` of `sppasBaseValueFilters`, a subclass of `sppasBaseFilters`.

```python
>>> data = sppasBaseValueSet()
>>> data.append(item, ["startswith = pa"])
>>> data.get_value(item)
```

## Subclass example

```python
>>> class PersonFilter(sppasBaseFilters):
>>>    def name(self, **kwargs) -> sppasFilteredSet:
>>>        comparator = sppasStringComparator()
>>>        # extract the information from the arguments
>>>        sppasBaseFilters.test_args(comparator, **kwargs)
>>>        logic_bool = sppasBaseFilters.fix_logic_bool(**kwargs)
>>>        string_functions = sppasBaseFilters.fix_functions(comparator, **kwargs)
>>>        # search for the persons matching the given filters
>>>        data = sppasFilteredSet()
>>>        for item in self._obj:
>>>            is_matching = sppasStringComparator.match(item.name, string_functions, logic_bool)
>>>            if is_matching is True:
>>>                # Store the item of the object
>>>                data.append(item)
>>>        return data
>>>    def birthdate(self, **kwargs) -> sppasFilteredSet:
>>>        comparator = sppasDatetimeComparator()
>>>        sppasBaseFilters.test_args(comparator, **kwargs)
>>>        logic_bool = sppasBaseFilters.fix_logic_bool(**kwargs)
>>>        date_functions = sppasBaseFilters.fix_functions(comparator, **kwargs)
>>>        data = sppasFilteredSet()
>>>        for item in self._obj:
>>>            if sppasDatetimeComparator.match(item.birthdate, date_functions, logic_bool) is True:
>>>                data.append(item)
>>>        return data
```

Typical usage of such class is:

```python
>>> f = PersonFilter(persons)
>>> f.name(icontains="Arthur")
>>> f.name(startswith="pa", not_endswith='a', logic_bool="and")
>>> f.name(startswith="pa") | f.name(startswith="ta")
>>> f.name(startswith="pa") & f.name(startswith="ta")
```
