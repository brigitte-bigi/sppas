# -*- coding: UTF-8 -*-
"""
:filename: sppas.tests.anndata.test_transcription.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test sppasTranscription() class.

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

import unittest

from sppas.src.anndata.anndataexc import TrsAddError
from sppas.src.anndata.anndataexc import TrsRemoveError
from sppas.src.anndata.anndataexc import HierarchyAssociationError

from sppas.src.anndata.ann.annlocation import sppasLocation
from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annotation import sppasAnnotation
from sppas.src.anndata.tier import sppasTier
from sppas.src.anndata.transcription import sppasTranscription
from sppas.src.anndata.media import sppasMedia
from sppas.src.anndata.ctrlvocab import sppasCtrlVocab

# ---------------------------------------------------------------------------


class TestTranscription(unittest.TestCase):

    def setUp(self):
        self.trs = sppasTranscription()
        self.tier1 = self.trs.create_tier(name="tier")
        self.tier2 = self.trs.create_tier(name=" Tier")
        self.tier3 = self.trs.create_tier(name=" Tier2")

    def test_metadata(self):
        trsP = sppasTranscription()
        trsI = sppasTranscription()
        trsP.set_meta("key", "value")
        trsI.set_meta('key', "value")
        self.assertEqual(trsI.get_meta('key'), trsP.get_meta('key'))
        self.assertEqual(trsI.get_meta('toto'), '')

    def test_name(self):
        trsP = sppasTranscription()
        self.assertEqual(len(trsP.get_name()), 36)
        trsP.set_name('test')
        self.assertEqual(trsP.get_name(), 'test')
        trsP.set_name('    \r\t\ntest    \r\t\n')
        self.assertEqual(trsP.get_name(), 'test')
        trsP = sppasTier('    \r\t\ntest    \r\t\n')
        self.assertEqual(trsP.get_name(), 'test')

    def test_tier_is_empty(self):
        trs = sppasTranscription()
        self.assertTrue(trs.is_empty())
        trs.append(sppasTier())
        self.assertFalse(trs.is_empty())

    def test_find(self):
        self.assertEqual(self.trs.find(name="Tier "), self.tier2)
        self.assertEqual(self.trs.find(name="tier2 ", case_sensitive=True), None)
        self.assertEqual(self.trs.find(name="tier2 ", case_sensitive=False), self.tier3)

    def test_tier_append_pop(self):
        trs = sppasTranscription()
        tierA = sppasTier()
        self.assertEqual(len(trs), 0)
        trs.append(tierA)
        self.assertEqual(len(trs), 1)
        with self.assertRaises(TrsAddError):
            trs.append(tierA)
        tier = trs.pop(0)
        self.assertEqual(tier, tierA)
        voc = sppasCtrlVocab("Verbal Strategies")
        m = sppasMedia('filename.wav')
        tierB = sppasTier(ctrl_vocab=voc, media=m)
        trs.append(tierB)
        self.assertEqual(trs.get_ctrl_vocab_from_name("Verbal_Strategies"), voc)
        self.assertEqual(len(trs.get_media_list()), 1)

    def test_rename(self):
        trs = sppasTranscription()
        trs.append(sppasTier("tier"))
        trs.append(sppasTier("tier"))
        trs.create_tier(name="tier")
        self.assertEqual(trs[0].get_name(), u"tier")
        self.assertEqual(trs[1].get_name(), u"tier(2)")
        self.assertEqual(trs[2].get_name(), u"tier(3)")

    def test_rename_tier_of_the_transcription(self):
        """A tier can't be given the name of another tier."""
        trs = sppasTranscription()
        tier_a = trs.create_tier("a")
        tier_b = trs.create_tier("b")
        tier_c = trs.create_tier("c")

        self.assertEqual(tier_b.set_name("a"), "a(2)")
        self.assertEqual(tier_c.set_name("a"), "a(3)")
        self.assertEqual([t.get_name() for t in trs], ["a", "a(2)", "a(3)"])

        # its own name is not the one of another tier
        self.assertEqual(tier_a.set_name("a"), "a")
        self.assertEqual(tier_b.set_name("a(2)"), "a(2)")
        trs.rename_tier(tier_a)
        self.assertEqual(tier_a.get_name(), "a")

        # a name which is no longer used can be given
        tier_a.set_name("b")
        self.assertEqual(tier_c.set_name("a"), "a")

    def test_rename_tier_out_of_the_transcription(self):
        """The name of a tier which is not in the transcription is free."""
        trs = sppasTranscription()
        trs.create_tier("a")
        tier_b = trs.create_tier("b")

        # a copy has the same parent but it is not in its list of tiers
        copied = tier_b.copy()
        self.assertEqual(copied.set_name("a"), "a")
        other = sppasTranscription()
        other.append(copied)
        self.assertEqual(copied.get_name(), "a")

        trs.pop(1)
        self.assertEqual(tier_b.set_name("a"), "a")
        trs.append(tier_b)
        self.assertEqual(tier_b.get_name(), "a(2)")

    def test_rename_empty_name(self):
        """Several tiers without a name are renamed too."""
        trs = sppasTranscription()
        trs.create_tier("")
        trs.create_tier("  ")
        tier = trs.create_tier("a")
        self.assertEqual(tier.set_name(""), "NONAME(3)")
        self.assertEqual([t.get_name() for t in trs],
                         ["NONAME", "NONAME(2)", "NONAME(3)"])

    def test_ctrlvocab(self):
        voc1 = sppasCtrlVocab("Verbal Strategies")
        self.assertTrue(voc1.add(sppasTag("definition")))
        self.assertTrue(voc1.add(sppasTag("example")))
        self.assertTrue(voc1.add(sppasTag("comparison")))
        self.assertTrue(voc1.add(sppasTag("gap filling with sound")))
        self.assertTrue(voc1.add(sppasTag("contrast")))
        voc2 = sppasCtrlVocab("N'importe quoi")
        self.assertTrue(voc2.add(sppasTag("toto")))
        self.assertTrue(voc2.add(sppasTag("titi")))
        self.assertTrue(voc2.add(sppasTag("tutu")))
        trs = sppasTranscription()
        t1 = sppasTier("tier1")
        t2 = sppasTier("tier2")
        trs.append(t1)
        trs.append(t2)
        trs.add_ctrl_vocab(voc1)
        trs.add_ctrl_vocab(voc2)
        t1.set_ctrl_vocab(voc1)
        t2.set_ctrl_vocab(trs.get_ctrl_vocab_from_name("N'importe_quoi"))

        self.assertEqual(t1.get_ctrl_vocab(), voc1)
        self.assertEqual(t2.get_ctrl_vocab(), voc2)
        voc1.add(sppasTag('New entry'))
        self.assertTrue(t1.get_ctrl_vocab().contains(sppasTag('New entry')))
        t2.get_ctrl_vocab().add(sppasTag('Hello'))
        self.assertTrue(t2.get_ctrl_vocab().contains(sppasTag('Hello')))
        self.assertTrue(trs.get_ctrl_vocab_from_name("N'importe_quoi").contains(sppasTag('Hello')))
        self.assertEqual(trs.get_ctrl_vocab_from_name("N'importe_quoi"), voc2)

    def test_ctrlvocab_append_copied_tier(self):
        """A tier copied into another transcription comes with its vocabulary."""
        source, tier = TestTranscription.__create_with_vocab("source", "a")
        target = sppasTranscription("target")

        target.append(tier.copy())
        self.assertEqual(len(target.get_ctrl_vocab_list()), 1)
        self.assertIs(target[0].get_ctrl_vocab(), target.get_ctrl_vocab_from_name("V"))

        # The vocabulary is shared: a tag is added only once.
        target.get_ctrl_vocab_from_name("V").add(sppasTag("new"))
        self.assertTrue(source.get_ctrl_vocab_from_name("V").contains(sppasTag("new")))
        self.assertIs(tier.get_ctrl_vocab(), source.get_ctrl_vocab_from_name("V"))

    def test_ctrlvocab_changed_before_append(self):
        """A tag added between the copy and the append is in the vocabulary."""
        trs, tier = TestTranscription.__create_with_vocab("trs", "a")
        duplicated = tier.copy()
        duplicated.gen_id()
        tier.get_ctrl_vocab().add(sppasTag("new"))

        trs.append(duplicated)
        self.assertEqual(len(trs.get_ctrl_vocab_list()), 1)
        self.assertIs(trs[1].get_ctrl_vocab(), tier.get_ctrl_vocab())

    def test_ctrlvocab_append_same_content(self):
        """A vocabulary with the same name, tags and descriptions is shared."""
        source, tier = TestTranscription.__create_with_vocab("source", "a")
        target, other = TestTranscription.__create_with_vocab("target", "a")

        target.append(tier.copy())
        self.assertEqual(len(target.get_ctrl_vocab_list()), 1)
        self.assertIs(target[1].get_ctrl_vocab(), other.get_ctrl_vocab())

        # In the same transcription too.
        duplicated = tier.copy()
        duplicated.gen_id()
        source.append(duplicated)
        self.assertEqual(len(source.get_ctrl_vocab_list()), 1)
        self.assertIs(source[1].get_ctrl_vocab(), tier.get_ctrl_vocab())

    def test_ctrlvocab_append_same_name(self):
        """A different vocabulary with the same name is renamed with a digit."""
        target, tier_a = TestTranscription.__create_with_vocab("target", "a")
        source_b, tier_b = TestTranscription.__create_with_vocab("source_b", "b")
        source_c, tier_c = TestTranscription.__create_with_vocab("source_c", "c")
        tier_b.get_ctrl_vocab().set_description("About b")
        tier_b.get_ctrl_vocab().set_tag_description(sppasTag("b"), "The tag b")
        tier_b.get_ctrl_vocab().set_meta("language", "fra")

        target.append(tier_b.copy())
        target.append(tier_c.copy())
        duplicated = tier_b.copy()
        duplicated.gen_id()
        target.append(duplicated)

        names = [vocab.get_name() for vocab in target.get_ctrl_vocab_list()]
        self.assertEqual(names, ["V", "V(2)", "V(3)"])
        self.assertEqual([tier.get_ctrl_vocab().get_name() for tier in target], ["V", "V(2)", "V(3)", "V(2)"])
        for tier in target:
            self.assertIs(tier.get_ctrl_vocab(), target.get_ctrl_vocab_from_name(tier.get_ctrl_vocab().get_name()))

        # Nothing is lost in the renamed vocabulary, which has its own identifier.
        renamed = target.get_ctrl_vocab_from_name("V(2)")
        self.assertEqual(renamed.get_description(), "About b")
        self.assertEqual(renamed.get_tag_description(sppasTag("b")), "The tag b")
        self.assertEqual(renamed.get_meta("language"), "fra")
        self.assertNotEqual(renamed.get_id(), tier_b.get_ctrl_vocab().get_id())

        # The transcription the tier comes from is not modified.
        self.assertEqual([vocab.get_name() for vocab in source_b.get_ctrl_vocab_list()], ["V"])
        self.assertIs(tier_b.get_ctrl_vocab(), source_b.get_ctrl_vocab_from_name("V"))
        self.assertTrue(target.get_ctrl_vocab_from_name("V").contains(sppasTag("a")))
        self.assertFalse(target.get_ctrl_vocab_from_name("V").contains(sppasTag("b")))

    def test_ctrlvocab_set_same_name(self):
        """A vocabulary set to a tier of the transcription is renamed too."""
        target, tier = TestTranscription.__create_with_vocab("target", "a")
        added = target.create_tier("added")
        vocab = sppasCtrlVocab("V")
        vocab.add(sppasTag("b"))

        added.set_ctrl_vocab(vocab)
        self.assertEqual([v.get_name() for v in target.get_ctrl_vocab_list()], ["V", "V(2)"])
        self.assertEqual(added.get_ctrl_vocab().get_name(), "V(2)")
        self.assertEqual(tier.get_ctrl_vocab().get_name(), "V")

    def test_ctrlvocab_append_missing_tags(self):
        """A vocabulary in which tags of the tier are missing is accepted."""
        target, tier_a = TestTranscription.__create_with_vocab("target", "a")
        source, tier_b = TestTranscription.__create_with_vocab("source", "b")
        tier_b.get_ctrl_vocab().remove(sppasTag("b"))
        tier_b.get_ctrl_vocab().add(sppasTag("c"))

        target.append(tier_b.copy())
        self.assertEqual(target[1].get_ctrl_vocab().get_name(), "V(2)")
        self.assertEqual(len(target[1]), 1)

    def test_ctrlvocab_add_same_name(self):
        """Adding directly a vocabulary with an already existing name is an error."""
        target, tier = TestTranscription.__create_with_vocab("target", "a")
        with self.assertRaises(TrsAddError):
            target.add_ctrl_vocab(sppasCtrlVocab("V"))

    def test_ctrlvocab_create_from_tier(self):
        """A vocabulary created from the labels of a tier is in the transcription."""
        trs, tier = TestTranscription.__create_with_vocab("trs", "a")
        tier.create_ctrl_vocab("New")
        self.assertEqual([vocab.get_name() for vocab in trs.get_ctrl_vocab_list()], ["V", "New"])
        self.assertIs(tier.get_ctrl_vocab(), trs.get_ctrl_vocab_from_name("New"))
        self.assertTrue(tier.get_ctrl_vocab().contains(sppasTag("a")))

        # The name is already the one of a different vocabulary.
        other = trs.create_tier("other")
        other.create_annotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))),
                                sppasLabel(sppasTag("b")))
        other.create_ctrl_vocab("New")
        self.assertEqual(other.get_ctrl_vocab().get_name(), "New(2)")
        self.assertIs(other.get_ctrl_vocab(), trs.get_ctrl_vocab_from_name("New(2)"))
        self.assertFalse(tier.get_ctrl_vocab().contains(sppasTag("b")))

    @staticmethod
    def __create_with_vocab(name, content):
        """Return a transcription and its tier, with the vocabulary "V".

        :param name: (str) Name of the transcription, and of its tier
        :param content: (str) The tag of the annotation, and of the vocabulary
        :return: (sppasTranscription, sppasTier)

        """
        vocab = sppasCtrlVocab("V")
        vocab.add(sppasTag(content))
        trs = sppasTranscription(name)
        tier = trs.create_tier(name, ctrl_vocab=vocab)
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))),
                               sppasLabel(sppasTag(content)))
        return trs, tier

    def test_media(self):
        m1 = sppasMedia('filename.wav')
        self.trs.add_media(m1)
        self.assertEqual(len(self.trs.get_media_list()), 1)
        m2 = sppasMedia('filename.avi')
        self.trs.add_media(m2)
        self.assertEqual(len(self.trs.get_media_list()), 2)
        with self.assertRaises(ValueError):
            self.trs.add_media(m1)
        self.tier1.set_media(m1)
        self.assertEqual(self.tier1.get_media(), m1)
        self.trs.remove_media(m1)
        self.assertEqual(self.tier1.get_media(), None)

    def test_tier_split_annotation(self):
        """Test split of an annotation in a tier."""
        a = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))))
        parent = sppasTier("test")
        parent.append(a)
        child = sppasTier("child")
        child.append(a.copy())

        trs = sppasTranscription()
        trs.append(parent)
        trs.append(child)

        # Hierarchy
        trs.add_hierarchy_link("TimeAssociation", parent, child)
        parent.validate()
        child.validate()

        with self.assertRaises(HierarchyAssociationError):
            parent.split(0)
        with self.assertRaises(HierarchyAssociationError):
            child.split(0)

    def test_tier_merge_annotation(self):
        """Test merge of an annotation in a tier."""
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))))
        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(4), sppasPoint(5))))
        parent = sppasTier("test")
        parent.append(a1)
        parent.append(a2)
        child = sppasTier("child")
        child.append(a1.copy())
        child.append(a2.copy())

        trs = sppasTranscription()
        trs.append(parent)
        trs.append(child)

        # Hierarchy
        trs.add_hierarchy_link("TimeAssociation", parent, child)
        parent.validate()
        child.validate()

        with self.assertRaises(HierarchyAssociationError):
            parent.merge(0, direction=1)
        with self.assertRaises(HierarchyAssociationError):
            child.merge(0, direction=1)

    def test_tier_pop(self):
        """Test pop of an annotation in a tier."""
        a = sppasAnnotation(
            sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))))
        parent = sppasTier("parent")
        parent.append(a)
        child = sppasTier("child")
        child.append(a.copy())

        trs = sppasTranscription()
        trs.append(parent)
        trs.append(child)

        # Hierarchy
        trs.add_hierarchy_link("TimeAssociation", parent, child)
        parent.validate()
        child.validate()

        with self.assertRaises(HierarchyAssociationError):
            parent.pop(0)
        with self.assertRaises(HierarchyAssociationError):
            child.pop(0)

    def test_tier_remove(self):
        """Test pop of an annotation in a tier."""
        a = sppasAnnotation(
            sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))))
        parent = sppasTier("parent")
        parent.append(a)
        child = sppasTier("child")
        ac = a.copy()
        child.append(ac)

        trs = sppasTranscription()
        trs.append(parent)
        trs.append(child)

        # Hierarchy
        trs.add_hierarchy_link("TimeAssociation", parent, child)
        parent.validate()
        child.validate()

        with self.assertRaises(HierarchyAssociationError):
            parent.remove(a.get_lowest_localization(), a.get_highest_localization())
        with self.assertRaises(HierarchyAssociationError):
            child.remove(1, 3)

    # -----------------------------------------------------------------------

    def test_tiers_with_same_annotations(self):
        """Two tiers with the same annotations are two different tiers."""
        trs = sppasTranscription("trs")
        trs.create_tier("a")
        tier_b = trs.create_tier("b")
        self.assertEqual(1, trs.get_tier_index("b"))
        self.assertTrue(tier_b in trs)
        self.assertTrue(tier_b.copy() in trs)
        self.assertIs(tier_b, trs.pop(trs.get_tier_index("b")))
        self.assertEqual(["a"], [tier.get_name() for tier in trs])

    # -----------------------------------------------------------------------

    def test_remove_missing(self):
        trs = sppasTranscription("trs")
        with self.assertRaises(TrsRemoveError):
            trs.remove_media(sppasMedia("audio.wav"))
        with self.assertRaises(TrsRemoveError):
            trs.remove_ctrl_vocab(sppasCtrlVocab("vocab"))

    # -----------------------------------------------------------------------

    def test_set_tier_index(self):
        """No tier is lost if the index is not valid."""
        trs = sppasTranscription("trs")
        tiers = [trs.create_tier(name) for name in ("a", "b", "c")]
        for index in ("1", None, 1.5):
            with self.assertRaises(IndexError):
                trs.set_tier_index_id(tiers[1].get_id(), index)
            with self.assertRaises(IndexError):
                trs.set_tier_index("b", index)
            self.assertEqual(["a", "b", "c"], [tier.get_name() for tier in trs])
        trs.set_tier_index_id(tiers[2].get_id(), 0)
        trs.set_tier_index("a", 2)
        self.assertEqual(["c", "b", "a"], [tier.get_name() for tier in trs])

    # -----------------------------------------------------------------------

    def test_max_loc_nested(self):
        """The last annotation is inside the first one."""
        trs = sppasTranscription("trs")
        tier = trs.create_tier("tier")
        for begin, end in ((0, 10), (2, 5)):
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))))
        self.assertEqual(10, trs.get_max_loc().get_midpoint())
        self.assertEqual(0, trs.get_min_loc().get_midpoint())

        # the last annotation is shorter than the radius
        trs = sppasTranscription("trs")
        tier = trs.create_tier("tier")
        for begin, end in ((0., 1.), (1., 1.03)):
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin, 0.01), sppasPoint(end, 0.04))))
        self.assertEqual(1.03, trs.get_max_loc().get_midpoint())

    # -----------------------------------------------------------------------

    def test_license(self):
        """The address is the one of the license."""
        trs = sppasTranscription()
        self.assertEqual("GNU AGPL V3", trs.get_meta("file_license_text_0"))
        self.assertEqual("https://www.gnu.org/licenses/agpl-3.0.en.html", trs.get_meta("file_license_url_0"))
