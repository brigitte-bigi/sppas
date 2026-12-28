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
from collections.abc import Iterator

from sppas.src.resources import sppasDictPron

from sppas.ui.swapp.services.files import swappFilesManager
from sppas.ui.swapp.services.process import swappProcessProgress

from .models.consultation_model import swappConsultationModel
from .models.corpus_model import swappCorpusModel
from .models.criteria import swappCriteria
from .models.dictionary_state import swappDictionaryState
from .models.folder_model import swappFolderModel
from .models.history import swappHistory
from .models.loading_model import swappLoadingModel
from .models.modification_model import swappModificationModel
from .models.provision_model import swappProvisionModel
from .models.result import swappResult
from .models.rules_model import swappRulesModel
from .models.saving_model import swappSavingModel
from .models.search_model import swappSearchModel
from .models.suggestion_model import swappSuggestionModel
from .models.verification_model import swappVerificationModel

# ---------------------------------------------------------------------------


class swappTailorphonModel:
    """The model of Tailorphon, as the controllers see it.

    It has no treatment of its own. It creates the classes of the package models, which
    share the access to the folder of the session, and each method calls the one of the
    class which does the work:

        - swappFolderModel: the files of the session;
        - swappLoadingModel: open, import or create a dictionary;
        - swappConsultationModel, swappSearchModel, swappVerificationModel: the searches;
        - swappModificationModel: the changes;
        - swappSavingModel: the dictionary is saved;
        - swappProvisionModel: the files exchanged with the user;
        - swappSuggestionModel, swappRulesModel, swappCorpusModel: not available yet.

    The controllers only know this class: what is behind can change without them.

    An instance is created for each request.

    """

    def __init__(self, manager: swappFilesManager, folder: str):
        """Create the model of Tailorphon.

        :param manager: (swappFilesManager) What the response holds of the provision of files
        :param folder: (str) The name of the folder of the session, without its path, empty when there is none yet
        :raises: sppasTypeError: The given manager is not a swappFilesManager, or the folder is not a string

        """
        self.__provision = swappProvisionModel(manager)
        self.__provision.set_deposit_folder(folder)
        # A single access to the folder is shared: the dictionary is read only once, whatever the number
        # of classes which need it.
        self.__folder = swappFolderModel(folder)
        self.__loading = swappLoadingModel(self.__folder)
        self.__consultation = swappConsultationModel(self.__folder)
        self.__modification = swappModificationModel(self.__folder)
        self.__verification = swappVerificationModel(self.__folder)
        self.__search = swappSearchModel(self.__folder, self.__consultation, self.__verification)
        self.__suggestion = swappSuggestionModel()
        self.__rules = swappRulesModel()
        self.__corpus = swappCorpusModel()
        self.__saving = swappSavingModel(self.__folder)

    # -----------------------------------------------------------------------
    # Folder of the session
    # -----------------------------------------------------------------------

    def make_folder(self) -> str:
        """Ask for the folder of the session, when there is none yet, and give it to the provision of files.

        :raises: OSError: The folder cannot be made
        :return: (str) The name of the folder, without its path, empty when every deposit folder is taken

        """
        _folder = self.__folder.make()
        # The files the user sends have to be stored in the same folder.
        self.__provision.set_deposit_folder(_folder)

        return _folder

    # -----------------------------------------------------------------------

    def has_dictionary(self) -> bool:
        """Return True if a dictionary stands in the folder of the session (bool)."""
        return self.__folder.has_dictionary()

    # -----------------------------------------------------------------------

    def read_dictionary(self) -> sppasDictPron:
        """Read the dictionary of the page.

        :raises: IOError: The dictionary cannot be read
        :return: (sppasDictPron)

        """
        return self.__folder.read_dictionary()

    # -----------------------------------------------------------------------

    def read_state(self) -> swappDictionaryState:
        """Read what is written with the dictionary.

        :raises: IOError: It cannot be read
        :return: (swappDictionaryState)

        """
        return self.__folder.read_state()

    # -----------------------------------------------------------------------

    def read_result(self) -> swappResult:
        """Read the last result.

        :raises: IOError: It cannot be read
        :return: (swappResult) An empty one when there is none

        """
        return self.__folder.read_result()

    # -----------------------------------------------------------------------

    def accepts_size(self, size: int) -> bool:
        """Return True if the deposit API accepts a file of a size.

        :param size: (int) The size of the file, in bytes
        :return: (bool)

        """
        return self.__folder.accepts_size(size)

    # -----------------------------------------------------------------------
    # Searches
    # -----------------------------------------------------------------------

    def get_searches(self) -> list:
        """Return the tasks of the searches (list of str)."""
        return self.__search.get_tasks()

    # -----------------------------------------------------------------------

    def is_long_search(self, task: str) -> bool:
        """Return True if a search is done in a process of swapp.

        :param task: (str) The task of the search
        :return: (bool)

        """
        return self.__search.is_long(task)

    # -----------------------------------------------------------------------

    def test_search(self, task: str, given: dict) -> None:
        """Raise an exception if a search can't be done with what it is given.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave, by the name of each thing
        :raises: swappRefusedAction: Its reason says why, and is empty when the page can't ask for it
        :raises: IOError: The dictionary cannot be read

        """
        self.__search.test(task, given)

    # -----------------------------------------------------------------------

    def has_found(self, task: str, given: dict, result: swappResult) -> bool:
        """Return True if a result is the one of a search, which was given the same things.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave, by the name of each thing
        :param result: (swappResult) A result
        :return: (bool)

        """
        return self.__search.has_found(task, given, result)

    # -----------------------------------------------------------------------

    def perform(self, task: str, given: dict, columns: tuple, progress: swappProcessProgress) -> None:
        """Do a search in the open dictionary, in a long process, and write what it finds.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave, by the name of each thing
        :param columns: (tuple of str) The names of the columns of the file its result can be saved in
        :param progress: (swappProcessProgress) The progress of the process
        :raises: swappRefusal: The search can't be done, or its result cannot be written
        :raises: IOError: The dictionary cannot be read

        """
        self.__search.perform(task, given, columns, progress)

    # -----------------------------------------------------------------------

    def find(self, task: str, given: dict) -> swappResult:
        """Do a search in the open dictionary at once, and write what it finds.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave, by the name of each thing
        :raises: IOError: The dictionary cannot be read, or the result cannot be written
        :return: (swappResult)

        """
        return self.__search.find(task, given)

    # -----------------------------------------------------------------------

    def export_result(self, task: str, given: dict, table: list, path: str, name: str) -> str:
        """Write as CSV the table of the last result, which is the one of the given search, and no other.

        The written file is given back to the provision of files.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave, by the name of each thing
        :param table: (list of tuple) What the user sees: the names of the columns, then the rows
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :raises: sppasValueError: The last result is another one
        :raises: swappExistingFile: Locally, this file already exists
        :raises: OSError: The result cannot be read, or the file cannot be written
        :return: (str) Name of the written file, with its path

        """
        _filename = self.__search.export_result(task, given, table, path, name)
        self.__provision.give_back(_filename)
        return _filename

    # -----------------------------------------------------------------------

    def export_minimal_pairs(self, task: str, given: dict, columns: tuple, path: str, name: str,
                             progress: swappProcessProgress) -> None:
        """Write as CSV, in a long process, all the minimal pairs which were only counted.

        :param task: (str) The task of the search which counted them
        :param given: (dict) What the user gave, by the name of each thing
        :param columns: (tuple of str) The names of the columns of the file
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :param progress: (swappProcessProgress) The progress of the process
        :raises: sppasValueError: The last result is another one
        :raises: OSError: The dictionary or the result cannot be read, or the file cannot be written

        """
        self.__search.export_minimal_pairs(task, given, columns, path, name, progress)

    # -----------------------------------------------------------------------
    # Provision of files
    # -----------------------------------------------------------------------

    def has_file_chooser(self) -> bool:
        """Return True if the user can choose a file in a window of this machine."""
        return self.__provision.has_file_chooser()

    # -----------------------------------------------------------------------

    def ask_for_one_file(self) -> None:
        """Ask the user for one file."""
        self.__provision.ask_for_one_file()

    # -----------------------------------------------------------------------

    def get_given_files(self) -> list:
        """Return the files the user gave.

        :return: (list of str) Names of the files, with their path

        """
        return self.__provision.get_given_files()

    # -----------------------------------------------------------------------

    def give_back(self, filename: str) -> None:
        """Give back to the provision of files the file a long process wrote.

        :param filename: (str) Name of the file, with its path
        :raises: OSError: The file cannot be read

        """
        self.__provision.give_back(filename)

    # -----------------------------------------------------------------------

    def get_address(self, filename: str) -> str:
        """Return the address a file which was given back is downloaded at.

        :param filename: (str) Name of the file, with its path
        :return: (str) Empty when the server is the local one

        """
        return self.__provision.get_address(filename)

    # -----------------------------------------------------------------------
    # Tailoring
    # -----------------------------------------------------------------------

    def get_langlist(self) -> list:
        """Return the languages SPPAS provides a dictionary for.

        :return: (list of str) The codes of the languages

        """
        return self.__loading.get_langlist()

    # -----------------------------------------------------------------------

    def get_langresource(self, language: str) -> str:
        """Return the file of the reference dictionary of a language.

        :param language: (str) The code of the language
        :return: (str) Name of the file, with its path, empty if SPPAS provides none

        """
        return self.__loading.get_langresource(language)

    # -----------------------------------------------------------------------

    def tailor(self, source: str, language: str, code: str | None, phonemes: list, imported: bool,
               progress: swappProcessProgress) -> None:
        """Tailor an existing dictionary.

        :param source: (str) Name of the file of the dictionary, with its path
        :param language: (str) The language of SPPAS it is written for, empty if it is a new one
        :param code: (str|None) The code of the new language it is written for, None if it is one of SPPAS
        :param phonemes: (list of dict) The phonemes SPPAS provides if the file is in IPA, empty if it is in X-SAMPA
        :param imported: (bool) The file is one of the user, and not one of SPPAS
        :param progress: (swappProcessProgress) The progress of the process of the loading
        :raises: swappRefusedFile: The dictionary is too large
        :raises: IOError: The file cannot be read, or the dictionary cannot be written

        """
        self.__loading.tailor(source, language, code, phonemes, imported, progress)

    # -----------------------------------------------------------------------
    # Creation
    # -----------------------------------------------------------------------

    def get_source_file(self, source: str, language: str = "") -> str:
        """Return the file of the resources of SPPAS a dictionary is created from.

        :param source: (str) What the dictionary is created from
        :param language: (str) The language of SPPAS whose dictionary is copied, empty if none
        :return: (str) Name of the file, with its path, empty if the resources have none

        """
        return self.__loading.get_source_file(source, language)

    # -----------------------------------------------------------------------

    def create(self, source: str, language: str, code: str, progress: swappProcessProgress) -> None:
        """Create a dictionary.

        :param source: (str) What the dictionary is created from
        :param language: (str) The language of SPPAS whose dictionary is copied, empty if none
        :param code: (str) The code of the new language the dictionary is written for
        :param progress: (swappProcessProgress) The progress of the process of the loading
        :raises: swappRefusedFile: The dictionary is too large
        :raises: IOError: The file cannot be read, or the dictionary cannot be written

        """
        self.__loading.create(source, language, code, progress)

    # -----------------------------------------------------------------------

    def get_resources(self) -> dict:
        """Return what SPPAS and this machine provide to open, import or create a dictionary.

        :return: (dict) The languages, and whether there are fillers, phonemes, and a window to choose a file

        """
        return {
            "languages": self.get_langlist(),
            "fillers": len(self.get_source_file("fillers")) > 0,
            "phonemes": len(self.get_phonemes()) > 0,
            "file_chooser": self.has_file_chooser()
        }

    # -----------------------------------------------------------------------
    # Consultation
    # -----------------------------------------------------------------------

    def look_up(self, token: str) -> list:
        """Look up a token.

        :param token: (str) The token to look up
        :raises: IOError: The dictionary cannot be read
        :return: (list of tuple) The token and one of its pronunciations each, empty if it is not in the dictionary

        """
        return self.__consultation.look_up(token)

    # -----------------------------------------------------------------------

    def extract(self, criteria: swappCriteria, all_pronunciations: bool = False) -> sppasDictPron:
        """Extract the tokens that have at least one pronunciation which meets criteria.

        :param criteria: (swappCriteria) The criteria
        :param all_pronunciations: (bool) Keep all the pronunciations of these tokens, and not only the ones which
            meet the criteria
        :raises: IOError: The dictionary or its syllables cannot be read
        :raises: sppasKeyError: A criterion can't be compared, or it bears on syllables the dictionary does not have
        :raises: sppasValueError: A regular expression is not valid, or SPPAS has no more the rules which were applied
        :return: (sppasDictPron) The extracted tokens, with the pronunciations which are kept

        """
        return self.__consultation.extract(criteria, all_pronunciations)

    # -----------------------------------------------------------------------

    def export_tokens(self, tokens) -> None:
        """Export the extracted tokens.

        :param tokens: The extracted tokens

        """
        self.__consultation.export_tokens(tokens)

    # -----------------------------------------------------------------------

    def can_syllabify(self) -> bool:
        """Return True if SPPAS syllabifies at least one language (bool)."""
        return self.__consultation.can_syllabify()

    # -----------------------------------------------------------------------

    def is_syllabified(self) -> bool:
        """Return True if every pronunciation has its syllables.

        :return: (bool) False if they do not, or if they can't be read

        """
        return self.__consultation.is_syllabified()

    # -----------------------------------------------------------------------

    def get_syll_langlist(self) -> list:
        """Return the languages SPPAS syllabifies.

        :return: (list of str) The codes of the languages

        """
        return self.__consultation.get_syll_langlist()

    # -----------------------------------------------------------------------

    def syllabify(self, language: str, progress: swappProcessProgress) -> None:
        """Syllabify the dictionary, with the rules of a language.

        :param language: (str) The code of the language, which the user chooses
        :param progress: (swappProcessProgress) The progress of the process of the syllabification
        :raises: sppasValueError: SPPAS does not syllabify the language
        :raises: IOError: The dictionary cannot be read, or its syllables cannot be written

        """
        self.__consultation.syllabify(language, progress)

    # -----------------------------------------------------------------------

    def get_syllabified(self, tokens: list) -> list:
        """Return the pronunciations of tokens with their syllables, as syllabify() wrote them.

        :param tokens: (list of str) Tokens of the dictionary
        :raises: IOError: The dictionary or its syllables cannot be read
        :raises: sppasKeyError: The dictionary has not been syllabified
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :return: (list of tuple) A token, its pronunciation, its syllables, their classes and their structures each

        """
        return self.__consultation.get_syllabified(tokens)

    # -----------------------------------------------------------------------

    def get_phonemes(self) -> list:
        """Return the phonemes SPPAS provides, with their representations and their phonetic features.

        :return: (list of dict) What is said of each phoneme, by the name of the column, empty if they are missing

        """
        return self.__consultation.get_phonemes()

    # -----------------------------------------------------------------------

    def get_units(self) -> list:
        """Return the units of the n-grams a distribution can be computed over (list of str)."""
        return self.__consultation.get_units()

    # -----------------------------------------------------------------------

    def get_distribution(self, n: int, unit: str) -> list:
        """Compute a distribution.

        :param n: (int) The n of the n-grams
        :param unit: (str) The unit of the n-grams
        :raises: sppasValueError: n or the unit is wrong, or SPPAS has no more the rules which were applied
        :raises: sppasKeyError: A pronunciation has not been syllabified
        :return: (list of tuple) An n-gram and its number of occurrences each

        """
        return self.__consultation.get_distribution(n, unit)

    # -----------------------------------------------------------------------

    def get_dictionary_phonemes(self) -> list:
        """Return the phonemes of the pronunciations of the dictionary (list of str)."""
        return self.__consultation.get_dictionary_phonemes()

    # -----------------------------------------------------------------------

    def get_homophones(self) -> list:
        """Find the homophones.

        :return: (list of tuple) A pronunciation and one of its tokens each, grouped by pronunciation

        """
        return self.__consultation.get_homophones()

    # -----------------------------------------------------------------------

    def get_minimal_pairs(self) -> list:
        """Find the minimal pairs.

        :return: (list of tuple) A token, its pronunciations, another token and its pronunciations each

        """
        return self.__consultation.get_minimal_pairs()

    # -----------------------------------------------------------------------

    def get_nb_minimal_pairs(self) -> int:
        """Return how many minimal pairs there are, and hold none (int)."""
        return self.__consultation.get_nb_minimal_pairs()

    # -----------------------------------------------------------------------

    def iter_minimal_pairs(self) -> Iterator:
        """Give the minimal pairs one after the other, and hold none.

        :return: (iterator of tuple) A token, its pronunciations, another token and its pronunciations each

        """
        return self.__consultation.iter_minimal_pairs()

    # -----------------------------------------------------------------------

    def get_orthographic_neighbors(self, token: str) -> list:
        """Find the orthographic neighbors of a token.

        :param token: (str) The token
        :return: (list of tuple) A neighbor and one of its pronunciations each

        """
        return self.__consultation.get_orthographic_neighbors(token)

    # -----------------------------------------------------------------------

    def get_pronunciation_neighbors(self, token: str) -> list:
        """Find the pronunciation neighbors of a token.

        :param token: (str) The token
        :raises: swappUnknownToken: The dictionary does not contain the token
        :return: (list of tuple) A neighbor and one of its pronunciations each

        """
        return self.__consultation.get_pronunciation_neighbors(token)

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

    def read_history(self) -> swappHistory:
        """Return the history of the removals.

        :raises: IOError: It cannot be read
        :return: (swappHistory)

        """
        return self.__folder.read_history()

    # -----------------------------------------------------------------------

    def add_token(self, token: str, pronunciations: list) -> dict:
        """Add a token, with one or more pronunciations.

        :param token: (str) The token to add
        :param pronunciations: (list of str) Its pronunciations
        :raises: swappRefusedAction: The dictionary already contains the token, or it cannot be written
        :return: (dict) The token, its new pronunciation, and the ignored ones

        """
        return self.__modification.add_token(token, pronunciations)

    # -----------------------------------------------------------------------

    def remove_token(self, token: str) -> dict:
        """Remove a token.

        :param token: (str) The token to remove
        :raises: swappRefusedAction: The dictionary does not contain the token, or it is empty
        :return: (dict) The token, its new pronunciation, and the ignored ones

        """
        return self.__modification.remove_token(token)

    # -----------------------------------------------------------------------

    def remove_tokens(self, criteria) -> None:
        """Remove the tokens that meet criteria.

        :param criteria: The criteria

        """
        self.__modification.remove_tokens(criteria)

    # -----------------------------------------------------------------------

    def add_pronunciation(self, token: str, pronunciation: str) -> dict:
        """Add a pronunciation to a token.

        :param token: (str) The token
        :param pronunciation: (str) The pronunciation to add
        :raises: swappRefusedAction: The dictionary does not contain the token, the token already has the
            pronunciation, or it cannot be written
        :return: (dict) The token, its new pronunciation, and the ignored ones

        """
        return self.__modification.add_pronunciation(token, pronunciation)

    # -----------------------------------------------------------------------

    def change_pronunciation(self, token: str, pronunciation: str, new: str) -> dict:
        """Change a pronunciation of a token.

        :param token: (str) The token
        :param pronunciation: (str) One of its pronunciations
        :param new: (str) The new pronunciation
        :raises: swappRefusedAction: The dictionary does not contain the token, the token does not have the
            pronunciation, or already has the new one
        :return: (dict) The token, its new pronunciation, and the ignored ones

        """
        return self.__modification.change_pronunciation(token, pronunciation, new)

    # -----------------------------------------------------------------------

    def remove_pronunciation(self, token: str, pronunciation: str) -> dict:
        """Remove a pronunciation of a token.

        :param token: (str) The token
        :param pronunciation: (str) One of its pronunciations
        :raises: swappRefusedAction: The dictionary does not contain the token, or the token does not have the
            pronunciation
        :return: (dict) The token, its new pronunciation, and the ignored ones

        """
        return self.__modification.remove_pronunciation(token, pronunciation)

    # -----------------------------------------------------------------------

    def remove_pronunciations(self, criteria) -> None:
        """Remove the pronunciations that meet criteria.

        :param criteria: The criteria

        """
        self.__modification.remove_pronunciations(criteria)

    # -----------------------------------------------------------------------

    def restore(self, rank: int) -> dict:
        """Restore a token, among the removed tokens of the history.

        :param rank: (int) The rank of the token in the history
        :raises: swappRefusedAction: No removed token is at this rank
        :return: (dict) The token, its new pronunciation, and the ignored ones

        """
        return self.__modification.restore(rank)

    # -----------------------------------------------------------------------
    # Verification
    # -----------------------------------------------------------------------

    def get_default_thresholds(self) -> dict:
        """Return the thresholds a pronunciation is suspicious with by default.

        :return: (dict) key=threshold, value=float

        """
        return self.__verification.get_default_thresholds()

    # -----------------------------------------------------------------------

    def get_suspicious_pronunciations(self, thresholds: dict) -> list:
        """Find the suspicious pronunciations, according to the thresholds.

        :param thresholds: (dict) key=threshold, value=float
        :return: (list of tuple) A token, its pronunciation, its number of phonemes, the number of characters
            of the token, and the threshold which is exceeded each

        """
        return self.__verification.get_suspicious_pronunciations(thresholds)

    # -----------------------------------------------------------------------

    def get_words_without_pronunciation(self) -> None:
        """Find the words of the lexicon that have no pronunciation."""
        self.__verification.get_words_without_pronunciation()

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

    def get_missing_tokens(self, corpus) -> None:
        """Find the tokens of a corpus that are not in the dictionary.

        :param corpus: The corpus

        """
        self.__corpus.get_missing_tokens(corpus)

    # -----------------------------------------------------------------------

    def get_faked_spellings(self, corpus) -> None:
        """Find the faked spellings of a corpus, with their number of occurrences.

        :param corpus: The corpus

        """
        self.__corpus.get_faked_spellings(corpus)

    # -----------------------------------------------------------------------

    def add_faked_spellings(self, corpus, chosen) -> None:
        """Add, as tokens, the faked spellings chosen by the user.

        :param corpus: The corpus
        :param chosen: The faked spellings the user chooses

        """
        self.__corpus.add_faked_spellings(corpus, chosen)

    # -----------------------------------------------------------------------

    def get_chosen_variants(self, corpus) -> None:
        """Find the variants the alignment chose.

        :param corpus: The corpus, with its alignment

        """
        self.__corpus.get_chosen_variants(corpus)

    # -----------------------------------------------------------------------

    def get_frequencies(self, corpus) -> None:
        """Find the frequency of each pronunciation in a corpus.

        :param corpus: The corpus

        """
        self.__corpus.get_frequencies(corpus)

    # -----------------------------------------------------------------------
    # Saving and exporting
    # -----------------------------------------------------------------------

    def save(self) -> str:
        """Save the dictionary: in the file being edited, locally, or in a file to be downloaded, online.

        The written file is given back to the provision of files.

        :raises: IOError: The dictionary cannot be read, or cannot be written, or its file is the imported one
        :return: (str) Name of the written file, with its path

        """
        _filename = self.__saving.save()
        self.__provision.give_back(_filename)

        return _filename

    # -----------------------------------------------------------------------

    def save_as(self, path: str, name: str) -> str:
        """Save an imported dictionary in a new file, which is then the one being edited.

        The written file is given back to the provision of files.

        :param path: (str) The folder of the file
        :param name: (str) The name of the file, without its path
        :raises: swappExistingFile: This file already exists
        :raises: IOError: The dictionary cannot be read, or cannot be written
        :return: (str) Name of the written file, with its path

        """
        _filename = self.__saving.save_as(path, name)
        self.__provision.give_back(_filename)

        return _filename

    # -----------------------------------------------------------------------

    def create_lexicon(self) -> None:
        """Create the lexicon."""
        self.__saving.create_lexicon()
