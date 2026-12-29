"""
:filename: sppas.ui.swapp.app_annotate.models.annotate_provision.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The access of Annotate to the provision of files.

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

from ...swapp_base.swapp_provision import swappBaseProvision

# ---------------------------------------------------------------------------


class swappModelProvision(swappBaseProvision):
    """Call the provision of files on files: the batch, and what comes back.

    It is given the manager of that service, which the response holds, and it
    is the only class of this application which calls it on files. It reads
    the batch, says what it takes and gives back while the batch is
    annotated, gives back what was produced, and says when it has finished.

    """

    def get_folder(self) -> str:
        """Return the folder the files of the batch stand in.

        Online, it is the place the provision of files made for what the
        person sent: the report of a run is written there, beside them.

        :return: (str) Empty when the batch holds no file

        """
        _paths = self.files_for_app().get_paths()
        if len(_paths) == 0:
            return ""

        return _paths[0].get_id()

