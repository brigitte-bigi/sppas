## Purpose

`anndata` represents annotated data, and reads and writes them in several file formats.

This document describes the sub-package `ann`: the annotations, with their labels and their location.
The tiers, the transcriptions and the file formats are not described here.

## The annotation

A `sppasAnnotation` answers two questions: *what* is annotated, with a list of labels, and *where*, with a location.
Both of them can have alternatives, each one with a score.

```
sppasAnnotation
   |-- sppasLocation: one or several alternative localizations
   |      |-- sppasPoint, sppasInterval or sppasDisjoint, with a score
   |-- list of sppasLabel
          |-- one or several alternative sppasTag, with a score
```

```python
>>> from sppas.src.anndata import sppasAnnotation, sppasLocation, sppasInterval, sppasPoint, sppasLabel, sppasTag
>>> location = sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(2.5)))
>>> ann = sppasAnnotation(location, sppasLabel(sppasTag("hello")))
>>> ann.get_best_tag().get_content()
'hello'
>>> ann.location_is_interval()
True
```

- An annotation has at least one localization, and it can have no label.
- All the labels of an annotation have the same type. A label can have no tag: it has no type, and it can be before or
  after any other one.
- An annotation has metadata, and one of them is its identifier `id`. A copy of an annotation has the same `id`.
- If the annotation has a parent, which is a tier, the parent validates its labels and its location.

## The labels: `annlabel`

### Tag

A `sppasTag` is a content with a type: `str`, which is the default one, `int`, `float`, `bool`, `point` or `rect`.
`get_content()` returns the content in a string and `get_typed_content()` returns the content in its own type.

```python
>>> tag = sppasTag("2", tag_type="int")
>>> tag.get_content()
'2'
>>> tag.get_typed_content()
2
```

The types `point` and `rect` represent an area of an image: their typed content is a `sppasFuzzyPoint` or a
`sppasFuzzyRect`, with an optional radius which is the vagueness around the coordinates. A radius can't be negative.
`get_typed_content()` returns a copy of it: to modify this copy does not change the tag.

- Two points are equal if the difference of their x, and the one of their y, are lower or equal than the sum of both
  radius.
- Two rects without radius, or with a radius of 0, are equal only if they have the same coordinates. If at least one of
  them has a radius, they are also equal if more than 50 percent of the area of one of them, including its radius, is
  overlapped by the other one.

A tag of type `point` or `rect` is only equal to a tag of its type.

### Label

A `sppasLabel` is a list of alternative tags, which all have the same type. Each tag has a score, or None.
`get_best()` returns the tag with the highest score. When a tag is appended and is already in the label, its score is
added to the existing one.

```python
>>> label = sppasLabel([sppasTag("a"), sppasTag("b")], [0.2, 0.7])
>>> label.get_best().get_content()
'b'
>>> label.append(sppasTag("a"), 0.6)
False
>>> label.get_best().get_content()
'a'
```

## The location: `annlocation`

### Localizations

There are three kinds of localization, all of them inherited from `sppasBaseLocalization`:

- `sppasPoint`: a midpoint, and a radius which is its vagueness, or None. The midpoint is either an `int`, like the rank
  of an image, or a `float`, like a time in seconds. The radius has the same type as the midpoint.
- `sppasInterval`: two points, the begin and the end. Both midpoints have the same type, and the one of the begin is
  strictly lower than the one of the end.
- `sppasDisjoint`: a list of intervals.

Two intervals can be merged with `union()`, from the lowest begin to the highest end, and `combine()` returns their
intersection. If the intersection is empty or is a point, `combine()` raises an `IntervalBoundsError`.

A `sppasLocation` is a list of alternative localizations, which are all of the same kind, each one with a score or None.
The same localization can't be twice in the list.

### Vagueness

The comparisons take into account the radius. For a point x with a radius rx and a point y with a radius ry:

- x = y if |x - y| <= rx + ry
- x < y if x is not equal to y, and the midpoint of x is lower than the one of y
- x > y if x is not equal to y, and the midpoint of x is greater than the one of y

```python
>>> sppasPoint(1., 0.005) == sppasPoint(1.008, 0.005)
True
>>> sppasPoint(1.) == sppasPoint(1.008)
False
```

Such an equality is not transitive: x can be equal to y, and y to z, without x being equal to z.

### Duration

`duration()` returns a `sppasDuration`: a value, and a margin which is its vagueness. The margin is the sum of both
radius of an interval. The duration of a point is 0, and the one of a disjoint is the sum of the durations of its
intervals. The comparisons of durations take into account the margin, like the ones of points.

```python
>>> duration = sppasInterval(sppasPoint(1), sppasPoint(4)).duration()
>>> duration.get_value()
3.0
>>> duration == 3
True
```

## Comparators

These classes are inherited from `sppasBaseComparator` of the package `filters`. They give the functions which are used to
select annotations:

- `sppasTagCompare`: the content of a tag: `exact`, `contains`, `startswith`, `endswith`, each one also with the
  prefix "i" to be case-insensitive, and `regexp`; `equal`, `greater` and `lower` for numbers; `bool` for booleans.
- `sppasDurationCompare`: the duration: `eq`, `ne`, `gt`, `lt`, `ge` and `le`.
- `sppasLocalizationCompare`: the position in time: `rangefrom` and `rangeto`.
- `sppasIntervalCompare`: the relation between two localizations. They are the ones of the Allen's interval algebra, like
  `before`, `meets`, `overlaps` or `during`, and some of the ones of INDU, which add the comparison of the durations, like
  `before_greater`.

`match()` of a label, `match_duration()` and `match_localization()` of a location apply a list of such functions, each
one with a value and a boolean to reverse it. Only one of the alternatives has to match.

```python
>>> from sppas.src.anndata import sppasTagCompare
>>> compare = sppasTagCompare()
>>> label.match([(compare.get("exact"), "b", False)])
True
```

A `sppasAnnSet` is the result of such a selection: a set of annotations, each one with a list of values. `to_tier()`
creates a tier with a copy of these annotations.
