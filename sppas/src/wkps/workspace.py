# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.wkps.workspace.py
:author:   Barthélémy Drabczuk, Brigitte Bigi
:contact:  contact@sppas.org
:summary:  The application workspace manager.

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

Description:
============

Use instances of these classes to hold data related to filenames and
references.

Files are structured in a fixed tree-like structure:
    - a sppasWorkspace contains a list of FilePath,
    - a FilePath contains a list of FileRoot,
    - a FileRoot contains a list of FileName,
    - a FileName is limited to regular file names (no links, etc).

References are structured as:
    - a sppasWorkspace contains a list of sppasCatReference,
    - a sppasCatReference contains a list of sppasRefAttribute.

Example:
========

The file 'C:\\Users\\MyName\\Desktop\\myfile.pdf' and the file
'C:\\Users\\MyName\\Desktop\\myfile.txt' will be in the following tree:

    + sppasWorkspace:
        + FilePath: id='C:\\Users\\MyName\\Desktop'
            + FileRoot: id='C:\\Users\\MyName\\Desktop\\myfile'
                + FileName:
                    * id='C:\\Users\\MyName\\Desktop\\myfile.pdf'
                    * name='myfile'
                    * extension='.PDF'
                + FileName:
                    * id='C:\\Users\\MyName\\Desktop\\myfile.txt'
                    * name='myfile'
                    * extension='.TXT'


Raised exceptions:
==================

    - FileOSError (error 9010)
    - FileTypeError (error 9012)
    - PathTypeError (error 9014)
    - FileRootValueError (error 9030)

"""

from __future__ import annotations
import os
import warnings
import logging
import uuid

from sppas.core.coreutils import sppasTypeError

from .filebase import FileBase, States
from .fileref import sppasCatReference
from .filestructure import FileName, FileRoot, FilePath
from .wkpexc import FileAddValueError

# ---------------------------------------------------------------------------


class sppasWorkspace(object):
    """Represent the data linked to a list of files and a list of references.

    sppasWorkspace is the container for a list of files and a catalog.
    It organizes files hierarchically as a collection of FilePath instances,
    each of which is a collection of FileRoot instances, each of which is a 
    collection of FileName. The catalog is a list of sppasCatReference instances
    each of which is a list of key/att-value.

    """

    def __init__(self, identifier: str | None = None):
        """Constructor of a sppasWorkspace.

        :param identifier: (str) A unique one is assigned if None is given

        """
        if identifier is None:
            identifier = str(uuid.uuid4())
        self._id = identifier
        self.__paths = list()
        self.__refs = list()

    # -----------------------------------------------------------------------

    def get_id(self) -> str:
        """Return the identifier of the workspace (str)."""
        return self._id

    # -----------------------------------------------------------------------

    id = property(get_id, None)

    # -----------------------------------------------------------------------
    # Methods to add data
    # -----------------------------------------------------------------------

    def add(self, file_object: FilePath | sppasCatReference) -> None:
        """Add an object into the data.

        IMPLEMENTED ONLY FOR paths and references.

        :param file_object: (FileBase)
        :raises: sppasTypeError: The given object is not a FileBase-subclass
        :raises: FileAddValueError: An object with the same identifier is already in the workspace
        :raises: NotImplementedError: The given object is a FileName or a FileRoot

        """
        if isinstance(file_object, (FileName, FileRoot, FilePath, sppasCatReference)) is False:
            raise sppasTypeError(file_object, "FileBase-subclass")

        if isinstance(file_object, FilePath):
            if file_object in self.__paths:
                raise FileAddValueError(file_object.id)
            self.__paths.append(file_object)

        elif isinstance(file_object, sppasCatReference):
            self.add_ref(file_object)

        else:
            raise NotImplementedError(
                "Adding a {} in a workspace is not implemented yet."
                "".format(type(file_object)))

    # -----------------------------------------------------------------------

    def add_file(self, filename: str, brothers: bool = False, ctime: float = 0.) -> list:
        """Add file(s) in the list from a file name.

        :param filename: (str) Absolute or relative name of a file
        :param brothers: (bool) Add also all files sharing the same root as the given file
        :param ctime: (float) Add files only if created/modified after time in seconds since the epoch
        :raises: OSError: The file does not exist
        :return: (list of FileBase) List of added objects, empty if nothing was added

        """
        # get or create the corresponding FilePath()
        new_fp = FilePath(os.path.dirname(filename))
        for fp in self.__paths:
            if fp.id == new_fp.id:
                new_fp = fp

        # add the file(s) into the FilePath() structure
        added = new_fp.append(filename, brothers, ctime)

        # this is a new path to add into the workspace
        if added is None:
            added = list()
        elif added is not None and new_fp not in self.__paths:
            self.__paths.append(new_fp)

        return added

    # -----------------------------------------------------------------------

    def remove_file(self, filename: str | FileName) -> list:
        """Remove a file in the list from its file name.

        Its root and path are also removed if empties, or their state is
        updated.

        :param filename: (str) Absolute or relative name of a file
        :return: (list) Identifiers of removed objects

        """
        if isinstance(filename, FileName) is True:
            fn_id = filename.get_id()
        else:
            fn_id = os.path.abspath(filename)

        path = None
        root = None
        removed = list()
        for fp in self.__paths:
            if fp.get_id() == os.path.dirname(fn_id):
                for fr in fp:
                    rem_id = fr.remove(fn_id)
                    if rem_id is not None:
                        removed.append(rem_id)
                        root = fr
                        path = fp
                        break

        # if we removed a file, check if its root/path have to be removed too
        if root is not None:
            # The file was removed. Check to remove (or not) the root.
            if len(root) == 0:
                removed.append(root.get_id())
                path.remove(root)
            else:
                root.update_state()

            if len(path) == 0:
                removed.append(path.get_id())
                self.__paths.remove(path)
            else:
                path.update_state()

        return removed

    # -----------------------------------------------------------------------

    def add_ref(self, ref: sppasCatReference) -> None:
        """Add a reference in the list from its file name.

        :param ref: (sppasCatReference) Reference to add
        :raises: sppasTypeError: The given object is not a sppasCatReference
        :raises: FileAddValueError: A reference with the same identifier is already in the workspace

        """
        if isinstance(ref, sppasCatReference) is False:
            raise sppasTypeError(ref, 'sppasCatReference')

        for refe in self.__refs:
            if refe.id == ref.id:
                raise FileAddValueError(refe.id)

        self.__refs.append(ref)

    # -----------------------------------------------------------------------

    def remove_refs(self, state: int = States().CHECKED) -> int:
        """Remove all references of the given state.

        :param state: (States)
        :return: (int) Number of removed refs

        """
        # Fix the list of references to be removed
        removes = list()
        for ref in self.__refs:
            if ref.state == state:
                removes.append(ref)

        # Remove these references of the roots
        for fp in self.__paths:
            for fr in fp:
                for fc in removes:
                    fr.remove_ref(fc)

        # Remove these references of the list of existing references
        nb = len(removes)
        for ref in reversed(removes):
            self.__refs.remove(ref)

        return nb

    # -----------------------------------------------------------------------

    def get_refs(self) -> list:
        """Return the list of references."""
        return self.__refs

    # -----------------------------------------------------------------------

    def update(self) -> None:
        """Update the data: missing files, properties changed.

        Empty FileRoot and FilePath are not removed: see remove_empties().

        """
        for fp in self.__paths:
            for fr in reversed(fp):
                for fn in reversed(fr):
                    fn.update_properties()
                fr.update_state()
            fp.update_state()

    # -----------------------------------------------------------------------

    def remove_files(self, state: int = States().CHECKED) -> int:
        """Remove all files of the given state.

        Do not remove empty roots or paths.

        :param state: (States)
        :return: (int)

        """
        nb = 0
        for fp in self.__paths:
            for fr in reversed(fp):
                for fn in reversed(fr):
                    if fn.get_state() == state:
                        fr.remove(fn)
                        nb += 1
                fr.update_state()
            fp.update_state()

        return nb

    # -----------------------------------------------------------------------

    def remove_empties(self) -> None:
        """Remove paths and roots without files."""
        for fp in reversed(self.__paths):
            for fr in reversed(fp):
                if len(fr) == 0:
                    fp.remove(fr)
            if len(fp) == 0:
                self.__paths.remove(fp)

    # -----------------------------------------------------------------------

    def get_paths(self) -> list:
        """Return all the stored paths.

        :return: (list of FilePath)

        """
        return self.__paths

    # -----------------------------------------------------------------------

    def get_object(self, identifier: str) -> sppasWorkspace | FileBase | None:
        """Return the file object matching the given identifier.

        :param identifier: (str)
        :return: (sppasWorkspace, FilePath, FileRoot, FileName, sppasCatReference)

        """
        for ref in self.get_refs():
            if ref.id == identifier:
                return ref

        for fp in self.__paths:
            obj = fp.get_object(identifier)
            if obj is not None:
                return obj

        # A reference can have the same identifier as the workspace
        if self.id == identifier:
            return self

        return None

    # -----------------------------------------------------------------------

    def set_object_state(self, state: int, file_obj: FileBase | None = None) -> list:
        """Set the state of any or all FileBase within sppasWorkspace.

        The default case is to set the state to all FilePath and FileRefence.

        It is not allowed to manually assign one of the "AT_LEAST" states.
        They are automatically fixed depending on the paths states.

        :param state: (int) One of the States() to set the file to
        :param file_obj: (FileBase) the specific file to set the state to. None to set all files
        :raises: sppasTypeError: The given object, or the given state, is not of the expected type
        :return: list of modified objects

        """
        modified = list()
        if file_obj is None:
            for fp in self.__paths:
                modified.extend(fp.set_state(state))
            for ref in self.__refs:
                if ref.set_state(state) is True:
                    modified.append(ref)

        else:
            if isinstance(file_obj, sppasCatReference):
                if file_obj.set_state(state) is True:
                    modified.append(file_obj)

            elif isinstance(file_obj, FilePath):
                modified = file_obj.set_state(state)

            elif isinstance(file_obj, (FileRoot, FileName)):
                # search for the FilePath matching with the file_obj
                for fp in self.__paths:
                    # test if file_obj is a root or name in this fp
                    cur_obj = fp.get_object(file_obj.id)
                    if cur_obj is not None:
                        # this object is a child of this fp
                        m = fp.set_object_state(state, file_obj)
                        if len(m) > 0:
                            modified.extend(m)
                        break
            else:
                logging.error("Wrong type of the object: {:s}"
                              "".format(str(type(file_obj))))
                raise sppasTypeError(file_obj, 'FileBase')

        return modified

    # -----------------------------------------------------------------------

    def set_state(self, value: int) -> None:
        """Set the state of this sppasWorkspace instance.

        :param value: (States)

        """
        warnings.warn("Do not set a state: A workspace has no state anymore."
                      "", DeprecationWarning)

    # -----------------------------------------------------------------------

    def associate(self) -> int:
        """Associate the checked references to the checked roots.

        Only the roots with at least one checked file, and only the checked
        references are considered.

        :return: (int) Number of associations which were added

        """
        ref_checked = self.get_reference_from_state(States().CHECKED)
        if len(ref_checked) == 0:
            return 0

        associed = 0
        for fp in self.__paths:
            for fr in fp:
                if fr.get_state() in (States().AT_LEAST_ONE_CHECKED, States().CHECKED):
                    for ref in ref_checked:
                        added = fr.add_ref(ref)
                        if added is True:
                            associed += 1

        return associed

    # -----------------------------------------------------------------------

    def dissociate(self) -> int:
        """Remove the checked references of the checked roots.

        Only the roots with at least one checked file, and only the checked
        references are considered.

        :return: (int) Number of associations which were removed

        """
        ref_checked = self.get_reference_from_state(States().CHECKED)
        if len(ref_checked) == 0:
            return 0

        dissocied = 0
        for fp in self.__paths:
            for fr in fp:
                if fr.get_state() in (States().AT_LEAST_ONE_CHECKED, States().CHECKED):
                    for ref in ref_checked:
                        removed = fr.remove_ref(ref)
                        if removed is True:
                            dissocied += 1
        return dissocied

    # -----------------------------------------------------------------------

    def is_empty(self) -> bool:
        """Return True if there is no path and no reference."""
        return len(self.__paths) + len(self.__refs) == 0

    # -----------------------------------------------------------------------

    def get_filepath_from_state(self, state: int) -> list:
        """Return every FilePath of the given state.

        """
        paths = list()
        for fp in self.__paths:
            if fp.get_state() == state:
                paths.append(fp)
        return paths

    # -----------------------------------------------------------------------

    def get_fileroot_from_state(self, state: int) -> list:
        """Return every FileRoot in the given state.

        """
        roots = list()
        for fp in self.__paths:
            for fr in fp:
                if fr.get_state() == state:
                    roots.append(fr)
        return roots

    # -----------------------------------------------------------------------

    def get_fileroot_with_ref(self, ref: sppasCatReference) -> list:
        """Return every FileRoot with the given reference."""
        roots = list()
        for fp in self.__paths:
            for fr in fp:
                if fr.has_ref(ref) is True:
                    roots.append(fr)
        return roots

    # -----------------------------------------------------------------------

    def get_filename_from_state(self, state: int) -> list:
        """Return every FileName in the given state.

        """
        if len(self.__paths) == 0:
            return list()

        files = list()
        for fp in self.__paths:
            for fr in fp:
                for fn in fr:
                    if fn.get_state() == state:
                        files.append(fn)
        return files

    # -----------------------------------------------------------------------

    def get_reference_from_state(self, state: int) -> list:
        """Return every Reference in the given state.

        """
        if len(self.__refs) == 0:
            return list()

        refs = list()
        for r in self.__refs:
            if r.get_state() == state:
                refs.append(r)
        return refs

    # -----------------------------------------------------------------------

    def has_locked_files(self) -> bool:
        """Return True if at least one of the files is locked."""
        for fp in self.__paths:
            if fp.get_state() in (States().AT_LEAST_ONE_LOCKED, States().LOCKED):
                return True
        return False

    # -----------------------------------------------------------------------

    def get_parent(self, filebase: FileName | FileRoot) -> FileRoot | FilePath | None:
        """Return the parent of an object.

        :param filebase: (FileName or FileRoot).
        :raises: sppasTypeError: The given object is neither a FileName nor a FileRoot
        :return: (FileRoot or FilePath)

        """
        if isinstance(filebase, FileName):
            return self.get_object(FileRoot.root(filebase.id))

        if isinstance(filebase, FileRoot):
            fp = FilePath(os.path.dirname(filebase.id))
            return self.get_object(fp.id)

        raise sppasTypeError(filebase, "FileName, FileRoot")

    # -----------------------------------------------------------------------

    def unlock(self, entries: list | None = None) -> int:
        """Unlock the given list of files.

        :param entries: (list, None) List of FileName to unlock
        :return: number of unlocked entries

        """
        i = 0
        if entries is None:
            for fp in self.__paths:
                i += fp.unlock()

        elif isinstance(entries, list):
            for fp in self.__paths:
                for fr in fp:
                    for fn in fr:
                        if fn in entries and fn.get_state() == States().LOCKED:
                            fn.set_state(States().CHECKED)
                            i += 1
                    if i > 0:
                        fr.update_state()
                if i > 0:
                    fp.update_state()

        return i

    # -----------------------------------------------------------------------
    # Proprieties
    # -----------------------------------------------------------------------

    paths = property(get_paths, None)
    refs = property(get_refs, None)

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __contains__(self, ident: str) -> bool:
        for fp in self.__paths:
            if fp.id == ident:
                return True
        for ref in self.__refs:
            if ref.id == ident:
                return True
        return False

    def __hash__(self) -> int:
        """Return the hash of the identifier.

        :return: (int)

        """
        return hash(self.get_id())
