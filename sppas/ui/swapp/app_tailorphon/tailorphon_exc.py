"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_exc.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The exceptions of Tailorphon, which are why an action is refused.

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

# ---------------------------------------------------------------------------


class swappRefusal(Exception):
    """The reason why something the user asked for was not done.

    It is the base class of the exceptions of Tailorphon. Each reason is a class. It has
    no message: it has the values which are concerned, like a token or the name of a file.
    The message is written by swappMessageView, in the language of the user.

    :example:
    >>> refusal = swappKnownToken("petit")
    >>> refusal.get_values()
    ("petit",)

    """

    def __init__(self, *values):
        """Create the exception.

        :param values: (tuple of str) What the reason bears on: a token, the name of a file, ...
        :raises: sppasTypeError: One of the values is not a string

        """
        for _value in values:
            if isinstance(_value, str) is False:
                raise sppasTypeError(_value, "str")

        super(swappRefusal, self).__init__(*values)

        self.__values = values

    # -----------------------------------------------------------------------

    def __str__(self) -> str:
        """Return the name of the class and the values, as the log has them (str)."""
        return " ".join((self.__class__.__name__,) + self.__values)

    # -----------------------------------------------------------------------

    def get_values(self) -> tuple:
        """Return what the reason bears on (tuple of str)."""
        return self.__values

# ---------------------------------------------------------------------------


class swappRefusedAction(swappRefusal, ValueError):
    """What the user gave can't be accepted, or the action is not possible.

    For example, a token is already in the dictionary, or its pronunciation is empty.
    Nothing was changed.

    """

# ---------------------------------------------------------------------------


class swappRefusedFile(swappRefusal, OSError):
    """A file can't be read, or can't be written.

    It is an OSError too: what expects the errors of the files also catches it.

    """

# ---------------------------------------------------------------------------
# What the user gave, or the action
# ---------------------------------------------------------------------------


class swappUnknownToken(swappRefusedAction):
    """The dictionary does not contain a token."""

    def __init__(self, token: str):
        """Create the exception.

        :param token: (str) The token
        :raises: sppasTypeError: It is not a string

        """
        super(swappUnknownToken, self).__init__(token)

# ---------------------------------------------------------------------------


class swappEmptyToken(swappRefusedAction):
    """No token is given."""

    def __init__(self):
        """Create the exception."""
        super(swappEmptyToken, self).__init__()

# ---------------------------------------------------------------------------


class swappWrongToken(swappRefusedAction):
    """The file of a dictionary can't contain a token, because of one of its characters."""

    def __init__(self, character: str):
        """Create the exception.

        :param character: (str) The character
        :raises: sppasTypeError: It is not a string

        """
        super(swappWrongToken, self).__init__(character)

# ---------------------------------------------------------------------------


class swappKnownToken(swappRefusedAction):
    """The dictionary already contains a token."""

    def __init__(self, token: str):
        """Create the exception.

        :param token: (str) The token
        :raises: sppasTypeError: It is not a string

        """
        super(swappKnownToken, self).__init__(token)

# ---------------------------------------------------------------------------


class swappEmptyPronunciation(swappRefusedAction):
    """No pronunciation is given."""

    def __init__(self):
        """Create the exception."""
        super(swappEmptyPronunciation, self).__init__()

# ---------------------------------------------------------------------------


class swappWrongPronunciation(swappRefusedAction):
    """A pronunciation has what separates two syllables or two pronunciations."""

    def __init__(self, separator: str):
        """Create the exception.

        :param separator: (str) The separator
        :raises: sppasTypeError: It is not a string

        """
        super(swappWrongPronunciation, self).__init__(separator)

# ---------------------------------------------------------------------------


class swappKnownPronunciation(swappRefusedAction):
    """A token already has a pronunciation."""

    def __init__(self, token: str, pronunciation: str):
        """Create the exception.

        :param token: (str) The token
        :param pronunciation: (str) The pronunciation
        :raises: sppasTypeError: One of them is not a string

        """
        super(swappKnownPronunciation, self).__init__(token, pronunciation)

# ---------------------------------------------------------------------------


class swappUnknownPronunciation(swappRefusedAction):
    """A token does not have a pronunciation."""

    def __init__(self, token: str, pronunciation: str):
        """Create the exception.

        :param token: (str) The token
        :param pronunciation: (str) The pronunciation
        :raises: sppasTypeError: One of them is not a string

        """
        super(swappUnknownPronunciation, self).__init__(token, pronunciation)

# ---------------------------------------------------------------------------


class swappNotInHistory(swappRefusedAction):
    """The token to restore is no longer in the history."""

    def __init__(self):
        """Create the exception."""
        super(swappNotInHistory, self).__init__()

# ---------------------------------------------------------------------------


class swappWrongN(swappRefusedAction):
    """The n of the n-grams is not an integer of at least 1."""

    def __init__(self):
        """Create the exception."""
        super(swappWrongN, self).__init__()

# ---------------------------------------------------------------------------


class swappWrongThresholds(swappRefusedAction):
    """A threshold is not a number."""

    def __init__(self):
        """Create the exception."""
        super(swappWrongThresholds, self).__init__()

# ---------------------------------------------------------------------------


class swappSyllablesExpected(swappRefusedAction):
    """A criterion requires the syllables, and the dictionary has none."""

    def __init__(self):
        """Create the exception."""
        super(swappSyllablesExpected, self).__init__()

# ---------------------------------------------------------------------------


class swappNoSyllabification(swappRefusedAction):
    """SPPAS does not syllabify a language."""

    def __init__(self):
        """Create the exception."""
        super(swappNoSyllabification, self).__init__()

# ---------------------------------------------------------------------------


class swappWrongPath(swappRefusedAction):
    """The path of the file to write is not the one of a folder."""

    def __init__(self):
        """Create the exception."""
        super(swappWrongPath, self).__init__()

# ---------------------------------------------------------------------------


class swappWrongFileName(swappRefusedAction):
    """The name of the file to write is missing, or it has a path."""

    def __init__(self):
        """Create the exception."""
        super(swappWrongFileName, self).__init__()

# ---------------------------------------------------------------------------


class swappNoReference(swappRefusedAction):
    """SPPAS provides no dictionary for a language."""

    def __init__(self):
        """Create the exception."""
        super(swappNoReference, self).__init__()

# ---------------------------------------------------------------------------


class swappNoPhonemes(swappRefusedAction):
    """SPPAS does not provide the phonemes: a dictionary in IPA can't be imported."""

    def __init__(self):
        """Create the exception."""
        super(swappNoPhonemes, self).__init__()

# ---------------------------------------------------------------------------


class swappNoIPA(swappRefusedAction):
    """SPPAS does not provide the phonemes: the dictionary can't be exported in IPA."""

    def __init__(self):
        """Create the exception."""
        super(swappNoIPA, self).__init__()

# ---------------------------------------------------------------------------


class swappNoLanguage(swappRefusedAction):
    """No language is given."""

    def __init__(self):
        """Create the exception."""
        super(swappNoLanguage, self).__init__()

# ---------------------------------------------------------------------------


class swappNoCode(swappRefusedAction):
    """The code of the new language is missing."""

    def __init__(self):
        """Create the exception."""
        super(swappNoCode, self).__init__()

# ---------------------------------------------------------------------------


class swappWrongCode(swappRefusedAction):
    """The code of the new language is not valid."""

    def __init__(self):
        """Create the exception."""
        super(swappWrongCode, self).__init__()

# ---------------------------------------------------------------------------


class swappKnownCode(swappRefusedAction):
    """A language of SPPAS has the code of the new one."""

    def __init__(self, code: str):
        """Create the exception.

        :param code: (str) The code of the language of SPPAS
        :raises: sppasTypeError: It is not a string

        """
        super(swappKnownCode, self).__init__(code)

# ---------------------------------------------------------------------------


class swappTooManyPairs(swappRefusedAction):
    """The file of the minimal pairs would be too large."""

    def __init__(self):
        """Create the exception."""
        super(swappTooManyPairs, self).__init__()

# ---------------------------------------------------------------------------


class swappWrongRegexp(swappRefusedAction):
    """A regular expression is not valid."""

    def __init__(self):
        """Create the exception."""
        super(swappWrongRegexp, self).__init__()

# ---------------------------------------------------------------------------


class swappNoTokenFound(swappRefusedAction):
    """No token meets the criteria."""

    def __init__(self):
        """Create the exception."""
        super(swappNoTokenFound, self).__init__()

# ---------------------------------------------------------------------------


class swappOneFileExpected(swappRefusedAction):
    """The user did not give a single file."""

    def __init__(self):
        """Create the exception."""
        super(swappOneFileExpected, self).__init__()

# ---------------------------------------------------------------------------


class swappNoCorpus(swappRefusedAction):
    """The user did not give any corpus."""

    def __init__(self):
        """Create the exception."""
        super(swappNoCorpus, self).__init__()

# ---------------------------------------------------------------------------


class swappNoAlignment(swappRefusedAction):
    """The corpus has no aligned token with its phonemes."""

    def __init__(self):
        """Create the exception."""
        super(swappNoAlignment, self).__init__()

# ---------------------------------------------------------------------------


class swappCorpusNotLoaded(swappRefusedAction):
    """The corpus could not be loaded."""

    def __init__(self):
        """Create the exception."""
        super(swappCorpusNotLoaded, self).__init__()

# ---------------------------------------------------------------------------


class swappEveryFolderTaken(swappRefusedAction):
    """There is no free deposit folder."""

    def __init__(self):
        """Create the exception."""
        super(swappEveryFolderTaken, self).__init__()

# ---------------------------------------------------------------------------


class swappNoFolder(swappRefusedAction):
    """The folder of the session could not be created."""

    def __init__(self):
        """Create the exception."""
        super(swappNoFolder, self).__init__()

# ---------------------------------------------------------------------------


class swappDictionaryNotRead(swappRefusedAction):
    """The dictionary of the session can't be read."""

    def __init__(self):
        """Create the exception."""
        super(swappDictionaryNotRead, self).__init__()

# ---------------------------------------------------------------------------


class swappNoRules(swappRefusedAction):
    """SPPAS has no more the rules the dictionary was syllabified with."""

    def __init__(self):
        """Create the exception."""
        super(swappNoRules, self).__init__()

# ---------------------------------------------------------------------------


class swappDictionaryNotChanged(swappRefusedAction):
    """The dictionary could not be changed."""

    def __init__(self):
        """Create the exception."""
        super(swappDictionaryNotChanged, self).__init__()

# ---------------------------------------------------------------------------


class swappDictionaryNotSaved(swappRefusedAction):
    """The dictionary could not be saved."""

    def __init__(self):
        """Create the exception."""
        super(swappDictionaryNotSaved, self).__init__()

# ---------------------------------------------------------------------------


class swappResultNotSaved(swappRefusedAction):
    """The result of a search could not be saved."""

    def __init__(self):
        """Create the exception."""
        super(swappResultNotSaved, self).__init__()

# ---------------------------------------------------------------------------


class swappDictionaryNotExported(swappRefusedAction):
    """The dictionary could not be exported."""

    def __init__(self):
        """Create the exception."""
        super(swappDictionaryNotExported, self).__init__()

# ---------------------------------------------------------------------------


class swappLexiconNotCreated(swappRefusedAction):
    """The lexicon could not be created."""

    def __init__(self):
        """Create the exception."""
        super(swappLexiconNotCreated, self).__init__()

# ---------------------------------------------------------------------------


class swappDictionaryNotSyllabified(swappRefusedAction):
    """The dictionary could not be syllabified."""

    def __init__(self):
        """Create the exception."""
        super(swappDictionaryNotSyllabified, self).__init__()

# ---------------------------------------------------------------------------


class swappNotPerformed(swappRefusedAction):
    """The action could not be performed, and nothing else is known."""

    def __init__(self):
        """Create the exception."""
        super(swappNotPerformed, self).__init__()

# ---------------------------------------------------------------------------


class swappUnexpectedRequest(swappRefusedAction):
    """The page can't send such a request: there is nothing to say to the user."""

    def __init__(self):
        """Create the exception."""
        super(swappUnexpectedRequest, self).__init__()

# ---------------------------------------------------------------------------
# The files
# ---------------------------------------------------------------------------


class swappExistingFile(swappRefusedFile):
    """The file to write already exists."""

    def __init__(self, name: str):
        """Create the exception.

        :param name: (str) The name of the file
        :raises: sppasTypeError: It is not a string

        """
        super(swappExistingFile, self).__init__(name)

# ---------------------------------------------------------------------------


class swappTooLargeFile(swappRefusedFile):
    """The file to write is larger than the server accepts. It only happens online."""

    def __init__(self):
        """Create the exception."""
        super(swappTooLargeFile, self).__init__()

# ---------------------------------------------------------------------------


class swappTooLargeDictionary(swappRefusedFile):
    """The dictionary to load is larger than the server accepts. It only happens online."""

    def __init__(self, name: str):
        """Create the exception.

        :param name: (str) The name of its file
        :raises: sppasTypeError: It is not a string

        """
        super(swappTooLargeDictionary, self).__init__(name)

# ---------------------------------------------------------------------------


class swappCorpusFileNotRead(swappRefusedFile):
    """A file of the corpus can't be read."""

    def __init__(self, name: str):
        """Create the exception.

        :param name: (str) The name of the file
        :raises: sppasTypeError: It is not a string

        """
        super(swappCorpusFileNotRead, self).__init__(name)

# ---------------------------------------------------------------------------


class swappDictionaryNotLoaded(swappRefusedFile):
    """The dictionary could not be loaded."""

    def __init__(self, name: str):
        """Create the exception.

        :param name: (str) The name of its file, or the code of its language
        :raises: sppasTypeError: It is not a string

        """
        super(swappDictionaryNotLoaded, self).__init__(name)
