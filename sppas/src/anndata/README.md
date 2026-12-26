## Purpose

`anndata` opens the annotated files of many software tools, gives access to their annotations, and saves them.

A document is a `sppasTranscription`. It contains tiers, and a tier contains annotations. An annotation says *what* is
annotated, with its labels, and *where*, with its location.

## Create a document and save it

```python
>>> from sppas.src.anndata import sppasTranscription, sppasTrsRW
>>> from sppas.src.anndata import sppasLocation, sppasInterval, sppasPoint, sppasLabel, sppasTag

>>> trs = sppasTranscription()
>>> tier = trs.create_tier("Words")
>>> for begin, end, word in ((0., 0.8, "hello"), (0.8, 1.5, "world")):
...     location = sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end)))
...     ann = tier.create_annotation(location, sppasLabel(sppasTag(word)))

>>> sppasTrsRW("words.TextGrid").write(trs)
```

The extension of the file is the one of its format. The native format, `.xra`, saves more than any other one: with
another format, a part of the document can be lost.

The first annotation decides what the tier contains: here, the next ones have to be intervals too, with a text. Any
other one is refused, with an exception. An event which has no duration, like a tone, is a `sppasPoint` instead of a
`sppasInterval`, in a tier of its own.

## Open a file and browse its annotations

```python
>>> trs = sppasTrsRW("words.TextGrid").read()
>>> tier = trs.find("Words")
>>> for ann in tier:
...     begin = ann.get_lowest_localization().get_midpoint()
...     end = ann.get_highest_localization().get_midpoint()
...     print(begin, end, ann.get_best_tag().get_content())
0.0 0.8 hello
0.8 1.5 world
```

- `find()` returns None if there is no tier with this name.
- An annotation can have several labels, like the phonemes of a syllable: `get_best_tag()` is the content of the first
  one, and `get_labels()` returns all of them.
- An annotation can have no label: the content is then an empty string.

## Modify an annotation

Always modify the labels with the annotation. It asks its tier if the new ones are accepted, and keeps the previous ones
if they are not:

```python
>>> ann = tier[0]
>>> ann.set_labels(sppasLabel(sppasTag("goodbye")))
>>> try:
...     ann.set_labels(sppasLabel(sppasTag(3, tag_type="int")))
... except TypeError:
...     print("refused")
refused
>>> ann.get_best_tag().get_content()
'goodbye'
```

Never modify a tag or a label which is already in a tier, like with `ann.get_best_tag().set_content(3, "int")`: nothing
is verified, and the tier becomes incoherent.

In the same way, use `set_best_localization()` of the annotation to move it:

```python
>>> ann.set_best_localization(sppasInterval(sppasPoint(0.2), sppasPoint(0.8)))
>>> ann.get_lowest_localization().get_midpoint()
0.2
```

## What can be surprising

**Two different times can be equal.** A point has a radius, which is its vagueness: nobody can say exactly when a sound
begins. Two points are equal if their areas overlap.

```python
>>> sppasPoint(1.000, 0.005) == sppasPoint(1.008, 0.005)
True
>>> sppasPoint(1.000) == sppasPoint(1.008)
False
```

It is the same for a point or a rectangle of an image, if it has a radius.

**A label can have no tag.** It is not an error, and it can be among labels of any type. Its best tag is None:

```python
>>> label = sppasLabel(None)
>>> label.is_tagged()
False
>>> label.get_best() is None
True
```

**The point or the rectangle given by a tag is a copy.** To modify it does not change the annotation:

```python
>>> tag = sppasTag((10, 20, 300, 400), tag_type="rect")
>>> tag.get_typed_content().set_midpoint((0, 0, 1, 1))
>>> tag.get_content()
'(10,20,300,400)'
```
