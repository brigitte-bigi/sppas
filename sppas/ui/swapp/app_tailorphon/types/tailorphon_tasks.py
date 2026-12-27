"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_tasks.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The tasks of the Tailorphon application.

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

class swappTasks:
    """The tasks a page can ask for, by the name it sends."""

    # The menu.
    IMPORT = "import"
    OPEN = "open"
    CREATE = "create"
    SAVE = "save"
    EXPORT = "export"

    # The buttons of the forms the menu shows, and the one of a result.
    TAILOR = "tailor"
    TAILOR_FILE = "tailor_file"
    CREATE_DICTIONARY = "create_dictionary"
    SAVE_AS = "save_as"
    SAVE_RESULT = "save_result"

    # The actions on the dictionary.
    LOOK_UP = "look_up"
    EXTRACT = "extract"
    SYLLABIFY = "syllabify"
    REWRITE = "rewrite"
    DISTRIBUTION = "distribution"
    HOMOPHONES = "homophones"
    MINIMAL_PAIRS = "minimal_pairs"
    ORTHOGRAPHIC_NEIGHBORS = "orthographic_neighbors"
    PRONUNCIATION_NEIGHBORS = "pronunciation_neighbors"
    ADD_TOKEN = "add_token"
    REMOVE_TOKEN = "remove_token"
    REMOVE_TOKENS = "remove_tokens"
    ADD_PRONUNCIATION = "add_pronunciation"
    CHANGE_PRONUNCIATION = "change_pronunciation"
    REMOVE_PRONUNCIATION = "remove_pronunciation"
    REMOVE_PRONUNCIATIONS = "remove_pronunciations"
    RESTORE = "restore"
    SUSPICIOUS = "suspicious_pronunciations"
    WITHOUT_PRONUNCIATION = "words_without_pronunciation"
    SUGGEST = "suggest"
    WRITE_RULE = "write_rule"
    APPLY_RULES = "apply_rules"
    MISSING_TOKENS = "missing_tokens"
    FAKED_SPELLINGS = "faked_spellings"
    CHOSEN_VARIANTS = "chosen_variants"
