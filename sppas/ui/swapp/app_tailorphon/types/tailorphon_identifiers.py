"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_identifiers.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The identifiers several nodes of the Tailorphon application share.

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

class swappIdentifiers:
    """The identifiers of the parts of the page which other parts name."""

    # The form which carries the record of Tailorphon: every field of the page belongs to it.
    FORM = "tailorphon_form"

    # The section of the files, where the container of the provision of files is placed.
    FILES = "tailorphon_files_panel"

    # The actions to import a dictionary, to open one and to create one, which their button of the menu shows.
    IMPORT_PANEL = "tailorphon_import_panel"
    OPEN_PANEL = "tailorphon_open_panel"
    CREATE_PANEL = "tailorphon_create_panel"

    # The text which says why no dictionary can be opened.
    OPEN_STATE = "tailorphon_open_state"
