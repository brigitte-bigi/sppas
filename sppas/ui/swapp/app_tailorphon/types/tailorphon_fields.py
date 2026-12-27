"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_fields.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The names of the fields of the page of the Tailorphon application.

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

# ---------------------------------------------------------------------------


class swappFields:
    """The names the page of Tailorphon transmits its fields under.

    Some fields are repeated: a number, or the name of what they hold, ends
    their name.

    :example:
    >>> swappFields.of(swappFields.PRONUNCIATIONS, 2)
    "tailorphon_pronunciations_2"

    """

    # What the page transmits from one request to the next.
    DICTIONARY = "tailorphon_dictionary"
    DEPOSIT_FOLDER = "tailorphon_deposit_folder"
    SHOWN_TASK = "tailorphon_shown_task"

    # The forms to open a dictionary, to import one and to create one.
    OPEN_LANGUAGE = "tailorphon_open_language"
    IMPORT_LANGUAGE = "tailorphon_import_language"
    IMPORT_SOURCE = "tailorphon_import_source"
    IMPORT_CHOICE = "tailorphon_import_choice"
    IMPORT_CODE = "tailorphon_import_code"
    CREATE_CHOICE = "tailorphon_create_choice"
    CREATE_CODE = "tailorphon_create_code"
    CREATE_LANGUAGE = "tailorphon_create_language"

    # The dialog which asks a question, with what the task which asks it carried.
    ANSWER = "tailorphon_answer"
    ASKING_TASK = "tailorphon_asking_task"
    CARRIED_LANGUAGE = "tailorphon_carried_language"
    CARRIED_CODE = "tailorphon_carried_code"
    CARRIED_SOURCE = "tailorphon_carried_source"

    # The forms of the actions on the dictionary.
    TOKEN = "tailorphon_token"
    PRONUNCIATION = "tailorphon_pronunciation"
    NEW_PRONUNCIATION = "tailorphon_new_pronunciation"
    RANK = "tailorphon_rank"
    RULES_LANGUAGE = "tailorphon_rules_language"
    N = "tailorphon_n"
    UNIT = "tailorphon_unit"

    # The repeated fields of these forms.
    PRONUNCIATIONS = "tailorphon_pronunciations"
    THRESHOLD = "tailorphon_threshold"
    CRITERION_COLUMN = "tailorphon_criterion_column"
    CRITERION_FUNCTION = "tailorphon_criterion_function"
    CRITERION_NEGATED = "tailorphon_criterion_negated"
    CRITERION_VALUE = "tailorphon_criterion_value"

    # The dialog of a result: the search which found it, what it was given, and the file to save it in.
    RESULT_TASK = "tailorphon_result_task"
    RESULT = "tailorphon_result"
    PATH = "tailorphon_path"
    NAME = "tailorphon_name"

    # The file of an imported dictionary, and the one which was just written for the user.
    DICTIONARY_PATH = "tailorphon_dictionary_path"
    DICTIONARY_NAME = "tailorphon_dictionary_name"
    WRITTEN_FILE = "tailorphon_written_file"

    # -----------------------------------------------------------------------

    @staticmethod
    def of(name: str, end: str | int) -> str:
        """Return the name of a repeated field.

        :param name: (str) What the names of these fields have in common
        :param end: (str|int) What the field holds, or its number
        :return: (str)

        """
        return "{:s}_{:s}".format(name, str(end))
