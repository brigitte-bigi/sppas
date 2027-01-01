"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_msg.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The messages of the Tailorphon application.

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

from sppas.src.analysis.dictpronstats import FAR_MORE
from sppas.src.analysis.dictpronstats import FEWER
from sppas.src.analysis.dictpronstats import MORE
from sppas.ui import _

from sppas.ui.swapp.nodes.dialogs.hdialog import MSG_ACTION_NO
from sppas.ui.swapp.nodes.dialogs.hdialog import MSG_ACTION_YES
from sppas.ui.swapp.services.files.files_provision import MSG_NO_DEPOSIT_FOLDER
from sppas.ui.swapp.services.files.files_view import MSG_ONE_EXPECTED
from sppas.ui.swapp.services.filters.filters_acceptance import MSG_EXPECTED_REGEXP

from .models.columns import tailorphon_columns
from .records.lexicon_question import swappLexiconQuestion
from .records.reference_question import swappReferenceQuestion
from .records.removal_question import swappRemovalQuestion
from .records.replacement_question import swappReplacementQuestion
from .tailorphon_exc import swappCorpusFileNotRead
from .tailorphon_exc import swappCorpusNotLoaded
from .tailorphon_exc import swappDictionaryNotChanged
from .tailorphon_exc import swappDictionaryNotExported
from .tailorphon_exc import swappDictionaryNotLoaded
from .tailorphon_exc import swappDictionaryNotRead
from .tailorphon_exc import swappDictionaryNotSaved
from .tailorphon_exc import swappDictionaryNotSyllabified
from .tailorphon_exc import swappEmptyPronunciation
from .tailorphon_exc import swappEmptyToken
from .tailorphon_exc import swappEveryFolderTaken
from .tailorphon_exc import swappExistingFile
from .tailorphon_exc import swappKnownCode
from .tailorphon_exc import swappKnownPronunciation
from .tailorphon_exc import swappKnownToken
from .tailorphon_exc import swappLexiconNotCreated
from .tailorphon_exc import swappNoAlignment
from .tailorphon_exc import swappNoCode
from .tailorphon_exc import swappNoCorpus
from .tailorphon_exc import swappNoFolder
from .tailorphon_exc import swappNoIPA
from .tailorphon_exc import swappNoLanguage
from .tailorphon_exc import swappNoPhonemes
from .tailorphon_exc import swappNoReference
from .tailorphon_exc import swappNoRules
from .tailorphon_exc import swappNoSyllabification
from .tailorphon_exc import swappNoTokenFound
from .tailorphon_exc import swappNotInHistory
from .tailorphon_exc import swappNotPerformed
from .tailorphon_exc import swappOneFileExpected
from .tailorphon_exc import swappResultNotSaved
from .tailorphon_exc import swappSyllablesExpected
from .tailorphon_exc import swappTooLargeDictionary
from .tailorphon_exc import swappTooLargeFile
from .tailorphon_exc import swappTooManyPairs
from .tailorphon_exc import swappUnknownPronunciation
from .tailorphon_exc import swappUnknownToken
from .tailorphon_exc import swappWrongCode
from .tailorphon_exc import swappWrongFileName
from .tailorphon_exc import swappWrongN
from .tailorphon_exc import swappWrongPath
from .tailorphon_exc import swappWrongPronunciation
from .tailorphon_exc import swappWrongRegexp
from .tailorphon_exc import swappWrongThresholds
from .tailorphon_exc import swappWrongToken

# ---------------------------------------------------------------------------
# The page
# ---------------------------------------------------------------------------


MSG_TITLE = _("Tailorphon")
MSG_INTRO = _(
    "Tailorphon shows a pronunciation dictionary as tokens and their pronunciations, "
    "and lets you tailor them: check those already listed, choose among suggested ones, "
    "and adapt the dictionary to your corpus.")
MSG_MENU = _("Menu of Tailorphon")
MSG_ACTION_BAR = _("Actions on the dictionary")

# The actions of the menu, by their task.
MSG_MENU_ACTIONS = {
    "import": _("Import"),
    "open": _("Open"),
    "create": _("Create"),
    "save": _("Save"),
    "export": _("Export")
}

# The domains of the action bar, by their name.
MSG_DOMAINS = {
    "consultation": _("Consultation"),
    "modification": _("Modification"),
    "verification": _("Verification"),
    "suggestion": _("Suggestion"),
    "rules": _("Phonological rules"),
    "corpus": _("Corpus")
}

# The actions on the dictionary, by their task.
MSG_ACTIONS = {
    "export": _("Export the dictionary"),
    "look_up": _("Look up a token"),
    "extract": _("Extract the tokens that meet criteria"),
    "syllabify": _("Syllabify the dictionary"),
    "rewrite": _("See the pronunciations in a representation or by a phonetic feature"),
    "distribution": _("Compute a distribution"),
    "homophones": _("Find the homophones"),
    "minimal_pairs": _("Find the minimal pairs"),
    "orthographic_neighbors": _("Look up the orthographic neighbors of a token"),
    "pronunciation_neighbors": _("Look up the pronunciation neighbors of a token"),
    "add_token": _("Add a token"),
    "remove_token": _("Remove a token"),
    "remove_tokens": _("Remove the tokens that meet criteria"),
    "add_pronunciation": _("Add a pronunciation to a token"),
    "change_pronunciation": _("Change a pronunciation of a token"),
    "remove_pronunciation": _("Remove a pronunciation of a token"),
    "remove_pronunciations": _("Remove the pronunciations that meet criteria"),
    "restore": _("Restore a token"),
    "suspicious_pronunciations": _("Find the suspicious pronunciations"),
    "words_without_pronunciation": _("Find the words of the lexicon that have no pronunciation"),
    "suggest": _("Obtain suggested pronunciations for a token"),
    "write_rule": _("Write a phonological rule"),
    "apply_rules": _("Add the pronunciations the rules produce"),
    "missing_tokens": _("Find the tokens of the corpus that are not in the dictionary"),
    "chosen_variants": _("Find the variants the alignment chose")
}

# ---------------------------------------------------------------------------
# The dictionary
# ---------------------------------------------------------------------------


MSG_PRONUNCIATIONS = _("The tokens and their pronunciations")
MSG_SYLLABIFIED = _("The tokens and their pronunciations, syllabified")
MSG_SYLLABLE_CLASSES = _("Syllable classes")
MSG_SYLLABLE_STRUCTURES = _("Syllable structures")
MSG_SAVED = _("{:s} — what you see is saved")
MSG_NOT_SAVED = _("{:s} — what you see is not saved")
MSG_NEW_NOT_SAVED = _("This dictionary has no file yet — what you see is not saved")

# What is known of a pronunciation, by the name of its column.
MSG_COLUMNS = {
    tailorphon_columns.token: _("Token"),
    tailorphon_columns.pronunciation: _("Pronunciation"),
    tailorphon_columns.syllables: _("Syllables"),
    tailorphon_columns.frequency: _("Frequency"),
    tailorphon_columns.ipa: _("IPA"),
    tailorphon_columns.praat: _("Praat code"),
    tailorphon_columns.phoneme_class: _("Class"),
    tailorphon_columns.height: _("Height"),
    tailorphon_columns.backness: _("Backness"),
    tailorphon_columns.roundness: _("Roundness"),
    tailorphon_columns.manner: _("Manner of articulation"),
    tailorphon_columns.place: _("Place of articulation"),
    tailorphon_columns.phonation: _("Phonation"),
    tailorphon_columns.location: _("Location"),
    tailorphon_columns.position: _("Position"),
    tailorphon_columns.airstream: _("Airstream")
}

# ---------------------------------------------------------------------------
# Importing, opening and creating a dictionary
# ---------------------------------------------------------------------------


MSG_IMPORT_DICTIONARY = _("Import a dictionary")
MSG_IMPORT_SOURCE = _("What is imported")
MSG_LANGUAGE = _("Language")
MSG_LANGUAGE_OF_DICTIONARY = _("Language of the dictionary")
MSG_CHOOSE_LANGUAGE = _("Choose a language")
MSG_LANGUAGE_CODE = _("Code of the new language")
MSG_OPEN_DICTIONARY = _("Open a dictionary")
MSG_CREATE_DICTIONARY = _("Create a dictionary")
MSG_CREATE_CHOICE = _("Initial content of the dictionary")
MSG_CREATE_LANGUAGE = _("Copy the entries of the dictionary of this language")
MSG_CREATE_SECOND_LANGUAGE = _("Add the entries of the dictionary of this language")
MSG_CREATE_NEW_DICTIONARY = _("Create a new dictionary")
MSG_CREATE_CODE = _("Code of the new dictionary")
MSG_CREATE_CODE_HELP = _(
    "This code gives its name to the file: with the code abc, the file is abc.dict. "
    "At most 8 characters: letters without accent, digits and _. "
    "It must be different from the codes of the languages of SPPAS.")

# What can be imported.
MSG_IMPORTED_SOURCES = {
    "dictionary": _("a dictionary"),
    "ipa": _("a dictionary in IPA"),
    "corpus": _("a phonetized and aligned corpus")
}

# Which language an imported dictionary is written for.
MSG_LANGUAGE_CHOICES = {
    "sppas": _("A language of SPPAS"),
    "new": _("A new language")
}

# What a dictionary can be created from.
MSG_CREATED_SOURCES = {
    "empty": _("no entry"),
    "fillers": _("the fillers of SPPAS"),
    "language": _("the entries of the dictionary of a language"),
    "two_languages": _("by merging two languages")
}

MSG_NO_DICTIONARY = _("No dictionary of SPPAS is installed. Run Setup to install some.")

# ---------------------------------------------------------------------------
# The forms of the actions
# ---------------------------------------------------------------------------


# What the button of a form says, by the task of the action.
MSG_BUTTONS = {
    "export": _("Export"),
    "look_up": _("Look up"),
    "orthographic_neighbors": _("Look up"),
    "pronunciation_neighbors": _("Look up"),
    "syllabify": _("Syllabify"),
    "distribution": _("Compute"),
    "suspicious_pronunciations": _("Find"),
    "add_token": _("Add the token"),
    "remove_token": _("Remove the token"),
    "add_pronunciation": _("Add the pronunciation"),
    "change_pronunciation": _("Change the pronunciation"),
    "remove_pronunciation": _("Remove the pronunciation"),
    "restore": _("Restore the token")
}

MSG_RULES_LANGUAGE = _("Language whose rules are applied")
MSG_N = _("n")
MSG_UNIT = _("Unit")
MSG_NEW_PRONUNCIATION = _("New pronunciation")
MSG_NUMBERED_PRONUNCIATION = _("Pronunciation {:d}")
MSG_ONE_MORE_PRONUNCIATION = _("Add a pronunciation")
MSG_PHONEMES = _("Phonemes")
MSG_DELETE_PHONEME = _("Delete the last phoneme")
MSG_CLEAR_PRONUNCIATION = _("Clear the pronunciation")
MSG_REMOVED_TOKENS = _("The removed tokens")
MSG_RANK = _("Rank")
MSG_REMOVED_TOKEN = _("{:s} (rank {:d})")
MSG_SAVE_DICTIONARY = _("Save the dictionary")
MSG_PATH = _("Path")
MSG_NAME = _("Name")

# What is exported, and how.
MSG_EXPORTED = _("What is exported")
MSG_ENCODING = _("Phoneme encoding")
MSG_EXPORTED_CHOICES = {
    "dictionary": _("the dictionary"),
    "lexicon": _("the lexicon")
}
MSG_ENCODINGS = {
    "xsampa": _("X-SAMPA"),
    "ipa": _("IPA")
}

# The units of the n-grams of a distribution.
MSG_UNITS = {
    "phonemes": _("phonemes"),
    "syllables": _("syllables"),
    "syllable classes": _("syllable classes"),
    "syllable structures": _("syllable structures")
}

# The thresholds a pronunciation is suspicious with.
MSG_THRESHOLDS = {
    FEWER: _("Fewer phonemes than characters, times"),
    MORE: _("More phonemes than characters, times"),
    FAR_MORE: _("More phonemes than characters, second level, times")
}

# ---------------------------------------------------------------------------
# The criteria
# ---------------------------------------------------------------------------


MSG_CRITERION = _("Criterion {:d}")
MSG_CRITERION_COLUMN = _("What the criterion bears on")
MSG_CRITERION_FUNCTION = _("The function")
MSG_CRITERION_NOT = _("not")
MSG_CRITERION_VALUE = _("The value")
MSG_ONE_MORE_CRITERION = _("Add a criterion")
MSG_KEPT = _("The pronunciations to keep")
MSG_APPLY_ALL = _("Apply all")
MSG_APPLY_ANY = _("Apply any")

# Which pronunciations of the extracted tokens are kept.
MSG_KEPT_CHOICES = {
    "matching": _("Keep only the pronunciations that meet the criteria"),
    "all": _("Keep all the pronunciations of the tokens")
}

# The functions a criterion compares with: those of a text, then those of a number.
MSG_FUNCTIONS = {
    "exact": _("is exactly"),
    "iexact": _("is exactly, case-insensitive"),
    "startswith": _("starts with"),
    "istartswith": _("starts with, case-insensitive"),
    "endswith": _("ends with"),
    "iendswith": _("ends with, case-insensitive"),
    "contains": _("contains"),
    "icontains": _("contains, case-insensitive"),
    "regexp": _("matches the regular expression"),
    "equal": _("is equal to"),
    "gt": _("is greater than"),
    "lt": _("is lower than")
}

# The criteria in words.
MSG_CRITERION_TEXT = _("{:s} {:s} \"{:s}\"")
MSG_NEGATED_CRITERION = _("not ({:s})")
MSG_ALL_CRITERIA = _("{:s} and {:s}")
MSG_ANY_CRITERION = _("{:s} or {:s}")
MSG_KEPT_TEXT = {
    "matching": _("{:s}; only the pronunciations that meet the criteria"),
    "all": _("{:s}; all the pronunciations of the tokens")
}

# ---------------------------------------------------------------------------
# The searches and their result
# ---------------------------------------------------------------------------


# What is said while a long process goes, by what it does.
MSG_PROGRESS = {
    "load": _("Loading {:s}"),
    "load_corpus": _("Loading the corpus"),
    "syllabify": _("Syllabifying the dictionary"),
    "save_result": _("Writing the minimal pairs"),
    "export": _("Exporting the dictionary"),
    "extract": _("Extracting the tokens"),
    "remove_tokens": _("Finding the tokens to remove"),
    "remove_found_tokens": _("Removing the tokens"),
    "distribution": _("Computing the distribution"),
    "homophones": _("Finding the homophones"),
    "minimal_pairs": _("Finding the minimal pairs"),
    "orthographic_neighbors": _("Finding the orthographic neighbors"),
    "pronunciation_neighbors": _("Finding the pronunciation neighbors"),
    "suspicious_pronunciations": _("Finding the suspicious pronunciations")
}

# What the table of a result shows, by the task of the search.
MSG_FOUND = {
    "look_up": _("The token looked up"),
    "extract": _("The extracted tokens"),
    "remove_tokens": _("The tokens to remove"),
    "distribution": _("The distribution"),
    "homophones": _("The homophones"),
    "minimal_pairs": _("The minimal pairs"),
    "orthographic_neighbors": _("The orthographic neighbors of the token"),
    "pronunciation_neighbors": _("The pronunciation neighbors of the token"),
    "suspicious_pronunciations": _("The suspicious pronunciations")
}

# The columns of the table of a result, by the task of the search.
MSG_RESULT_COLUMNS = {
    "look_up": (MSG_COLUMNS[tailorphon_columns.token], MSG_COLUMNS[tailorphon_columns.pronunciation]),
    "extract": (MSG_COLUMNS[tailorphon_columns.token], MSG_COLUMNS[tailorphon_columns.pronunciation]),
    "remove_tokens": (MSG_COLUMNS[tailorphon_columns.token],),
    "distribution": (_("N-gram"), _("Occurrences")),
    "homophones": (MSG_COLUMNS[tailorphon_columns.pronunciation], MSG_COLUMNS[tailorphon_columns.token]),
    "minimal_pairs": (_("First token"), _("Its pronunciation"), _("Second token"), _("Its pronunciation")),
    "orthographic_neighbors": (MSG_COLUMNS[tailorphon_columns.token], MSG_COLUMNS[tailorphon_columns.pronunciation]),
    "pronunciation_neighbors": (MSG_COLUMNS[tailorphon_columns.token], MSG_COLUMNS[tailorphon_columns.pronunciation]),
    "suspicious_pronunciations": (MSG_COLUMNS[tailorphon_columns.token], MSG_COLUMNS[tailorphon_columns.pronunciation],
                                  _("Why"))
}

# Why a pronunciation is suspicious.
MSG_ONE_PHONEME = _("1 phoneme")
MSG_NB_PHONEMES = _("{:d} phonemes")
MSG_ONE_CHARACTER = _("1 character")
MSG_NB_CHARACTERS = _("{:d} characters")
MSG_FEWER = _("{:s} for {:s}: fewer than {:s} times as many")
MSG_MORE = _("{:s} for {:s}: more than {:s} times as many")

MSG_GIVEN = _("{:s}: {:s}")
MSG_NOTHING_FOUND = _("Nothing was found.")
MSG_TOO_MANY = _("{:d} minimal pairs were found. They are too many to be shown.")
MSG_SAVE_RESULT = _("Save the result")

# ---------------------------------------------------------------------------
# The files written for the user
# ---------------------------------------------------------------------------


MSG_FILE_WRITTEN = _("The file was written: {:s}")
MSG_FILE_READY = _("The file is ready. Download it:")

# ---------------------------------------------------------------------------
# What is asked, and what is refused
# ---------------------------------------------------------------------------


# What the user chooses when the token to restore is in the dictionary with other pronunciations.
MSG_CONFLICT = _("The token {:s} is already in the dictionary, with other pronunciations.")
MSG_CONFLICT_REMOVED = _("Removed pronunciations:")
MSG_CONFLICT_VARIANTS = _("Pronunciations of the dictionary:")
MSG_CONFLICT_CHOICES = {
    "merge": _("Merge"),
    "take": _("Take the removed ones"),
    "keep": _("Keep the ones of the dictionary")
}

# What is asked before something is replaced, or before tokens are removed.
MSG_QUESTIONS = {
    swappReplacementQuestion: _(
        "The dictionary that is open has changes that are not saved. Do you want to replace it?"),
    swappReferenceQuestion: _("{:s} is a dictionary of SPPAS. Do you want to replace it?"),
    swappLexiconQuestion: _("SPPAS already has a lexicon for the language {:s}. Do you want to replace it?"),
    swappRemovalQuestion: _("{:d} tokens will be removed from the displayed dictionary. Do you confirm?")
}

# The answers to a question.
MSG_ANSWERS = {
    "yes": MSG_ACTION_YES,
    "no": MSG_ACTION_NO
}

# Why an action is refused, then why one failed, by the class of the exception.
MSG_ERRORS = {
    swappUnknownToken: _("The dictionary does not contain \"{:s}\"."),
    swappEmptyToken: _("A token is expected."),
    swappWrongToken: _("A token cannot contain \"{:s}\"."),
    swappKnownToken: _("The dictionary already contains \"{:s}\"."),
    swappEmptyPronunciation: _("A pronunciation is expected: a sequence of phonemes."),
    swappWrongPronunciation: _("A pronunciation cannot contain \"{:s}\"."),
    swappKnownPronunciation: _("\"{:s}\" already has the pronunciation \"{:s}\"."),
    swappUnknownPronunciation: _("\"{:s}\" does not have the pronunciation \"{:s}\"."),
    swappNotInHistory: _("This token is no longer among the removed ones."),
    swappWrongN: _("n has to be an integer, and at least 1."),
    swappWrongThresholds: _("Each threshold has to be a number."),
    swappSyllablesExpected: _("A criterion on the syllables requires that the dictionary is syllabified."),
    swappNoSyllabification: _("SPPAS does not syllabify this language."),
    swappWrongPath: _("The path of the file has to be the one of an existing folder."),
    swappWrongFileName: _("Give the name of the file, without its path."),
    swappExistingFile: _("A file named \"{:s}\" already exists there. Choose another name."),
    swappNoReference: _("SPPAS provides no dictionary for this language."),
    swappNoPhonemes: _("SPPAS does not provide the phonemes: a dictionary in IPA cannot be imported."),
    swappNoIPA: _("SPPAS does not provide the phonemes: the dictionary cannot be exported in IPA."),
    swappNoLanguage: _("Choose the language of the dictionary, or give a new one."),
    swappNoCode: _("A new language must have a code."),
    swappWrongCode: _("The code of a language has at most 8 characters: letters without accent, digits and \"_\"."),
    swappKnownCode: _("SPPAS already provides a language with the code \"{:s}\"."),
    swappTooLargeDictionary: _(
        "The dictionary {:s} could not be loaded: its file is too large. "
        "This limit is only online: the Desktop version of SPPAS does not have it."),
    swappTooLargeFile: _(
        "The action could not be performed: the file to write is too large. "
        "This limit is only online: the Desktop version of SPPAS does not have it."),
    swappTooManyPairs: _(
        "They cannot be saved: their file would be too large to be downloaded. "
        "This limit is only online: the Desktop version of SPPAS does not have it."),
    swappWrongRegexp: MSG_EXPECTED_REGEXP,
    swappNoTokenFound: _("No token of the dictionary meets the criteria."),
    swappOneFileExpected: MSG_ONE_EXPECTED,
    swappNoCorpus: _("Give the files of the corpus first."),
    swappNoAlignment: _("These files have no aligned token with its phonemes. For each recording, give the result of "
                      "Alignment."),
    swappCorpusFileNotRead: _("The file {:s} of the corpus could not be read."),
    swappCorpusNotLoaded: _("The corpus could not be loaded."),
    swappEveryFolderTaken: MSG_NO_DEPOSIT_FOLDER,
    swappDictionaryNotRead: _("The dictionary can no longer be read. Open it again."),
    swappNoRules: _("SPPAS no longer provides the rules the dictionary was syllabified with."),
    swappNotPerformed: _("The action could not be performed."),
    swappDictionaryNotChanged: _("The dictionary could not be changed. It stays as it was."),
    swappDictionaryNotSaved: _("The dictionary could not be saved."),
    swappResultNotSaved: _("The result could not be saved."),
    swappDictionaryNotExported: _("The dictionary could not be exported."),
    swappLexiconNotCreated: _("The lexicon could not be created."),
    swappDictionaryNotSyllabified: _("The dictionary could not be syllabified."),
    swappNoFolder: _("The folder of the dictionary could not be created."),
    swappDictionaryNotLoaded: _("The dictionary {:s} could not be loaded.")
}
