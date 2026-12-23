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
import logging

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis.dictpronstats import FEWER
from sppas.src.resources import sppasDictPron
from sppas.ui import _

from ..services.files import swappFilesManager
from ..services.process import swappProcessProgress

from .tailorphon_folder import swappModelFolder
from .tailorphon_provision import swappModelProvision
from .tailorphon_tailoring import swappModelTailoring
from .tailorphon_creation import swappModelCreation
from .tailorphon_consultation import MSG_NO_TOKEN
from .tailorphon_consultation import swappModelConsultation
from .tailorphon_modification import swappModelModification
from .tailorphon_verification import swappModelVerification
from .tailorphon_suggestion import swappModelSuggestion
from .tailorphon_rules import swappModelRules
from .tailorphon_corpus import swappModelCorpus
from .tailorphon_saving import swappModelSaving
from .tailorphon_record import TASK_DISTRIBUTION
from .tailorphon_record import TASK_HOMOPHONES
from .tailorphon_record import TASK_LOOK_UP
from .tailorphon_record import TASK_MINIMAL_PAIRS
from .tailorphon_record import TASK_ORTHOGRAPHIC_NEIGHBORS
from .tailorphon_record import TASK_PRONUNCIATION_NEIGHBORS
from .tailorphon_record import TASK_SAVE_RESULT
from .tailorphon_record import TASK_SUSPICIOUS

# ---------------------------------------------------------------------------

# What is said while a long process of the dictionary goes.
MSG_PERFORMING = {
    TASK_DISTRIBUTION: _("Computing the distribution"),
    TASK_HOMOPHONES: _("Finding the homophones"),
    TASK_MINIMAL_PAIRS: _("Finding the minimal pairs"),
    TASK_ORTHOGRAPHIC_NEIGHBORS: _("Finding the orthographic neighbors"),
    TASK_PRONUNCIATION_NEIGHBORS: _("Finding the pronunciation neighbors"),
    TASK_SUSPICIOUS: _("Finding the suspicious pronunciations"),
    TASK_SAVE_RESULT: _("Writing the minimal pairs")
}

# Why it failed.
MSG_NOT_READ = _("The dictionary can no longer be read. Open it again.")
MSG_NO_RULES = _("SPPAS no longer provides the rules the dictionary was syllabified with.")
MSG_NOT_PERFORMED = _("The action could not be performed.")
MSG_FILE_EXISTS = _("A file named \"{:s}\" already exists there. Choose another name.")
MSG_RESULT_NOT_SAVED = _("The result could not be saved.")

# Why a pronunciation is suspicious.
MSG_ONE_PHONEME = _("1 phoneme")
MSG_PHONEMES = _("{:d} phonemes")
MSG_ONE_CHARACTER = _("1 character")
MSG_CHARACTERS = _("{:d} characters")
MSG_FEWER = _("{:s} for {:s}: fewer than {:s} times as many")
MSG_MORE = _("{:s} for {:s}: more than {:s} times as many")

# Where a long process stands once the dictionary is read, once the minimal pairs are counted, and once the operation
# of the task is done.
READ_PERCENT = 30
COUNTED_PERCENT = 60
DONE_PERCENT = 90

# ---------------------------------------------------------------------------


class swappTailorphonModel:
    """The façade of the model of Tailorphon.

    It is the only interface the controller expects, and it delegates each
    treatment to the sub-model of its domain. It is made at each request,
    and held by nobody between two: nothing of a dictionary stands in a
    process of the server between two requests.

    """

    def __init__(self, manager: swappFilesManager, folder: str):
        """Create the model of Tailorphon.

        :param manager: (swappFilesManager) What the response holds of the provision of files
        :param folder: (str) The name of the folder of the session, without its path, empty when there is none yet
        :raises: sppasTypeError: The given manager is not a swappFilesManager, or the folder is not a string

        """
        self.__provision = swappModelProvision(manager)
        self.__provision.set_deposit_folder(folder)
        self.__folder = swappModelFolder(folder)
        self.__tailoring = swappModelTailoring(self.__folder)
        self.__creation = swappModelCreation()
        self.__consultation = swappModelConsultation(self.__folder)
        self.__modification = swappModelModification(self.__folder)
        self.__verification = swappModelVerification(self.__folder)
        self.__suggestion = swappModelSuggestion()
        self.__rules = swappModelRules()
        self.__corpus = swappModelCorpus()
        self.__saving = swappModelSaving(self.__folder)

    # -----------------------------------------------------------------------
    # Folder of the session
    # -----------------------------------------------------------------------

    def make_folder(self) -> str:
        """Ask for the folder of the session, when there is none yet, and give it to the provision of files.

        :raises: OSError: The folder cannot be made
        :return: (str) The name of the folder, without its path, empty when every deposit folder is taken

        """
        _folder = self.__folder.make()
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

    def read_state(self) -> tuple:
        """Read what is written with the dictionary.

        :raises: IOError: It cannot be read
        :return: (tuple) The name of its file, with its path, True if the dictionary is the one of that file,
            the language it is written for, and its code

        """
        return self.__folder.read_state()

    # -----------------------------------------------------------------------

    def read_result(self) -> tuple:
        """Read the last result.

        :raises: IOError: It cannot be read
        :return: (tuple) The task which found it (str), what this task was given (dict), and what it found (list, or
            dict when it was only counted), all of them empty when there is none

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
    # Long processes
    # -----------------------------------------------------------------------

    def perform(self, task: str, given: dict, progress: swappProcessProgress) -> None:
        """Do the task of a long process of the open dictionary, and write what it gives.

        The minimal pairs are counted first: when there are more of them than
        the limit, how many they are is written, under "pairs", and none of
        them, with the size of the CSV file which would have them all, under
        "size". To save them, they are found again, and the name of the file
        is added to this result, under "filename".

        When it fails, the text of the progress says why, and the last result
        stays as it was.

        :param task: (str) The task, one of MSG_PERFORMING
        :param given: (dict) What the task is given: "token", "n" and "unit", "limit", the thresholds, "path" and
            "name", or nothing
        :param progress: (swappProcessProgress) The progress of the process

        """
        progress.set_header(MSG_PERFORMING[task])
        if task == TASK_SAVE_RESULT:
            self.__export_minimal_pairs(given["path"], given["name"], progress)
            return

        try:
            self.__folder.read_dictionary()
            progress.update(READ_PERCENT)
            _found = self.__find(task, given, progress)
            progress.update(DONE_PERCENT)
        except sppasKeyError as e:
            logging.error("The dictionary does not contain what is searched: {}".format(e))
            progress.update(message=MSG_NO_TOKEN.format(given.get("token", "")))
            return
        except sppasValueError as e:
            logging.error("The dictionary could not be searched: {}".format(e))
            progress.update(message=MSG_NO_RULES)
            return
        except Exception as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            progress.update(message=MSG_NOT_READ)
            return

        try:
            self.__folder.write_result(task, given, _found)
        except OSError as e:
            logging.error("The result could not be written: {}".format(e))
            progress.update(message=MSG_NOT_PERFORMED)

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
        return self.__tailoring.get_langlist()

    # -----------------------------------------------------------------------

    def get_langresource(self, language: str) -> str:
        """Return the file of the reference dictionary of a language.

        :param language: (str) The code of the language
        :return: (str) Name of the file, with its path, empty if SPPAS provides none

        """
        return self.__tailoring.get_langresource(language)

    # -----------------------------------------------------------------------

    def get_loading_message(self, source: str) -> str:
        """Return what is said while a file is loading.

        :param source: (str) Name of the file, with its path
        :return: (str)

        """
        return self.__tailoring.get_loading_message(source)

    # -----------------------------------------------------------------------

    def tailor(self, source: str, language: str, code: str, progress: swappProcessProgress) -> None:
        """Tailor an existing dictionary.

        :param source: (str) Name of the file of the dictionary, with its path
        :param language: (str) The language the dictionary is written for: the code of one of SPPAS, empty for a
            new one
        :param code: (str) The code of a new language, empty for one of SPPAS
        :param progress: (swappProcessProgress) The progress of the process of the loading

        """
        self.__tailoring.tailor(source, language, code, progress)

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

    def look_up(self, token: str) -> list:
        """Look up a token, and write what is found as the last result.

        :param token: (str) The token to look up
        :raises: IOError: The dictionary cannot be read, or the result cannot be written
        :return: (list of tuple) The token and one of its pronunciations each, empty if it is not in the dictionary

        """
        _found = self.__consultation.look_up(token)
        self.__folder.write_result(TASK_LOOK_UP, {"token": token}, _found)

        return _found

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

    def can_syllabify(self) -> bool:
        """Return True if SPPAS syllabifies at least one language (bool)."""
        return self.__consultation.can_syllabify()

    # -----------------------------------------------------------------------

    def is_syllabified(self) -> bool:
        """Return True if every pronunciation has its syllables.

        :raises: IOError: The dictionary or its syllables cannot be read
        :return: (bool)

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

    def get_units(self) -> list:
        """Return the units of the n-grams of a distribution (list of str)."""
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

    def export_result(self, task: str, given: dict, columns: tuple, path: str, name: str) -> str:
        """Write as CSV the last result, which is the one of the given task, and no other.

        The written file is given back to the provision of files.

        :param task: (str) The task which found it
        :param given: (dict) What this task was given
        :param columns: (tuple of str) The names of the columns
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :raises: sppasValueError: The last result is another one
        :raises: FileExistsError: Locally, this file already exists
        :raises: OSError: The result cannot be read, or the file cannot be written
        :return: (str) Name of the written file, with its path

        """
        _found_by, _searched, _rows = self.__folder.read_result()
        if _found_by != task or _searched != given:
            raise sppasValueError("result", task)

        _filename = self.__consultation.export_result((columns, _rows), path, name)
        self.__provision.give_back(_filename)

        return _filename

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
        :raises: sppasKeyError: The dictionary does not contain the token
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

    def read_history(self) -> list:
        """Return the removed tokens of the history.

        :raises: IOError: They cannot be read
        :return: (list of tuple) A token, and the list of its pronunciations before the removal, in their rank

        """
        return self.__folder.read_history()

    # -----------------------------------------------------------------------

    def add_token(self, token: str, pronunciations: list) -> list:
        """Add a token, with one or more pronunciations.

        :param token: (str) The token to add
        :param pronunciations: (list of str) Its pronunciations
        :raises: swappRefusedModification: The dictionary already contains the token, or it cannot be written
        :return: (list of str) The pronunciations which were ignored: an empty string, or the one given again

        """
        return self.__modification.add_token(token, pronunciations)

    # -----------------------------------------------------------------------

    def remove_token(self, token: str) -> None:
        """Remove a token.

        :param token: (str) The token to remove
        :raises: sppasKeyError: The dictionary does not contain the token

        """
        self.__modification.remove_token(token)

    # -----------------------------------------------------------------------

    def remove_tokens(self, criteria) -> None:
        """Remove the tokens that meet criteria.

        :param criteria: The criteria

        """
        self.__modification.remove_tokens(criteria)

    # -----------------------------------------------------------------------

    def add_pronunciation(self, token: str, pronunciation: str) -> None:
        """Add a pronunciation to a token.

        :param token: (str) The token
        :param pronunciation: (str) The pronunciation to add
        :raises: sppasKeyError: The dictionary does not contain the token
        :raises: swappRefusedModification: The token already has the pronunciation, or it cannot be written

        """
        self.__modification.add_pronunciation(token, pronunciation)

    # -----------------------------------------------------------------------

    def change_pronunciation(self, token: str, pronunciation: str, new: str) -> tuple:
        """Change a pronunciation of a token.

        :param token: (str) The token
        :param pronunciation: (str) One of its pronunciations
        :param new: (str) The new pronunciation
        :raises: sppasKeyError: The dictionary does not contain the token
        :raises: swappRefusedModification: The token does not have the pronunciation, or already has the new one
        :return: (tuple) The token, the pronunciation and the new one, as the dictionary holds them

        """
        return self.__modification.change_pronunciation(token, pronunciation, new)

    # -----------------------------------------------------------------------

    def remove_pronunciation(self, token: str, pronunciation: str) -> None:
        """Remove a pronunciation of a token.

        :param token: (str) The token
        :param pronunciation: (str) One of its pronunciations
        :raises: sppasKeyError: The dictionary does not contain the token
        :raises: swappRefusedModification: The token does not have the pronunciation

        """
        self.__modification.remove_pronunciation(token, pronunciation)

    # -----------------------------------------------------------------------

    def remove_pronunciations(self, criteria) -> None:
        """Remove the pronunciations that meet criteria.

        :param criteria: The criteria

        """
        self.__modification.remove_pronunciations(criteria)

    # -----------------------------------------------------------------------

    def restore(self, rank: int) -> list:
        """Restore a token, among the removed tokens of the history.

        :param rank: (int) The rank of the token in the history
        :raises: IndexRangeException: No removed token is at this rank
        :return: (list of str) The tokens which changed: the restored one

        """
        return self.__modification.restore(rank)

    # -----------------------------------------------------------------------
    # Verification
    # -----------------------------------------------------------------------

    def get_default_thresholds(self) -> dict:
        """Return the thresholds a pronunciation is suspicious with by default.

        :return: (dict) The values of the three thresholds

        """
        return self.__verification.get_default_thresholds()

    # -----------------------------------------------------------------------

    def get_suspicious_pronunciations(self, thresholds: dict) -> list:
        """Find the suspicious pronunciations, according to the thresholds.

        :param thresholds: (dict) The values of the three thresholds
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

        :raises: IOError: The dictionary cannot be read, or cannot be written
        :return: (str) Name of the written file, with its path

        """
        _filename = self.__saving.save()
        self.__provision.give_back(_filename)

        return _filename

    # -----------------------------------------------------------------------

    def create_lexicon(self) -> None:
        """Create the lexicon."""
        self.__saving.create_lexicon()

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __find(self, task: str, given: dict, progress: swappProcessProgress) -> list | dict:
        """Return what the operation of a task finds in the open dictionary.

        :param task: (str) The task
        :param given: (dict) What the task is given
        :param progress: (swappProcessProgress) The progress of the process
        :raises: IOError: The dictionary or its syllables cannot be read
        :raises: sppasKeyError: The dictionary does not contain the token
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :return: (list of tuple, or dict) The rows, one string per column each, or how many minimal pairs there are
            and the size of their file

        """
        if task == TASK_DISTRIBUTION:
            return swappTailorphonModel.__get_distribution_rows(self.get_distribution(given["n"], given["unit"]))
        if task == TASK_HOMOPHONES:
            return self.get_homophones()
        if task == TASK_MINIMAL_PAIRS:
            _counted = self.__consultation.get_nb_minimal_pairs()
            progress.update(COUNTED_PERCENT)
            if _counted > given["limit"]:
                return {"pairs": _counted, "size": self.__consultation.get_minimal_pairs_size()}
            return self.get_minimal_pairs()
        if task == TASK_ORTHOGRAPHIC_NEIGHBORS:
            return self.get_orthographic_neighbors(given["token"])
        if task == TASK_PRONUNCIATION_NEIGHBORS:
            return self.get_pronunciation_neighbors(given["token"])

        return swappTailorphonModel.__get_suspicious_rows(self.get_suspicious_pronunciations(given), given)

    # -----------------------------------------------------------------------

    def __export_minimal_pairs(self, path: str, name: str, progress: swappProcessProgress) -> None:
        """Write all the minimal pairs which were counted, and add the name of the file to the result.

        When it fails, the text of the progress says why.

        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :param progress: (swappProcessProgress) The progress of the process

        """
        try:
            _task, _given, _found = self.__folder.read_result()
            self.__folder.read_dictionary()
            progress.update(READ_PERCENT)
            _found["filename"] = self.__consultation.export_minimal_pairs(path, name)
            progress.update(DONE_PERCENT)
            self.__folder.write_result(_task, _given, _found)
        except FileExistsError:
            progress.update(message=MSG_FILE_EXISTS.format(name))
        except Exception as e:
            logging.error("The minimal pairs could not be saved: {}".format(e))
            progress.update(message=MSG_RESULT_NOT_SAVED)

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_distribution_rows(found: list) -> list:
        """Return the rows of a distribution.

        :param found: (list) An n-gram and its number of occurrences each
        :return: (list of tuple) The same, as strings

        """
        _rows = list()
        for _ngram, _occurrences in found:
            _rows.append((_ngram, str(_occurrences)))

        return _rows

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_suspicious_rows(found: list, thresholds: dict) -> list:
        """Return the rows of the suspicious pronunciations, with why each one is.

        :param found: (list) A token, its pronunciation, its number of phonemes, the number of characters of the
            token, and the threshold which is exceeded each
        :param thresholds: (dict) The values of the thresholds
        :return: (list of tuple) A token, its pronunciation, and why it is suspicious each

        """
        _rows = list()
        for _token, _pronunciation, _phonemes, _characters, _exceeded in found:
            _why = MSG_MORE
            if _exceeded == FEWER:
                _why = MSG_FEWER
            _counted = MSG_PHONEMES.format(_phonemes)
            if _phonemes == 1:
                _counted = MSG_ONE_PHONEME
            _length = MSG_CHARACTERS.format(_characters)
            if _characters == 1:
                _length = MSG_ONE_CHARACTER
            _rows.append((_token, _pronunciation, _why.format(_counted, _length, str(thresholds[_exceeded]))))

        return _rows
