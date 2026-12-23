# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.wkps.sppasWkps.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Management of the workspace files of the application.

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
import os
import logging
import shutil

from sppas.core.config import paths
from sppas.core.coreutils import sppasIndexError
from sppas.core.coreutils import sppasUnicode

from .filebase import FileBase
from .wkpexc import FileTypeError
from .wkpexc import WkpExtensionError, WkpIdValueError
from .wkpexc import WkpExportBlankError, WkpDeleteBlankError, WkpRenameBlankError, WkpSaveBlankError
from .wkpexc import WkpExportValueError, WkpNameError, WkpFileError
from .workspace import sppasWorkspace
from .wio.wkpreadwrite import sppasWkpRW

# ---------------------------------------------------------------------------


class sppasWkps(object):
    """Manage the set of workspaces.

    A workspace is made of:

        - a file in which data are saved and loaded when needed;
        - a name, matching the filename without path nor extension.

    """

    def __init__(self):
        """Create a sppasWkps instance.

        Load the list of existing wjson file names of the workspaces folder
        of the software.

        """
        wkp_dir = paths.wkps
        if os.path.exists(wkp_dir) is False:
            os.mkdir(wkp_dir)

        self.__wkps = list()
        self.__wkps.append("Blank")
        self.ext = "." + sppasWkpRW.default_extension()

        self.set_workspaces()

    # -----------------------------------------------------------------------

    def set_workspaces(self) -> None:
        """Fix the list of existing workspaces in the software.

        Append the workspaces found on disk to the current list. It does
        not clear the list first: see update() to re-scan from scratch.

        """
        for fn in os.listdir(paths.wkps):
            fn_observed, ext_observed = os.path.splitext(fn)
            if ext_observed.lower() == self.ext:
                # remove path and extension to set the name of the workspace
                wkp_name = os.path.basename(fn_observed)
                # append in the list, unless already known
                if wkp_name not in self.__wkps:
                    self.__wkps.append(wkp_name)
                    logging.info('Workspace added: {:s}'.format(wkp_name))

    # ------------------------------------------------------------------------

    def update(self) -> None:
        """Re-scan the workspaces folder and update the list accordingly.

        The list of workspaces is built once, at instantiation. A workspace
        created, renamed or deleted by another process -- typically, the wx
        interface, running in its own process with its own sppasWkps
        instance -- is invisible until this method is called: it aligns
        the list on the current content of the workspaces folder.

        Only "Blank" is guaranteed to remain at index 0: a workspace file
        deleted on disk since the last scan is removed from the list, one
        appearing is appended. The index of an unaffected workspace does
        not change: the update is unordered on the workspaces found on
        disk, but "Blank" always stays first.

        """
        found = set()
        for fn in os.listdir(paths.wkps):
            fn_observed, ext_observed = os.path.splitext(fn)
            if ext_observed.lower() == self.ext:
                found.add(os.path.basename(fn_observed))

        # Remove the workspaces no longer on disk, "Blank" excepted: it has
        # no file of its own.
        for wkp_name in list(self.__wkps):
            if wkp_name != "Blank" and wkp_name not in found:
                self.__wkps.remove(wkp_name)
                logging.info('Workspace removed: {:s}'.format(wkp_name))

        # Append the ones not yet known.
        for wkp_name in found:
            if wkp_name not in self.__wkps:
                self.__wkps.append(wkp_name)
                logging.info('Workspace added: {:s}'.format(wkp_name))

    # ------------------------------------------------------------------------

    def import_from_file(self, filename: str) -> str:
        """Import and append an external workspace.

        :param filename: (str)
        :return: The real name used to save the workspace

        """
        if os.path.exists(filename) is False:
            raise FileTypeError(filename)

        name, ext = os.path.splitext(os.path.basename(filename))
        # remove the "." at the beginning of the extension
        ext = ext[1:]
        # check if the workspace is one of the supported file extensions
        if ext.lower() not in sppasWkpRW.extensions():
            raise WkpExtensionError(ext)

        # Check if a workspace with the same name is not already existing
        u_name = self.__raises_existing(name)

        # Copy the file -- modify the filename if any
        try:
            dest = os.path.join(paths.wkps, u_name + self.ext)
            shutil.copyfile(filename, dest)
        except:
            # We should raise a customized exception.
            raise

        # Test if the wkp can be parsed
        try:
            w = sppasWkpRW(filename).read()
        except:
            # remove of the workspaces directory.
            os.remove(dest)
            raise

        # Append in the list
        self.__wkps.append(u_name)
        return u_name

    # -----------------------------------------------------------------------

    def new(self, name: str) -> str:
        """Create and append a new empty workspace.

        :param name: (str) Name of the workspace to create.
        :raises: IOError: The file can't be written
        :raises: ValueError: The name is empty, or a workspace already has this name
        :return: The real name used to save the workspace

        """
        # set the name in unicode and with the appropriate extension
        u_name = self.__raises_existing(name)

        # create the empty workspace data & save
        fn = os.path.join(paths.wkps, u_name) + self.ext

        wkp = sppasWorkspace(u_name)
        sppasWkpRW(fn).write(wkp)
        self.__wkps.append(u_name)

        return u_name

    # -----------------------------------------------------------------------

    def export_to_file(self, index: int, filename: str) -> None:
        """Save an existing workspace into an external file.

        Override filename if the file already exists.

        :param index: (int) Index of the workspace to save data in
        :param filename: (str)
        :raises: IOError: The file can't be read or written

        """
        if index == 0:
            raise WkpExportBlankError

        u_name = self[index]
        fn = os.path.join(paths.wkps, u_name) + self.ext
        if fn == filename:
            raise WkpExportValueError(filename)

        shutil.copyfile(fn, filename)

    # -----------------------------------------------------------------------

    def delete(self, index: int) -> None:
        """Delete the workspace with the given index.

        :param index: (int) Index of the workspace
        :raises: IndexError: The index is not one of a workspace, or it is the 'Blank' one

        """
        if index == 0:
            raise WkpDeleteBlankError

        try:
            fn = self.check_filename(index)
            os.remove(fn)
        except OSError:
            # The file was not existing. no need to remove!
            pass

        self.__wkps.pop(index)

    # -----------------------------------------------------------------------

    def index(self, name: str) -> int:
        """Return the index of the workspace with the given name.

        :param name: (str)
        :raises: ValueError: No workspace has this name
        :return: (int)

        """
        return self.__wkps.index(self.__raises_not_existing(name))

    # -----------------------------------------------------------------------

    def rename(self, index: int, new_name: str) -> str:
        """Set a new name to the workspace at the given index.

        :param index: (int) Index of the workspace
        :param new_name: (str) New name of the workspace
        :raises: IndexError: The index is not one of a workspace, or it is the 'Blank' one
        :raises: OSError: The workspace has no file
        :return: (str)

        """
        if index == 0:
            raise WkpRenameBlankError

        cur_name = self[index]
        u_name = sppasUnicode(new_name).to_strip()
        if cur_name == u_name:
            return cur_name

        # The case of the current name can be changed
        if cur_name.lower() != u_name.lower():
            u_name = self.__raises_existing(new_name)

        src = self.check_filename(index)
        dest = os.path.join(paths.wkps, u_name) + self.ext
        shutil.move(src, dest)
        self.__wkps[index] = u_name

        return u_name

    # -----------------------------------------------------------------------

    def check_filename(self, index: int) -> str:
        """Get the filename of the workspace at the given index.

        :param index: (int) Index of the workspace
        :raises: IndexError: The index is not one of a workspace
        :raises: OSError: The workspace has no file
        :return: (str) name of the file


        """
        fn = os.path.join(paths.wkps, self[index]) + self.ext
        if os.path.exists(fn) is False:
            raise WkpFileError(self[index])

        return fn

    # -----------------------------------------------------------------------

    def load_data(self, index: int) -> sppasWorkspace:
        """Return the data of the workspace at the given index.

        :param index: (int) Index of the workspace
        :raises: IndexError: The index is not one of a workspace
        :return: (sppasWorkspace) An empty one if the workspace has no file

        """
        if index == 0:
            return sppasWorkspace()

        try:
            filename = self.check_filename(index)
        except OSError as e:
            logging.error("Workspace can't be loaded: {}".format(str(e)))
            return sppasWorkspace()

        return sppasWkpRW(filename).read()

    # -----------------------------------------------------------------------

    def save_data(self, data: sppasWorkspace, index: int = -1) -> str:
        """Save data into a workspace.

        The data can already match an existing workspace or a new workspace
        is created. Raises indexerror if is attempted to save the 'Blank'
        workspace.

        :param data: (sppasWorkspace) Data of a workspace to save
        :param index: (int) Index of the workspace to save data in
        :raises: IOError: The file can't be written
        :raises: IndexError: The index is not one of a workspace, or it is the 'Blank' one
        :return: The real name used to save the workspace

        """
        if index == 0:
            raise WkpSaveBlankError

        if index == -1:
            u_name = self.new("New workspace")
        else:
            u_name = self[index]

        filename = os.path.join(paths.wkps, u_name) + self.ext
        parser = sppasWkpRW(filename)
        parser.write(data)

        return u_name

    # -----------------------------------------------------------------------
    # Private useful methods
    # -----------------------------------------------------------------------

    def __raises_not_existing(self, name: str) -> str:
        """Return the name of the workspace matching the given one.

        The name with the same case is preferred, then the case is ignored.

        :param name: (str)
        :raises: WkpNameError: no workspace has this name
        :return: (str)

        """
        sp = sppasUnicode(name)
        u_name = sp.to_strip()
        if u_name in self.__wkps:
            return u_name

        for a in self.__wkps:
            if a.lower() == u_name.lower():
                return a

        raise WkpNameError(u_name)

    # -----------------------------------------------------------------------

    def __raises_existing(self, name: str) -> str:
        """Return the name if it can be the one of a new workspace.

        :param name: (str)
        :raises: FileIdValueError: the name is empty
        :raises: WkpIdValueError: a workspace already has this name
        :return: (str)

        """
        sp = sppasUnicode(name)
        u_name = FileBase.validate_id(sp.to_strip())
        contains = False
        for a in self.__wkps:
            if a.lower() == u_name.lower():
                contains = True
                break
        if contains is True:
            raise WkpIdValueError(u_name)
        return u_name

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __len__(self) -> int:
        """Return the number of workspaces."""
        return len(self.__wkps)

    def __iter__(self):
        for a in self.__wkps:
            yield a

    def __getitem__(self, i: int) -> str:
        try:
            item = self.__wkps[i]
        except IndexError:
            raise sppasIndexError(i)
        return item

    def __contains__(self, name: str) -> bool:
        sp = sppasUnicode(name)
        u_name = sp.to_strip()
        for a in self.__wkps:
            if a.lower() == u_name.lower():
                return True
        return False
