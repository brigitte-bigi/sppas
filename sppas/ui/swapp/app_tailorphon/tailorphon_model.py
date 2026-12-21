"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_model.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The model of the Tailorphon application.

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

from ..services.files import swappFilesManager

from .tailorphon_folder import swappModelFolder
from .tailorphon_provision import swappModelProvision
from .tailorphon_tailoring import swappModelTailoring
from .tailorphon_creation import swappModelCreation
from .tailorphon_consultation import swappModelConsultation
from .tailorphon_modification import swappModelModification
from .tailorphon_verification import swappModelVerification
from .tailorphon_suggestion import swappModelSuggestion
from .tailorphon_rules import swappModelRules
from .tailorphon_corpus import swappModelCorpus
from .tailorphon_saving import swappModelSaving

# ---------------------------------------------------------------------------


class swappTailorphonModel:
    """The façade of the model of Tailorphon.

    It is the only interface the controller expects, and it delegates each
    treatment to the sub-model of its domain. It is made at each request,
    and held by nobody between two: nothing of a dictionary stands in a
    process of the server between two requests.

    """

    def __init__(self, folder: str, manager: swappFilesManager):
        """Create the model of Tailorphon.

        :param folder: (str) The folder of the session
        :param manager: (swappFilesManager) What the response holds of the provision of files
        :raises: sppasTypeError: The given manager is not a swappFilesManager

        """
        self.__folder = swappModelFolder(folder)
        self.__provision = swappModelProvision(manager)
        self.__tailoring = swappModelTailoring()
        self.__creation = swappModelCreation()
        self.__consultation = swappModelConsultation()
        self.__modification = swappModelModification()
        self.__verification = swappModelVerification()
        self.__suggestion = swappModelSuggestion()
        self.__rules = swappModelRules()
        self.__corpus = swappModelCorpus()
        self.__saving = swappModelSaving()

    # -----------------------------------------------------------------------
    # Tailoring
    # -----------------------------------------------------------------------

    def languages(self) -> list:
        """Return the languages SPPAS provides a dictionary for.

        :return: (list of str) The codes of the languages

        """
        return self.__tailoring.languages()

    # -----------------------------------------------------------------------

    def tailor(self, language, progress) -> None:
        """Tailor the dictionary of a language.

        :param language: The language, among those SPPAS provides
        :param progress: (swappProcessProgress) The progress of the process of the loading

        """
        self.__tailoring.tailor(language, progress)

    # -----------------------------------------------------------------------
    # Creation
    # -----------------------------------------------------------------------

    def create(self, language, source, progress) -> None:
        """Create a dictionary.

        :param language: The language the dictionary is written for
        :param source: What the dictionary is created from
        :param progress: (swappProcessProgress) The progress of the process of the loading

        """
        self.__creation.create(language, source, progress)

    # -----------------------------------------------------------------------
    # Consultation
    # -----------------------------------------------------------------------

    def look_up(self, token) -> None:
        """Look up a token.

        :param token: The token to look up

        """
        self.__consultation.look_up(token)

    # -----------------------------------------------------------------------

    def extract(self, criteria) -> None:
        """Extract the tokens that meet criteria.

        :param criteria: The criteria

        """
        self.__consultation.extract(criteria)

    # -----------------------------------------------------------------------

    def export_tokens(self, tokens) -> None:
        """Export the extracted tokens.

        :param tokens: The extracted tokens

        """
        self.__consultation.export_tokens(tokens)

    # -----------------------------------------------------------------------

    def syllabify(self) -> None:
        """Syllabify the dictionary."""
        self.__consultation.syllabify()

    # -----------------------------------------------------------------------

    def distribution(self, n, unit) -> None:
        """Compute a distribution.

        :param n: The n of the n-grams
        :param unit: The unit of the n-grams

        """
        self.__consultation.distribution(n, unit)

    # -----------------------------------------------------------------------

    def export_distribution(self, distribution) -> None:
        """Export a distribution.

        :param distribution: The distribution

        """
        self.__consultation.export_distribution(distribution)

    # -----------------------------------------------------------------------

    def homophones(self) -> None:
        """Find the homophones."""
        self.__consultation.homophones()

    # -----------------------------------------------------------------------

    def minimal_pairs(self) -> None:
        """Find the minimal pairs."""
        self.__consultation.minimal_pairs()

    # -----------------------------------------------------------------------

    def orthographic_neighbors(self, token) -> None:
        """Find the orthographic neighbors of a token.

        :param token: The token

        """
        self.__consultation.orthographic_neighbors(token)

    # -----------------------------------------------------------------------

    def pronunciation_neighbors(self, token) -> None:
        """Find the pronunciation neighbors of a token.

        :param token: The token

        """
        self.__consultation.pronunciation_neighbors(token)

    # -----------------------------------------------------------------------

    def rewrite(self, feature) -> None:
        """Show the pronunciations in a representation or by a phonetic feature.

        :param feature: The representations and the phonetic features

        """
        self.__consultation.rewrite(feature)

    # -----------------------------------------------------------------------

    def export_table(self, table) -> None:
        """Export the table to CSV, with the same rows and the same columns.

        The table holds the pronunciations written in the representations and
        by the phonetic features.

        :param table: The rows and the columns the page shows

        """
        self.__consultation.export_table(table)

    # -----------------------------------------------------------------------
    # Modification
    # -----------------------------------------------------------------------

    def add_token(self, token, pronunciations) -> None:
        """Add a token, with one or more pronunciations.

        :param token: The token to add
        :param pronunciations: Its pronunciations

        """
        self.__modification.add_token(token, pronunciations)

    # -----------------------------------------------------------------------

    def remove_token(self, token) -> None:
        """Remove a token.

        :param token: The token to remove

        """
        self.__modification.remove_token(token)

    # -----------------------------------------------------------------------

    def remove_tokens(self, criteria) -> None:
        """Remove the tokens that meet criteria.

        :param criteria: The criteria

        """
        self.__modification.remove_tokens(criteria)

    # -----------------------------------------------------------------------

    def add_pronunciation(self, token, pronunciation) -> None:
        """Add a pronunciation to a token.

        :param token: The token
        :param pronunciation: The pronunciation to add

        """
        self.__modification.add_pronunciation(token, pronunciation)

    # -----------------------------------------------------------------------

    def change_pronunciation(self, token, pronunciation, new) -> None:
        """Change a pronunciation of a token.

        :param token: The token
        :param pronunciation: One of its pronunciations
        :param new: The new pronunciation

        """
        self.__modification.change_pronunciation(token, pronunciation, new)

    # -----------------------------------------------------------------------

    def remove_pronunciation(self, token, pronunciation) -> None:
        """Remove a pronunciation of a token.

        :param token: The token
        :param pronunciation: One of its pronunciations

        """
        self.__modification.remove_pronunciation(token, pronunciation)

    # -----------------------------------------------------------------------

    def remove_pronunciations(self, criteria) -> None:
        """Remove the pronunciations that meet criteria.

        :param criteria: The criteria

        """
        self.__modification.remove_pronunciations(criteria)

    # -----------------------------------------------------------------------

    def restore(self, token) -> None:
        """Restore a token, among the removed tokens of the history.

        :param token: The token to restore

        """
        self.__modification.restore(token)

    # -----------------------------------------------------------------------
    # Verification
    # -----------------------------------------------------------------------

    def suspicious(self, thresholds) -> None:
        """Find the suspicious pronunciations, according to the thresholds.

        :param thresholds: The thresholds

        """
        self.__verification.suspicious(thresholds)

    # -----------------------------------------------------------------------

    def words_without_pronunciation(self) -> None:
        """Find the words of the lexicon that have no pronunciation."""
        self.__verification.words_without_pronunciation()

    # -----------------------------------------------------------------------
    # Suggestion
    # -----------------------------------------------------------------------

    def suggest(self, token) -> None:
        """Obtain suggested pronunciations for a token the dictionary does not contain.

        :param token: The token

        """
        self.__suggestion.suggest(token)

    # -----------------------------------------------------------------------

    def add_token_with_kept_pronunciations(self, token, pronunciations) -> None:
        """Add the token, with the pronunciations the user keeps, or with their own.

        The pronunciations the user keeps are among the suggested ones.

        :param token: The token
        :param pronunciations: The pronunciations the user keeps, or their own

        """
        self.__suggestion.add_token(token, pronunciations)

    # -----------------------------------------------------------------------
    # Phonological rules
    # -----------------------------------------------------------------------

    def write_rule(self, rule) -> None:
        """Write a phonological rule.

        :param rule: The rule

        """
        self.__rules.write_rule(rule)

    # -----------------------------------------------------------------------

    def apply_rules(self) -> None:
        """Add to the tokens the pronunciations the rules produce."""
        self.__rules.apply_rules()

    # -----------------------------------------------------------------------
    # Corpus
    # -----------------------------------------------------------------------

    def missing_tokens(self, corpus) -> None:
        """Find the tokens of a corpus that are not in the dictionary.

        :param corpus: The corpus

        """
        self.__corpus.missing_tokens(corpus)

    # -----------------------------------------------------------------------

    def faked_spellings(self, corpus) -> None:
        """Find the faked spellings of a corpus, with their number of occurrences.

        :param corpus: The corpus

        """
        self.__corpus.faked_spellings(corpus)

    # -----------------------------------------------------------------------

    def add_faked_spellings(self, corpus, chosen) -> None:
        """Add, as tokens, the faked spellings chosen by the user.

        :param corpus: The corpus
        :param chosen: The faked spellings the user chooses

        """
        self.__corpus.add_faked_spellings(corpus, chosen)

    # -----------------------------------------------------------------------

    def chosen_variants(self, corpus) -> None:
        """Find the variants the alignment chose.

        :param corpus: The corpus, with its alignment

        """
        self.__corpus.chosen_variants(corpus)

    # -----------------------------------------------------------------------

    def frequencies(self, corpus) -> None:
        """Find the frequency of each pronunciation in a corpus.

        :param corpus: The corpus

        """
        self.__corpus.frequencies(corpus)

    # -----------------------------------------------------------------------
    # Saving and exporting
    # -----------------------------------------------------------------------

    def save(self, variant_numbers, brackets) -> None:
        """Save the dictionary, locally, or download it, online.

        :param variant_numbers: With or without the variant numbers
        :param brackets: With or without the brackets

        """
        self.__saving.save(variant_numbers, brackets)

    # -----------------------------------------------------------------------

    def to_ipa(self) -> None:
        """Convert the dictionary to IPA."""
        self.__saving.to_ipa()

    # -----------------------------------------------------------------------

    def lexicon(self) -> None:
        """Create the lexicon."""
        self.__saving.lexicon()
