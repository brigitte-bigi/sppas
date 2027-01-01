"""
:filename: sppas.ui.swapp.app_tailorphon.records.action_form.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form of an action on the dictionary.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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

from sppas.core.coreutils import sppasTypeError

from ..models.encoding import swappEncoding
from ..models.exported import swappExported
from ..models.ngram_unit import swappNgramUnit

from .choice_field import swappChoiceField
from .field import swappField
from .field_group import swappFieldGroup
from .file_form import swappFileForm

# ---------------------------------------------------------------------------


class swappActionForm:
    """The form of an action on the dictionary.

    It has the field of each thing an action can be given, but the criteria, which are in
    swappCriteriaForm. An action only shows the ones it requires. The form also has what
    the user can choose, when it depends on the dictionary or on what SPPAS provides: the
    phonemes, the pronunciations of the token, the removed tokens, and the languages
    SPPAS syllabifies. The controller gives them.

    :example:
    >>> form = swappActionForm()
    >>> form.parse({"tailorphon_token": "petit"})
    >>> form.token.value
    "petit"

    """

    def __init__(self):
        """Create the form, with empty fields, or with their default value."""
        # What an action on a token is given.
        self.__token = swappField("tailorphon_token")
        self.__pronunciation = swappField("tailorphon_pronunciation")
        self.__new_pronunciation = swappField("tailorphon_new_pronunciation")
        self.__numbered = swappFieldGroup("tailorphon_pronunciations_")
        self.__pronunciations = list()
        self.__rank = swappField("tailorphon_rank")

        # What a search or the syllabification is given.
        self.__rules_language = swappField("tailorphon_rules_language")
        self.__n = swappField("tailorphon_n", "2")
        self.__unit = swappChoiceField("tailorphon_unit", swappNgramUnit())
        self.__named = swappFieldGroup("tailorphon_threshold_")
        self.__thresholds = dict()

        # What the export is given.
        _path = swappField("tailorphon_export_path")
        _name = swappField("tailorphon_export_name")
        self.__exported = swappChoiceField("tailorphon_exported", swappExported())
        self.__file = swappFileForm(_path, _name)
        self.__encoding = swappChoiceField("tailorphon_export_encoding", swappEncoding())

        # What the user can choose, which the controller gives.
        self.__phonemes = list()
        self.__variants = list()
        self.__removed = list()
        self.__languages = list()

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in the form with what a page sent.

        :param data: (dict) What a page sent

        """
        for _field in (self.__token, self.__pronunciation, self.__new_pronunciation, self.__rank,
                       self.__rules_language, self.__n, self.__unit, self.__exported, self.__encoding):
            _field.parse(data)

        self.__file.parse(data)

        self.__pronunciations = list()
        for _pronunciation in self.__numbered.parse_numbered(data):
            self.add_pronunciation(_pronunciation)

        self.set_thresholds(self.__named.parse(data))

    # -----------------------------------------------------------------------

    def add_pronunciation(self, pronunciation: str = "") -> None:
        """Add the field of one more pronunciation of a new token.

        :param pronunciation: (str) The value of the field

        """
        # The names of these fields end with their number, and the first one is 1.
        _number = str(len(self.__pronunciations) + 1)
        _field = self.__numbered.get_field(_number, pronunciation)
        self.__pronunciations.append(_field)

    # -----------------------------------------------------------------------

    def set_thresholds(self, thresholds: dict) -> None:
        """Set the thresholds.

        :param thresholds: (dict) key=name of the threshold, value=str

        """
        self.__thresholds = dict()
        for _name in thresholds:
            self.__thresholds[_name] = self.__named.get_field(_name, thresholds[_name])

    # -----------------------------------------------------------------------

    def has_same_choices(self, form: swappActionForm) -> bool:
        """Return True if the user can choose the same things in another form.

        :param form: (swappActionForm) The other form
        :return: (bool)

        """
        return self.__phonemes == form.phonemes and self.__variants == form.variants and \
            self.__removed == form.removed

    # -----------------------------------------------------------------------

    def get_token(self) -> swappField:
        """Return the field of the token (swappField)."""
        return self.__token

    # -----------------------------------------------------------------------

    def get_pronunciation(self) -> swappField:
        """Return the field of a pronunciation of the token (swappField)."""
        return self.__pronunciation

    # -----------------------------------------------------------------------

    def get_new_pronunciation(self) -> swappField:
        """Return the field of the pronunciation which replaces it (swappField)."""
        return self.__new_pronunciation

    # -----------------------------------------------------------------------

    def get_pronunciations(self) -> list:
        """Return the fields of the pronunciations of a new token (list)."""
        return self.__pronunciations

    # -----------------------------------------------------------------------

    def get_rank(self) -> swappField:
        """Return the field of the rank of the token to restore (swappField)."""
        return self.__rank

    # -----------------------------------------------------------------------

    def get_rules_language(self) -> swappField:
        """Return the field of the language whose rules are applied (swappField)."""
        return self.__rules_language

    # -----------------------------------------------------------------------

    def get_n(self) -> swappField:
        """Return the field of the n of the n-grams (swappField)."""
        return self.__n

    # -----------------------------------------------------------------------

    def get_unit(self) -> swappChoiceField:
        """Return the field of the unit of the n-grams (swappChoiceField)."""
        return self.__unit

    # -----------------------------------------------------------------------

    def get_thresholds(self) -> dict:
        """Return the fields of the thresholds, by their name (dict)."""
        return self.__thresholds

    # -----------------------------------------------------------------------

    def get_exported(self) -> swappChoiceField:
        """Return the field of what is exported (swappChoiceField)."""
        return self.__exported

    # -----------------------------------------------------------------------

    def get_file(self) -> swappFileForm:
        """Return the file to export the dictionary in (swappFileForm)."""
        return self.__file

    # -----------------------------------------------------------------------

    def get_encoding(self) -> swappChoiceField:
        """Return the field of the phoneme encoding (swappChoiceField)."""
        return self.__encoding

    # -----------------------------------------------------------------------

    def get_phonemes(self) -> list:
        """Return the phonemes of the dictionary, which are the keys of a pronunciation (list)."""
        return self.__phonemes

    # -----------------------------------------------------------------------

    def set_phonemes(self, phonemes: list) -> None:
        """Set the phonemes of the dictionary, which are the keys of a pronunciation.

        :param phonemes: (list) As get_phonemes() returns them
        :raises: sppasTypeError: It is not a list

        """
        if isinstance(phonemes, list) is False:
            raise sppasTypeError(phonemes, "list")

        self.__phonemes = phonemes

    # -----------------------------------------------------------------------

    def get_variants(self) -> list:
        """Return the pronunciations of the token (list)."""
        return self.__variants

    # -----------------------------------------------------------------------

    def set_variants(self, variants: list) -> None:
        """Set the pronunciations of the token.

        :param variants: (list) As get_variants() returns them
        :raises: sppasTypeError: It is not a list

        """
        if isinstance(variants, list) is False:
            raise sppasTypeError(variants, "list")

        self.__variants = variants

    # -----------------------------------------------------------------------

    def get_removed(self) -> list:
        """Return the removed tokens, with their pronunciations (list)."""
        return self.__removed

    # -----------------------------------------------------------------------

    def set_removed(self, removed: list) -> None:
        """Set the removed tokens, with their pronunciations.

        :param removed: (list) As get_removed() returns them
        :raises: sppasTypeError: It is not a list

        """
        if isinstance(removed, list) is False:
            raise sppasTypeError(removed, "list")

        self.__removed = removed

    # -----------------------------------------------------------------------

    def get_languages(self) -> list:
        """Return the languages whose rules can be applied (list)."""
        return self.__languages

    # -----------------------------------------------------------------------

    def set_languages(self, languages: list) -> None:
        """Set the languages whose rules can be applied.

        :param languages: (list) As get_languages() returns them
        :raises: sppasTypeError: It is not a list

        """
        if isinstance(languages, list) is False:
            raise sppasTypeError(languages, "list")

        self.__languages = languages

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    token = property(get_token, None)
    pronunciation = property(get_pronunciation, None)
    new_pronunciation = property(get_new_pronunciation, None)
    pronunciations = property(get_pronunciations, None)
    rank = property(get_rank, None)
    rules_language = property(get_rules_language, None)
    n = property(get_n, None)
    unit = property(get_unit, None)
    thresholds = property(get_thresholds, set_thresholds)
    exported = property(get_exported, None)
    file = property(get_file, None)
    encoding = property(get_encoding, None)
    phonemes = property(get_phonemes, set_phonemes)
    variants = property(get_variants, set_variants)
    removed = property(get_removed, set_removed)
    languages = property(get_languages, set_languages)
