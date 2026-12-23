# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_num2text.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Text Normalization automatic annotation.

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

import os
import unittest

from sppas.core.config import paths
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.core.coreutils import u
from sppas.src.resources import sppasDictRepl
from sppas.src.annotations.TextNorm.num2letter import sppasNum
from sppas.src.annotations.TextNorm.num2text.construct import sppasNumConstructor
from sppas.src.annotations.TextNorm.num2text.num_asian_lang import sppasNumAsianType
from sppas.src.annotations.TextNorm.num2text.num_base import sppasNumBase
from sppas.src.annotations.TextNorm.num2text.num_europ_lang import sppasNumEuropeanType

# ---------------------------------------------------------------------------


ref_spa = [
    u("cero"),
    u("uno"),
    u("dos"),
    u("tres"),
    u("cuatro"),
    u("cinco"),
    u("seis"),
    u("siete"),
    u("ocho"),
    u("nueve"),
    u("diez"),
    u("once"),
    u("doce"),
    u("trece"),
    u("catorce"),
    u("quince"),
    u("dieciséis"),
    u("diecisiete"),
    u("dieciocho"),
    u("diecinueve"),
    u("veinte"),
    u("veintiuno"),
    u("veintidós"),
    u("veintitrés"),
    u("veinticuatro"),
    u("veinticinco"),
    u("veintiséis"),
    u("veintisiete"),
    u("veintiocho"),
    u("veintinueve"),
    u("treinta"),
    u("treinta-y-uno"),
    u("treinta-y-dos"),
    u("treinta-y-tres"),
    u("treinta-y-cuatro"),
    u("treinta-y-cinco"),
    u("treinta-y-seis"),
    u("treinta-y-siete"),
    u("treinta-y-ocho"),
    u("treinta-y-nueve"),
    u("cuarenta")
]

# ---------------------------------------------------------------------------


class TestNum2Text(unittest.TestCase):

    def setUp(self):

        class Hello(object):
            def __init__(self):
                pass
        self.hello = Hello()

        # Dictionaries actually created in normalize.py
        self.dict_fra = sppasDictRepl(os.path.join(paths.resources, 'num', 'fra_num.repl'), nodump=True)
        self.dict_eng = sppasDictRepl(os.path.join(paths.resources, 'num', 'eng_num.repl'), nodump=True)
        self.dict_jpn = sppasDictRepl(os.path.join(paths.resources, 'num', 'jpn_num.repl'), nodump=True)
        self.dict_spa = sppasDictRepl(os.path.join(paths.resources, 'num', 'spa_num.repl'), nodump=True)
        self.dict_por = sppasDictRepl(os.path.join(paths.resources, 'num', 'por_num.repl'), nodump=True)
        self.dict_ita = sppasDictRepl(os.path.join(paths.resources, 'num', 'ita_num.repl'), nodump=True)
        self.dict_khm = sppasDictRepl(os.path.join(paths.resources, 'num', 'khm_num.repl'), nodump=True)
        self.dict_pol = sppasDictRepl(os.path.join(paths.resources, 'num', 'pol_num.repl'), nodump=True)
        self.dict_vie = sppasDictRepl(os.path.join(paths.resources, 'num', 'vie_num.repl'), nodump=True)
        self.dict_cmn = sppasDictRepl(os.path.join(paths.resources, 'num', 'cmn_num.repl'), nodump=True)

        # new converter
        self.num_fra = sppasNumConstructor.construct('fra', self.dict_fra)
        self.num_eng = sppasNumConstructor.construct('eng', self.dict_eng)
        self.num_jpn = sppasNumConstructor.construct('jpn', self.dict_jpn)
        self.num_spa = sppasNumConstructor.construct('spa', self.dict_spa)
        self.num_por = sppasNumConstructor.construct('por', self.dict_por)
        self.num_ita = sppasNumConstructor.construct('ita', self.dict_ita)
        self.num_khm = sppasNumConstructor.construct('khm', self.dict_khm)
        self.num_pol = sppasNumConstructor.construct('pol', self.dict_pol)
        self.num_vie = sppasNumConstructor.construct('vie', self.dict_vie)
        self.num_cmn = sppasNumConstructor.construct('cmn', self.dict_cmn)

        # old converter
        self.old_num_fra = sppasNum('fra')
        self.old_num_eng = sppasNum('eng')
        self.old_num_jpn = sppasNum('jpn')
        self.old_num_spa = sppasNum('spa')
        self.old_num_por = sppasNum('por')
        self.old_num_ita = sppasNum('ita')
        self.old_num_khm = sppasNum('khm')
        self.old_num_pol = sppasNum('pol')
        self.old_num_vie = sppasNum('vie')
        self.old_num_cmn = sppasNum('cmn')

    # -----------------------------------------------------------------------

    def test_exc(self):
        # Known language
        with self.assertRaises(ValueError):
            self.num_fra.convert('3.0')

        with self.assertRaises(sppasKeyError):
            sppasNumConstructor.construct(18, self.dict_eng)

        with self.assertRaises(sppasTypeError) as error:
            sppasNumConstructor.construct('fra', 18)
            self.assertTrue(isinstance(error.exception, sppasValueError))

        with self.assertRaises(sppasKeyError):
            sppasNumConstructor.construct('ger')

    # -----------------------------------------------------------------------

    def test_convert(self):
        res_million_fra = self.num_fra.convert(1000000)
        res_eng = self.num_eng.convert(123456789)
        res_zero_english = self.num_eng.convert('00000123')
        res_jpn = self.num_jpn.convert(123456789)
        res_jpn_twenty = self.num_jpn.convert(22)

        self.assertEqual('un_million', res_million_fra)
        self.assertEqual('hundred_twenty_three_million_four_hundred_fifty_six_thousand_seven_hundred_eighty_nine', res_eng)
        self.assertEqual('zero_zero_zero_zero_zero_hundred_twenty_three', res_zero_english)
        self.assertEqual(u('一億二千三百四十五万六千七百八十九'), res_jpn)
        self.assertEqual(u('二十二'), res_jpn_twenty)

    # -----------------------------------------------------------------------

    def test_fra(self):
        """... number to letter in French """
        self.assertEqual(u("trois"),
                         self.num_fra.convert("3"))

        self.assertEqual(u("zéro_trois"),
                         self.num_fra.convert("03"))

        self.assertEqual(u("douze"),
                         self.num_fra.convert("12"))

        self.assertEqual(u("cent_vingt_trois"),
                         self.num_fra.convert("123"))

        self.assertEqual(u("cent_vingt-et-un"),
                         self.num_fra.convert("121"))

        self.assertEqual('cent_vingt_trois_million_quatre_cent_cinquante_six_mille_sept_cent_quatre-vingt_neuf',
                         self.num_fra.convert(123456789))

    # -----------------------------------------------------------------------

    def test_spa(self):
        """... number to letter in Spanish  """
        ret = [self.num_spa.convert(i) for i in range(41)]
        self.assertEqual(ref_spa, ret)

        self.assertEqual(u("mil-doscientos-cuarenta-y-uno"),
                         self.num_spa.convert(1241))

        self.assertEqual(u("dos-millones-trescientos-cuarenta-y-seis-mil-veintidós"),
                         self.num_spa.convert(2346022))

        self.assertEqual(u("trescientos-ochenta-y-dos-mil-ciento-veintiuno"),
                         self.num_spa.convert(382121))

        self.assertEqual(u("setecientos-treinta-y-nueve-mil-cuatrocientos-noventa-y-nueve"),
                         self.num_spa.convert(739499))

    # -----------------------------------------------------------------------

    def test_por(self):
        """... number to letter in portuguese"""
        numbers = list(range(100)) + list(range(200, 500))
        por_old_conv = [self.old_num_por.convert(str(i)) for i in numbers]
        por_new_conv = [self.num_por.convert(i) for i in numbers]

        self.assertEqual(por_old_conv, por_new_conv)

        self.assertEqual(u('mil'), self.num_por.convert(1000))
        self.assertEqual(u('mil-e-um'), self.num_por.convert(1001))
        self.assertEqual(u('mil-e-duzentos'), self.num_por.convert(1200))
        self.assertEqual(u('mil-duzentos-e-trinta-e-quatro'), self.num_por.convert(1234))

        self.assertEqual(u('um-milhão-duzentos-e-seis'), self.num_por.convert(1000206))

        self.assertEqual(u('setecentos-milhões-quatrocentos-e-seis'), self.num_por.convert(700000406))

    # -----------------------------------------------------------------------

    def test_ita(self):
        """... number to letter in italian"""
        self.assertEqual(u('nove'), self.num_ita.convert(9))
        self.assertEqual(u('ventidue'), self.num_ita.convert(22))
        self.assertEqual(u('quattrocentosessantadue'), self.num_ita.convert(462))
        self.assertEqual(u('settemiladuecentoquarantacinque'), self.num_ita.convert(7245))
        self.assertEqual(u('un_milione_duemilaottantadue'), self.num_ita.convert(1002082))
        self.assertEqual(u('un_miliardo_duemilaottantadue'), self.num_ita.convert(1000002082))

    # -----------------------------------------------------------------------

    def test_khm(self):
        """... number to letter in Khmer"""
        self.assertEqual(u('ប្រាំបួន'), self.num_khm.convert(9))
        self.assertEqual(u('ម្ភៃពីរ'), self.num_khm.convert(22))
        self.assertEqual(u('បួនរយហុកសិបពីរ'), self.num_khm.convert(462))
        self.assertEqual(u('ប្រាំពីរពាន់ពីររយសែសិបប្រាំ'), self.num_khm.convert(7245))
        self.assertEqual(u('មួយយលានពីរពាន់ប៉ែតសិបពីរ'), self.num_khm.convert(1002082))
        self.assertEqual(u('មួយយពាន់លានពីរពាន់ប៉ែតសិបពីរ'), self.num_khm.convert(1000002082))

    # -----------------------------------------------------------------------

    def test_pol(self):
        """... number to letter in Polish"""
        numbers = list(range(2, 9)) + list(range(10, 20))
        pol_old_conv_for_tenth = [self.old_num_pol.convert(str(i)) for i in numbers]
        pol_new_conv_for_tenth = [self.num_pol.convert(i) for i in numbers]

        self.assertEqual(pol_old_conv_for_tenth, pol_new_conv_for_tenth)

        self.assertEqual(u('dwadzieścia_dwa'), self.num_pol.convert(22))
        self.assertEqual(u('czterysta_sześćdziesiąt_dwa'), self.num_pol.convert(462))
        self.assertEqual(u('siedem_tysięcy_dwieście_czterdzieści_pięć'), self.num_pol.convert(7245))
        self.assertEqual(u('milion_dwa_tysiące_osiemdziesiąt_dwa'), self.num_pol.convert(1002082))
        self.assertEqual(u('miliard_dwa_tysiące_osiemdziesiąt_dwa'), self.num_pol.convert(1000002082))

    # -----------------------------------------------------------------------

    def test_vie(self):
        """... number to letter in Vietnamese"""
        self.assertEqual(u('hai_mươi_hai'), self.num_vie.convert(22))
        self.assertEqual(u('bốn_trăm_sáu_mươi_hai'), self.num_vie.convert(462))
        self.assertEqual(u('bảy_nghìn_hai_trăm_bốn_mươi_lăm'), self.num_vie.convert(7245))
        self.assertEqual(u('một_triệu_hai_nghìn_tám_mươi_hai'), self.num_vie.convert(1002082))
        self.assertEqual(u('một_tỷ_hai_nghìn_tám_mươi_hai'), self.num_vie.convert(1000002082))

    # -----------------------------------------------------------------------

    def test_cmn(self):
        """... number to letter in mandarin chinese"""
        cmn_old_conv_for_hundreds = [self.old_num_cmn.convert(str(i)) for i in range(20, 110)]
        cmn_new_conv_for_hundreds = [self.num_cmn.convert(i) for i in range(20, 110)]

        self.assertEqual(cmn_old_conv_for_hundreds, cmn_new_conv_for_hundreds)

        self.assertEqual(u('二十二'), self.num_cmn.convert(22))
        self.assertEqual(u('四百六十二'), self.num_cmn.convert(462))
        self.assertEqual(u('七千二百四十五'), self.num_cmn.convert(7245))
        self.assertEqual(u('一百万二千零八十二'), self.num_cmn.convert(1002082))
        self.assertEqual(u('十亿零二千零八十二'), self.num_cmn.convert(1000002082))

# ---------------------------------------------------------------------------


class TestNumBaseLanguage(unittest.TestCase):
    """The language of the numbers, and its dictionary."""

    @staticmethod
    def create(five, numbers):
        """Return a dictionary with the given numbers, and the given text for 5."""
        dictionary = sppasDictRepl()
        for i in numbers:
            if i != 5:
                dictionary.add(str(i), "n" + str(i))
        dictionary.add("5", five)
        return dictionary

    # -----------------------------------------------------------------------

    def setUp(self):
        self.eng = self.create("five", sppasNumEuropeanType.NUMBER_LIST)
        self.fra = self.create("cinq", sppasNumEuropeanType.NUMBER_LIST)
        self.jpn = self.create("五", sppasNumAsianType.NUMBER_LIST)
        self.cmn = self.create("伍", sppasNumAsianType.NUMBER_LIST)

    # -----------------------------------------------------------------------

    def test_set_lang(self):
        """The numbers are the ones of the given dictionary."""
        num = sppasNumEuropeanType("eng", self.eng)
        self.assertEqual("five", num.convert(5))
        num.set_lang("fra", self.fra)
        self.assertEqual("fra", num.get_lang())
        self.assertEqual("cinq", num.convert(5))

        num = sppasNumAsianType("jpn", self.jpn)
        self.assertEqual("五", num.convert(5))
        num.set_lang("cmn", self.cmn)
        self.assertEqual("cmn", num.get_lang())
        self.assertEqual("伍", num.convert(5))

        # An unknown language is "und".
        for lang in ("und", "xxx", None):
            num = sppasNumBase("eng", self.eng)
            num.set_lang(lang, self.eng)
            for instance in (num, sppasNumBase(lang, self.eng)):
                self.assertEqual("und", instance.get_lang())
                self.assertEqual(0, len(instance._get_lang_dict()))

    # -----------------------------------------------------------------------

    def test_create_or_set(self):
        """A language and a dictionary are accepted or refused the same way; if refused, the former ones are kept."""
        small = sppasDictRepl()
        small.add("5", "cinq")
        for cls, lang, dictionary in (
                (sppasNumBase, "und", None),
                (sppasNumEuropeanType, "eng", self.eng),
                (sppasNumAsianType, "jpn", self.jpn)):
            for new_lang in (None, "und", "xxx", "fra", "vie", "cmn"):
                for new_dictionary in (None, {"5": "cinq"}, small, self.fra, self.cmn):
                    num = cls(lang, dictionary)
                    try:
                        created = cls(new_lang, new_dictionary)
                    except (sppasTypeError, sppasValueError) as e:
                        with self.assertRaises(type(e)) as raised:
                            num.set_lang(new_lang, new_dictionary)
                        self.assertEqual(str(e), str(raised.exception))
                        created = cls(lang, dictionary)
                    else:
                        num.set_lang(new_lang, new_dictionary)
                    self.assertEqual(created.get_lang(), num.get_lang())
                    self.assertEqual(str(created._get_lang_dict()), str(num._get_lang_dict()))

    # -----------------------------------------------------------------------

    def test_a_number_is_missing(self):
        """The dictionary is refused, even if a language which requires other numbers was created since then."""
        num = sppasNumEuropeanType("eng", self.eng)
        former = sppasNumEuropeanType.NUMBER_LIST
        self.addCleanup(setattr, sppasNumEuropeanType, "NUMBER_LIST", former)
        sppasNumEuropeanType.NUMBER_LIST = former + (21,)
        num.set_lang("fra", self.fra)
        self.fra.pop("1000")
        with self.assertRaises(sppasValueError):
            num.set_lang("eng", self.fra)
        self.assertEqual("fra", num.get_lang())

# ---------------------------------------------------------------------------


class TestJapaneseNumbers(unittest.TestCase):
    """The numbers in Japanese, with a dictionary which does not depend on the resources."""

    NUMBERS = {
        "0": "ゼロ", "1": "一", "2": "二", "3": "三", "4": "四", "5": "五", "6": "六", "7": "七", "8": "八", "9": "九",
        "10": "十", "20": "二十", "30": "三十", "40": "四十", "50": "五十", "60": "六十", "70": "七十", "80": "八十",
        "90": "九十", "100": "百", "1000": "千", "10000": "万", "100000000": "億"
    }

    def setUp(self):
        dictionary = sppasDictRepl()
        for number in self.NUMBERS:
            dictionary.add(number, self.NUMBERS[number])
        self.num = sppasNumConstructor.construct("jpn", dictionary)

    # -----------------------------------------------------------------------

    def test_hundred_millions(self):
        """The numbers are counted in hundreds of millions, then in tens of thousands."""
        for number, expected in (
                (99999999, "九千九百九十九万九千九百九十九"),
                (100000000, "一億"),
                (100000005, "一億五"),
                (123456789, "一億二千三百四十五万六千七百八十九"),
                (200000000, "二億"),
                (320000000, "三億二千万"),
                (1000000000, "十億"),
                (1200000000, "十二億"),
                (1234567890, "十二億三千四百五十六万七千八百九十"),
                (100000000000, "一千億"),
                (1000000000000, "一万億")):
            self.assertEqual(expected, self.num.convert(number))

    # -----------------------------------------------------------------------

    def test_no_zero_at_the_end(self):
        """A round number does not end with a zero."""
        for number, expected in (
                (0, "ゼロ"), (10, "十"), (100, "百"), (200, "二百"), (1000, "千"), (1200, "千二百"), (2000, "二千"),
                (10000, "一万"), (120000, "十二万"), (12340000, "一千二百三十四万"), (20000000, "二千万")):
            self.assertEqual(expected, self.num.convert(number))

# ---------------------------------------------------------------------------


class TestMandarinNumbers(unittest.TestCase):
    """The numbers in Mandarin Chinese, with a dictionary which does not depend on the resources."""

    NUMBERS = {
        "0": "零", "1": "一", "2": "二", "3": "三", "4": "四", "5": "五", "6": "六", "7": "七", "8": "八", "9": "九",
        "10": "十", "20": "二十", "30": "三十", "40": "四十", "50": "五十", "60": "六十", "70": "七十", "80": "八十",
        "90": "九十", "100": "百", "1000": "千", "10000": "万", "100000000": "亿", "1000000000": "十亿"
    }

    def setUp(self):
        dictionary = sppasDictRepl()
        for number in self.NUMBERS:
            dictionary.add(number, self.NUMBERS[number])
        self.num = sppasNumConstructor.construct("cmn", dictionary)

    # -----------------------------------------------------------------------

    def test_hundred_millions(self):
        """The numbers are counted in hundreds of millions, then in tens of thousands."""
        for number, expected in (
                (100000000, "一亿"),
                (120000000, "一亿二千万"),
                (200000000, "二亿"),
                (320000000, "三亿二千万"),
                (1000000000, "十亿"),
                (100000005, "一亿零五"),
                (1000002082, "十亿零二千零八十二"),
                (1200000000, "十二亿"),
                (2000000000, "二十亿"),
                (20000000000, "二百亿"),
                (100000000000, "一千亿"),
                (1000000000000, "一万亿")):
            self.assertEqual(expected, self.num.convert(number))

    # -----------------------------------------------------------------------

    def test_no_zero_at_the_end(self):
        """A round number does not end with a zero."""
        for number, expected in (
                (0, "零"), (10, "十"), (100, "一百"), (200, "二百"), (900, "九百"), (1000, "一千"), (1200, "一千二百"),
                (2000, "二千"), (10000, "一万"), (120000, "十二万"), (2000000, "二百万"), (20000000, "二千万")):
            self.assertEqual(expected, self.num.convert(number))

    # -----------------------------------------------------------------------

    def test_inside(self):
        """One zero stands for the missing digits, and the tens are counted from one to nine."""
        for number, expected in (
                (101, "一百零一"), (110, "一百一十"), (462, "四百六十二"), (1001, "一千零一"), (1010, "一千零一十"),
                (7245, "七千二百四十五"), (1002082, "一百万二千零八十二"), (100150000, "一亿零一十五万"),
                (1234567890, "十二亿三千四百五十六万七千八百九十")):
            self.assertEqual(expected, self.num.convert(number))

# ---------------------------------------------------------------------------


class TestCantoneseNumbers(unittest.TestCase):
    """The numbers in Cantonese, with a dictionary which does not depend on the resources."""

    NUMBERS = {
        "0": "零", "1": "一", "2": "二", "3": "三", "4": "四", "5": "五", "6": "六", "7": "七", "8": "八", "9": "九",
        "10": "十", "11": "十一", "12": "十二", "13": "十三", "14": "十四", "15": "十五", "16": "十六", "17": "十七",
        "18": "十八", "19": "十九", "20": "二十", "30": "三十", "40": "四十", "50": "五十", "60": "六十", "70": "七十",
        "80": "八十", "90": "九十", "100": "百", "1000": "千", "10000": "萬", "1000000": "一百萬", "100000000": "億",
        "1000000000": "十億"
    }

    def setUp(self):
        self.dictionary = sppasDictRepl()
        for number in self.NUMBERS:
            self.dictionary.add(number, self.NUMBERS[number])
        self.num = sppasNumConstructor.construct("yue", self.dictionary)

    # -----------------------------------------------------------------------

    def test_convert(self):
        """The numbers are converted, from the units to the hundreds of millions."""
        self.assertEqual("yue", self.num.get_lang())
        for number, expected in (
                (0, "零"), (7, "七"), (10, "十"), (12, "十二"), (20, "二十"), (22, "二十二"),
                (100, "一百"), (200, "二百"), (462, "四百六十二"), (1000, "一千"), (7245, "七千二百四十五"),
                (10000, "一萬"), (120000, "十二萬"), (1000000, "一百萬"), (20000000, "二千萬"),
                (100000000, "一億"), (320000000, "三億二千萬"), (1000000000, "十億"), (1200000000, "十二億"),
                (123456789, "一億二千三百四十五萬六千七百八十九"), (1000000000000, "一萬億")):
            self.assertEqual(expected, self.num.convert(number))

    # -----------------------------------------------------------------------

    def test_zero_inside(self):
        """One zero stands for the digits which are missing inside a number."""
        for number, expected in (
                (101, "一百零一"), (1001, "一千零一"), (1020, "一千零二十"), (1002082, "一百萬二千零八十二"),
                (10001, "一萬零一"), (100000005, "一億零五"), (100010000, "一億零一萬")):
            self.assertEqual(expected, self.num.convert(number))

    # -----------------------------------------------------------------------

    def test_ten_inside(self):
        """The tens are counted from one to nine when they follow something else."""
        for number, expected in (
                (110, "一百一十"), (215, "二百一十五"), (1010, "一千零一十"), (110000, "十一萬"), (100012, "十萬零一十二"),
                (100150000, "一億零一十五萬")):
            self.assertEqual(expected, self.num.convert(number))

    # -----------------------------------------------------------------------

    def test_a_number_is_missing(self):
        """The dictionary is refused if there is no word to count in tens of thousands or in hundreds of millions."""
        for number in ("10000", "100000000"):
            dictionary = sppasDictRepl()
            for i in self.NUMBERS:
                if i != number:
                    dictionary.add(i, self.NUMBERS[i])
            with self.assertRaises(sppasValueError):
                sppasNumConstructor.construct("yue", dictionary)

# ---------------------------------------------------------------------------


class TestEuropeanNumbers(unittest.TestCase):
    """The numbers in the European languages, with dictionaries which do not depend on the resources."""

    KEYS = list(range(21)) + list(range(30, 100, 10)) + [100, 1000, 1000000, 1000000000]

    def create(self, lang, words, others=None):
        """Return the converter of a language.

        :param lang: (str) name of the language
        :param words: (str) the words of the numbers of KEYS
        :param others: (dict|None) the words of other numbers
        :return: (sppasNumBase)

        """
        words = words.split()
        self.assertEqual(len(self.KEYS), len(words))
        dictionary = sppasDictRepl()
        for number, word in zip(self.KEYS, words):
            dictionary.add(str(number), word)
        if others is not None:
            for number in others:
                dictionary.add(str(number), others[number])
        return sppasNumConstructor.construct(lang, dictionary)

    # -----------------------------------------------------------------------

    def check(self, num, expected):
        """Compare the converted numbers to the expected ones."""
        for number in expected:
            self.assertEqual(expected[number], num.convert(number))

    # -----------------------------------------------------------------------

    def test_fra(self):
        num = self.create(
            "fra",
            "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept "
            "dix-huit dix-neuf vingt trente quarante cinquante soixante soixante-dix quatre-vingt quatre-vingt-dix "
            "cent mille million milliard")
        self.check(num, {
            "0": "zéro", "00": "zéro_zéro", "007": "zéro_zéro_sept",
            71: "soixante-et-onze", 72: "soixante_douze", 80: "quatre-vingt", 81: "quatre-vingt_un", 200: "deux_cent",
            1000: "mille", 1001: "mille_un", 1500: "mille_cinq_cent", 2000: "deux_mille", 12000: "douze_mille",
            80000: "quatre-vingt_mille", 120000: "cent_vingt_mille", 201000: "deux_cent_un_mille",
            1000000: "un_million", 1001000: "un_million_mille", 12000000: "douze_million",
            1200000000: "un_milliard_deux_cent_million", 12000000000: "douze_milliard",
            1000000000000: "mille_milliard", 2000000000000: "deux_mille_milliard"})

    # -----------------------------------------------------------------------

    def test_eng(self):
        num = self.create(
            "eng",
            "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
            "seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand "
            "million billion")
        self.check(num, {
            1000: "one_thousand", 1500: "one_thousand_five_hundred", 12000: "twelve_thousand",
            120000: "hundred_twenty_thousand", 12000000: "twelve_million", 12000000000: "twelve_billion",
            1000000000000: "one_thousand_billion"})

    # -----------------------------------------------------------------------

    def test_ita(self):
        num = self.create(
            "ita",
            "zero uno due tre quattro cinque sei sette otto nove dieci undici dodici tredici quattordici quindici "
            "sedici diciassette diciotto diciannove venti trenta quaranta cinquanta sessanta settanta ottanta novanta "
            "cento mille milione miliardo",
            {21: "ventuno", 22: "ventidue", 23: "ventitre", 24: "ventiquattro", 25: "venticinque", 26: "ventisei",
             27: "ventisette", 28: "ventotto", 29: "ventinove"})
        self.check(num, {
            3: "tre", 23: "ventitré", 33: "trentatré", 38: "trentotto", 41: "quarantuno", 103: "centotré",
            300: "trecento", 1000: "mille", 1500: "millecinquecento", 12000: "dodicimila", 23000: "ventitremila",
            1000003: "un_milione_tre", 2000000: "due_milioni", 12000000: "dodici_milioni", 1000000000: "un_miliardo",
            1200000000: "un_miliardo_duecento_milioni", 12000000000: "dodici_miliardi",
            1000000000000: "mille_miliardi"})

    # -----------------------------------------------------------------------

    def test_spa(self):
        num = self.create(
            "spa",
            "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis "
            "diecisiete dieciocho diecinueve veinte treinta cuarenta cincuenta sesenta setenta ochenta noventa ciento "
            "mil millón mil_millones",
            {21: "veintiuno", 22: "veintidós", 23: "veintitrés", 24: "veinticuatro", 25: "veinticinco",
             26: "veintiséis", 27: "veintisiete", 28: "veintiocho", 29: "veintinueve", 200: "doscientos",
             300: "trescientos", 400: "cuatrocientos", 500: "quinientos", 600: "seiscientos", 700: "setecientos",
             800: "ochocientos", 900: "novecientos"})
        self.check(num, {
            100: "cien", 101: "ciento-uno", 200: "doscientos", 1000: "mil", 1200: "mil-doscientos", 12000: "doce-mil",
            21000: "veintiún-mil", 31000: "treinta-y-un-mil", 100000: "cien-mil", 1000000: "un-millón",
            1500000: "un-millón-quinientos-mil", 2000000: "dos-millones", 21000000: "veintiún-millones",
            1000000000: "mil-millones", 2000000000: "dos-mil-millones", 1000000000000: "un-billón",
            2000000000001: "dos-billones-uno"})

    # -----------------------------------------------------------------------

    def test_por(self):
        num = self.create(
            "por",
            "zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis "
            "dezessete dezoito dezenove vinte trinta quarenta cinquenta sessenta setenta oitenta noventa cento mil "
            "milhão bilhão",
            {200: "duzentos", 300: "trezentos", 400: "quatrocentos", 500: "quinhentos", 600: "seiscentos",
             700: "setecentos", 800: "oitocentos", 900: "novecentos"})
        self.check(num, {
            100: "cem", 101: "cento-e-um", 120: "cento-e-vinte", 1100: "mil-e-cem", 2300: "dois-mil-e-trezentos",
            2345: "dois-mil-trezentos-e-quarenta-e-cinco", 12000: "doze-mil", 100000: "cem-mil",
            1000001: "um-milhão-e-um", 12000000: "doze-milhões", 1000000000: "um-bilhão", 2000000000: "dois-bilhões",
            1200000000: "um-bilhão-duzentos-milhões", 1000000000000: "mil-bilhões"})

    # -----------------------------------------------------------------------

    def test_pol(self):
        num = self.create(
            "pol",
            "zero jeden dwa trzy cztery pięć sześć siedem osiem dziewięć dziesięć jedenaście dwanaście trzynaście "
            "czternaście piętnaście szesnaście siedemnaście osiemnaście dziewiętnaście dwadzieścia trzydzieści "
            "czterdzieści pięćdziesiąt sześćdziesiąt siedemdziesiąt osiemdziesiąt dziewięćdziesiąt sto tysiąc milion "
            "miliard")
        self.check(num, {
            200: "dwieście", 300: "trzysta", 345: "trzysta_czterdzieści_pięć", 400: "czterysta", 900: "dziewięćset",
            1000: "tysiąc", 1500: "tysiąc_pięćset", 2000: "dwa_tysiące", 5000: "pięć_tysięcy",
            12000: "dwanaście_tysięcy", 21000: "dwadzieścia_jeden_tysięcy", 22000: "dwadzieścia_dwa_tysiące",
            1000000: "milion", 2000000: "dwa_miliony", 5000000: "pięć_milionów", 1000000000: "miliard",
            3000000000: "trzy_miliardy", 12000000000: "dwanaście_miliardów", 1000000000000: "tysiąc_miliardów"})

    # -----------------------------------------------------------------------

    def test_vie(self):
        num = self.create("vie", " ".join("n" + str(i) for i in self.KEYS))
        self.check(num, {
            1000: "n1_n1000", 12000: "n12_nghìn", 12000000: "n12_n1000000", 1000000000: "n1_n1000000000",
            1200000000: "n1_n1000000000_n2_n100_n1000000", 12000000000: "n12_n1000000000"})

    # -----------------------------------------------------------------------

    def test_khm(self):
        num = self.create("khm", " ".join("[%d]" % i for i in self.KEYS), {10000: "[10000]", 100000: "[100000]"})
        self.check(num, {
            12000: "[12][1000]", 100000: "[1][100000]", 120000: "[1][100000][20][1000]", 200000: "[2][100000]",
            12000000: "[12][1000000]", 1200000000: "[1][1000000000][2][100][1000000]",
            12000000000: "[12][1000000000]", 2000000000000: "[2][1000][1000000000]"})
