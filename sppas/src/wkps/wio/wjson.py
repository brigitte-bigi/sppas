# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.wkps.wio.wjson.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  A reader/writer of wjson workspace file format.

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
import json
import logging
from collections import OrderedDict

from sppas.core.config import sg

from ..filebase import FileBase, States
from ..filestructure import FilePath, FileRoot, FileName
from ..fileref import sppasCatReference, sppasRefAttribute
from ..wkpexc import AttributeTypeValueError, FileOSError

from .basewkpio import sppasBaseWkpIO

# ---------------------------------------------------------------------------


class sppasWJSON(sppasBaseWkpIO):
    """Reader and writer of a workspace in wjson format.

    """

    def __init__(self, name: str | None = None):
        """Initialize a sppasWJSON instance.

        :param name: (str) The name of the workspace

        """
        if name is None:
            name = self.__class__.__name__
        super(sppasWJSON, self).__init__(name)

        self.default_extension = "wjson"
        self.software = sg.__name__

    # -----------------------------------------------------------------------

    @staticmethod
    def detect(filename: str) -> bool:
        """Check whether a file is of wjson format or not.

        :param filename: (str) Name of the file to detect
        :return: (bool)

        """
        try:
            with open(filename, 'r', encoding="UTF-8") as f:
                f.readline()
                doctype_line = f.readline().strip()
        except IOError:
            return False
        except UnicodeDecodeError:
            return False

        return "wjson" in doctype_line

    # -----------------------------------------------------------------------

    def read(self, filename: str) -> None:
        """Read a wjson file and fill the the sppasWSJON.

        :param filename: (str)

        """
        if os.path.exists(filename) is False:
            raise FileOSError(filename)
        with open(filename, 'r', encoding="UTF-8", newline="") as f:
            d = json.load(f)
            self._parse(d, os.path.dirname(os.path.abspath(filename)))

    # -----------------------------------------------------------------------

    def write(self, filename: str) -> None:
        """Write in the filename.

        :param filename: (str)

        """
        serialized_dict = self._serialize(
            os.path.dirname(os.path.abspath(filename)))
        # The file is opened only if the data can be converted: an existing
        # one is not lost if they can't.
        content = json.dumps(serialized_dict, indent=4, separators=(',', ': '))
        with open(filename, 'w', encoding="UTF-8", newline="") as f:
            f.write(content)

    # -----------------------------------------------------------------------

    def serialize(self, anchor_dir: str = "") -> dict:
        """Convert this sppasWJSON instance into a serializable structure.

        :param anchor_dir: (str) Anchor folder of the relative paths, or
        an empty string to store absolute paths only.
        :return: (dict) a dictionary that can be serialized

        """
        return self._serialize(anchor_dir)

    # -----------------------------------------------------------------------

    def parse(self, d: dict, anchor_dir: str = "") -> str:
        """Fill the data of this sppasWJSON with the given dictionary.

        :param d: (dict)
        :param anchor_dir: (str) Anchor folder of the relative paths, or
        an empty string to resolve absolute paths only.
        :return: the id of the workspace

        """
        return self._parse(d, anchor_dir)

    # -----------------------------------------------------------------------

    def _serialize(self, anchor_dir: str = "") -> dict:
        """Convert this sppasWJSON instance into a serializable structure.

        :param anchor_dir: (str) Folder of the written file, the anchor
        of its relative paths.
        :return: (dict) a dictionary that can be serialized

        """
        d = OrderedDict()

        # Factual information about this file and this sppasWJSON
        d['wjson'] = "2.0"              # WJSON format version
        d['software'] = self.software   # the tool that is writing this file
        d['version'] = sg.__version__   # the version of the tool
        d['id'] = self.id               # identifier of the wkp

        # The list of paths/roots/files stored in this sppasWorkspace()
        d['paths'] = list()
        for fp in self.get_paths():
            d['paths'].append(self._serialize_path(fp, anchor_dir))

        # The list of references/attributes stored in this sppasWorkspace()
        d['catalogue'] = list()
        for fref in self.get_refs():
            d['catalogue'].append(self._serialize_ref(fref))

        return d

    # -----------------------------------------------------------------------

    def _serialize_ref(self, fref: sppasCatReference) -> dict:
        """Convert a sppasCatReference into a serializable structure.

        :param fref: (sppasCatReference)
        :return: (dict) a dictionary that can be serialized

        """
        dict_ref = dict()
        dict_ref["id"] = fref.get_id()
        dict_ref["state"] = fref.get_state()
        dict_ref["type"] = fref.get_type()
        dict_ref["subjoin"] = fref.subjoined

        dict_ref["attributes"] = list()
        # serialize the attributes in a reference
        for att in fref:
            dict_ref["attributes"].append(self._serialize_attributes(att))

        return dict_ref

    # -----------------------------------------------------------------------

    @staticmethod
    def _serialize_attributes(att: sppasRefAttribute) -> dict:
        """Convert a sppasRefAttribute into a serializable structure.

        :param att: (sppasRefAttribute)
        :return: (dict) a dictionary that can be serialized

        """
        dict_att = dict()
        dict_att["id"] = att.get_id()
        dict_att["value"] = att.get_value()
        dict_att["type"] = att.get_value_type()
        dict_att["descr"] = att.get_description()

        return dict_att

    # -----------------------------------------------------------------------

    def _serialize_path(self, fp: FilePath, anchor_dir: str = "") -> dict:
        """Convert a FilePath into a serializable structure.

        :param fp: (FilePath)
        :param anchor_dir: (str) Folder of the written file, the anchor
        of its relative paths.
        :return: (dict) a dictionary that can be serialize

        """
        dict_path = dict()

        # Systematically save the path with the "/" instead of the os separator
        path = fp.get_id()
        path = path.replace(os.sep, "/")
        dict_path["id"] = path

        # Save the path relatively to the folder of the written file
        if len(anchor_dir) > 0:
            try:
                rel_path = os.path.relpath(fp.get_id(), anchor_dir)
                rel_path = rel_path.replace(os.sep, "/")
                dict_path["rel"] = rel_path
            except ValueError:
                # On Windows, a ValueError is raised if the anchor and
                # the path are not on the same drive: no relative path.
                pass

        # serialize the roots
        dict_path["roots"] = list()
        for fr in fp:
            dict_path["roots"].append(self._serialize_root(fr))

        if fp.subjoined is not None:
            dict_path['subjoin'] = fp.subjoined

        return dict_path

    # -----------------------------------------------------------------------

    def _serialize_root(self, fr: FileRoot) -> dict:
        """Convert a FileRoot into a serializable structure.

        :param fr: (FileRoot)
        :return: (dict) a dictionary that can be serialize

        """
        dict_root = dict()
        dict_root["id"] = fr.get_id().split(os.sep)[-1]

        # serialize files
        dict_root["files"] = list()
        for fn in fr:
            dict_root["files"].append(self._serialize_files(fn))

        # references identifiers are stored into a list
        dict_root["refids"] = list()
        for ref in fr.get_references():
            dict_root["refids"].append(ref.get_id())

        # subjoined data are simply added as-it
        # (it's risky, the embedded data could be un-serializable by json...)
        if fr.subjoined is not None:
            dict_root['subjoin'] = fr.subjoined

        return dict_root

    # -----------------------------------------------------------------------

    @staticmethod
    def _serialize_files(fn: FileName) -> dict:
        """Convert a FileName into a serializable structure.

        :param fn: (FileName)
        :return: (dict) a dictionary that can be serialized

        """
        dict_file = dict()
        dict_file["id"] = fn.get_id().split(os.sep)[-1]
        dict_file["state"] = fn.get_state()

        # subjoined data are simply added as-it
        if fn.subjoined is not None:
            dict_file['subjoin'] = fn.subjoined

        return dict_file

    # -----------------------------------------------------------------------

    def _parse(self, d: dict, anchor_dir: str = "") -> str:
        """Fill the data of a sppasWJSON reader with the given dictionary.

        :param d: (dict)
        :param anchor_dir: (str) Folder of the workspace file, the anchor
        of its relative paths.
        :return: the id of the workspace

        """
        try:
            wid = d.get('id', None)
            if wid is None:
                raise KeyError("Workspace 'id' is missing of the dictionary to parse. ")
            self._id = FileBase.validate_id(wid)
        except ValueError as e:
            # We keep our current 'id'
            logging.warning(str(e))
        except KeyError as e:
            logging.warning(str(e))

        version = d.get('wjson', None)
        if version is None:
            raise KeyError("Version of the wjson is missing of the dictionary to parse. ")

        if 'catalogue' in d:
            for dict_ref in d['catalogue']:
                try:
                    self._parse_ref(dict_ref)
                except (KeyError, ValueError, TypeError, IndexError) as e:
                    logging.error("Reference can't be saved to the workspace: {:s}"
                                  "".format(str(e)))

        if 'paths' in d:
            for dict_path in d['paths']:
                try:
                    self._parse_path(dict_path, version, anchor_dir)
                except (KeyError, ValueError, TypeError) as e:
                    logging.error("Path can't be saved to the workspace: {:s}"
                                  "".format(str(e)))

        return self.id

    # -----------------------------------------------------------------------

    def _parse_ref(self, d: dict) -> sppasCatReference:
        """Fill in the ref of a sppasWJSON reader with the given dictionary.

        :param d: (dict)
        :return: (sppasCatReference)

        """
        if "id" not in d:
            raise KeyError("reference 'id' is missing of the dictionary to parse.")
        fr = sppasCatReference(d["id"])

        if 'type' in d:
            fr.set_type(d["type"])

        if 'attributes' in d:
            for att_dict in d["attributes"]:
                fr.append(self._parse_attribute(att_dict))

        # parse the state value
        s = d.get('state', States().UNUSED)
        if s > 0:
            fr.set_state(States().CHECKED)
        else:
            fr.set_state(States().UNUSED)

        # append subjoined dict "as it"
        fr.subjoined = d.get('subjoin', None)

        self.add(fr)
        return fr

    # -----------------------------------------------------------------------

    def _parse_path(self, d: dict, version: str, anchor_dir: str = "") -> FilePath:
        """Fill in the paths of a sppasWJSON reader with the given dictionary.

        :param d: (dict)
        :param version: (str) Indicate the version of the wjson
        :param anchor_dir: (str) Folder of the workspace file, the anchor
        of its relative paths.
        :return: (FilePath)

        """
        if 'id' not in d:
            raise KeyError("path 'id' is missing of the dictionary to parse.")

        path = d["id"]

        # Ensure we'll use the separator of the current system
        path = path.replace("/", os.sep)

        # check if the entry path exists
        if os.path.exists(path) is False:
            logging.debug("Absolute path {:s} does not exist.".format(path))
            # check if the relative path exists. "rel" was introduced in v2.0.
            # check if "rel" exists for compatibility with v1.0.
            if "rel" in d and len(anchor_dir) > 0:
                rel_path = d["rel"]
                rel_path = rel_path.replace("/", os.sep)
                rel_path = os.path.normpath(os.path.join(anchor_dir, rel_path))
                if os.path.exists(rel_path) is True:
                    logging.debug("Relative path {:s} exists.".format(rel_path))
                    path = rel_path
                else:
                    logging.debug("Relative path {:s} does not exist too.".format(rel_path))
        # in any case, create the corresponding object
        fp = FilePath(path)

        # parse its roots
        if 'roots' in d:
            for dict_root in d["roots"]:
                fr = self._parse_root(dict_root, fp.get_id(), version)
                fp.append(fr)

        # append subjoined
        fp.subjoined = d.get('subjoin', None)

        self.add(fp)
        return fp

    # -----------------------------------------------------------------------

    def _parse_root(self, d: dict, path: str, version: str) -> FileRoot:
        """Fill in the root of a sppasWJSON reader with the given dictionary.

        :param d: (dict)
        :param path: (str) path of the file used to create the whole path of the file
        as only the name of the file is kept in the wjson file
        :param version: (str) Indicate the version of the wjson
        :return: (FileRoot)

        """
        if "id" not in d:
            raise KeyError("root 'id' is missing of the dictionary to parse.")

        if version == "1.0":
            fr = FileRoot(d["id"])
        else:
            fr = FileRoot(path + os.sep + d["id"])

        if "files" in d:
            for dict_file in d["files"]:
                fr.append(self._parse_file(dict_file, path, version))

        for ref in d.get("refids", list()):
            all_refs = self.get_refs()
            refe = None
            for r in all_refs:
                if r.get_id() == ref:
                    refe = r
                    break
            if refe is None:
                # if the file is well-formed, this should never happen...
                refe = sppasCatReference(ref)
            fr.add_ref(refe)

        # append subjoined dict "as it"
        fr.subjoined = d.get('subjoin', None)

        return fr

    # -----------------------------------------------------------------------

    @staticmethod
    def _parse_file(d: dict, path: str, version: str) -> FileName:
        """Fill in the files of a sppasWJSON reader with the given dictionary.

        :param d: (dict)
        :param path: (str) path of the file used to create the whole path of the file
        as only the name of the file is kept in the wjson file
        :param version: (str) Indicate the version of the wjson
        :return: (FileName)

        """
        if 'id' not in d:
            raise KeyError("file 'id' is missing of the dictionary to parse.")

        if version == "1.0":
            fn = FileName(d["id"])
        else:
            fn = FileName(path + os.sep + d["id"])

        # parse the state value
        s = d.get('state', States().UNUSED)
        if s > 0:
            fn.set_state(States().CHECKED)
        else:
            fn.set_state(States().UNUSED)

        # append subjoined dict "as it"
        fn.subjoined = d.get('subjoin', None)

        return fn

    # -----------------------------------------------------------------------

    @staticmethod
    def _parse_attribute(d: dict) -> sppasRefAttribute:
        """Fill in the attribute of a sppasWJSON reader with the given dictionary.

        :param d: (dict)
        :return: (sppasRefAttribute)

        """
        if 'id' not in d:
            raise KeyError("attribute 'id' is missing of the dictionary to parse.")
        att = sppasRefAttribute(d['id'])

        att.set_value(d.get("value", None))
        att.set_description(d.get("descr", None))
        try:
            att.set_value_type(d.get("type", None))
        except AttributeTypeValueError as e:
            # The value is kept, but it is a text
            logging.warning(str(e))

        return att
