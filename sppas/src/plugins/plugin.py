#!/usr/bin/env python
"""
:filename: sppas.src.plugins.plugin.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Data structure of one plugin of SPPAS.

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
import json
import os
import platform
import re
import shlex
import sys

from sppas.core.config import sg
from sppas.core.config import sppasExecProcess
from sppas.core.coreutils import IOExtensionError
from sppas.src.structs import sppasOption

from .pluginsexc import PluginConfigFileError
from .pluginsexc import PluginOptionConfigFileError
from .pluginsexc import PluginSectionConfigFileError
from .pluginsexc import CommandExecError
from .pluginsexc import CommandSystemError
from .pluginsexc import OptionKeyError

# ----------------------------------------------------------------------------


class sppasPluginParam(object):
    """Class to represent the set of parameters of a plugin.

    The set of parameters of a plugin is made of a directory name, a
    configuration file name. The latter is a JSON file, from which all the
    information related to the plugin are extracted:

        - the plugin configuration: identifier, name, description and icon;
        - the commands for windows, macos and linux;
        - a set of options, each one containing at least an identifier,
          and optionally a type, a value and a description text.

    In a command, "$PY" is replaced by the Python interpreter, and
    "PLUGIN_PATH" by the folder of the plugin.

    """

    def __init__(self, directory: str, config_file: str):
        """Create a new sppasPluginParam instance.

        :param directory: (str) the directory where to find the plugin
        :param config_file: (str) the file name of the plugin configuration
        :raises: IOExtensionError: The configuration is not a JSON file
        :raises: PluginConfigFileError: The configuration file does not exist
        :raises: PluginSectionConfigFileError: The identifier, the commands or the options are missing
        :raises: PluginOptionConfigFileError: The identifier of an option is missing
        :raises: CommandSystemError: There is no command for the operating system
        :raises: CommandExecError: The command can't be executed

        """
        # The path where to find the plugin and its config
        self._directory = directory
        self._cfgfile = config_file

        # Declare members and initialize:

        # An identifier to represent this plugin
        self._key = None
        # The name of the plugin
        self._name = ""
        # The description of what the plugin does
        self._descr = ""
        # The icon of the plugin application
        self._icon = ""

        # The command to be executed and its options
        self._command = ""
        self._options = list()
        # OK... fill members from the given file
        self.parse()

    # ------------------------------------------------------------------------

    def reset(self) -> None:
        """Reset all members to their default value."""
        self._key = None
        self._name = ""
        self._descr = ""
        self._icon = ""

        self._command = ""
        self._options = list()

    # ------------------------------------------------------------------------

    def parse(self) -> None:
        """Parse the configuration file of the plugin.

        :raises: IOExtensionError: The configuration is not a JSON file
        :raises: PluginConfigFileError: The configuration file does not exist
        :raises: PluginSectionConfigFileError: The identifier, the commands or the options are missing
        :raises: PluginOptionConfigFileError: The identifier of an option is missing
        :raises: CommandSystemError: There is no command for the operating system
        :raises: CommandExecError: The command can't be executed

        """
        self.reset()
        filename = os.path.join(self._directory, self._cfgfile)
        if filename.endswith('json'):

            if os.path.exists(filename) is False:
                raise PluginConfigFileError

            # Read the whole file content
            with open(filename, "r", encoding=sg.__encoding__) as cfg:
                conf = json.load(cfg)
            for section in ("id", "commands", "options"):
                if section not in conf:
                    raise PluginSectionConfigFileError(section)

            self._key = conf['id']
            self._name = conf.get("name", "")
            self._descr = conf.get("descr", "")
            self._icon = conf.get("icon", "")

            # get the command
            command = self.__get_command(conf['commands'])
            command = self.__replace(command, "$PY", sys.executable)
            command = self.__replace(command, "PLUGIN_PATH", self._directory + os.sep)
            if sppasExecProcess().test_command(command) is False:
                raise CommandExecError(command)
            self._command = command

            for new_option in conf['options']:
                if "id" not in new_option:
                    raise PluginOptionConfigFileError("options", "id")
                opt = sppasOption(new_option['id'])
                opt.set_type(new_option.get('type', "str"))
                opt.set_value(str(new_option.get('value', "")))  # dangerous cast
                opt.set_text(new_option.get('text', ""))
                self._options.append(opt)

        else:
            raise IOExtensionError(filename)

    # ------------------------------------------------------------------------
    # Getters
    # ------------------------------------------------------------------------

    def get_directory(self) -> str:
        """Get the directory name of the plugin."""
        return self._directory

    # ------------------------------------------------------------------------

    def get_key(self) -> str | None:
        """Get the identifier of the plugin, or None after a reset."""
        return self._key

    def get_name(self) -> str:
        """Get the name of the plugin."""
        return self._name

    def get_descr(self) -> str:
        """Get the short description of the plugin."""
        return self._descr

    def get_icon(self) -> str:
        """Get the icon file name of the plugin."""
        return self._icon

    # ------------------------------------------------------------------------

    def get_command(self) -> str:
        """Get the appropriate command to execute the plugin."""
        return self._command

    # ------------------------------------------------------------------------

    def get_option_from_key(self, key: str) -> sppasOption:
        """Get an option from its key.

        :param key: (str) Identifier of an option
        :raises: OptionKeyError: No option has this key
        :return: (sppasOption)

        """
        for option in self._options:
            if option.get_key() == key:
                return option
        raise OptionKeyError(key)

    def get_options(self) -> list:
        """Get all the options.

        :return: (list of sppasOption)

        """
        return self._options

    def set_options(self, options_dict: list) -> None:
        """Fix the options.

        :param options_dict: (list of sppasOption)

        """
        self._options = options_dict

    # ------------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------------

    @staticmethod
    def __get_command(commands: dict) -> str:
        """Return the appropriate command from the available ones.

        :param commands: (dict) key=name of a system, value=its command
        :raises: CommandSystemError: There is no command for the operating system
        :return: (str)

        """
        _system = platform.system().lower()

        if ('windows' in _system or 'cygwin' in _system) and \
                'windows' in commands.keys():
            return commands['windows']

        if 'darwin' in _system and 'macos' in commands.keys():
            return commands['macos']

        if 'linux' in _system and 'linux' in commands.keys():
            return commands['linux']

        raise CommandSystemError(_system, commands.keys())

    # ------------------------------------------------------------------------

    @staticmethod
    def __replace(command: str, name: str, path: str) -> str:
        """Return the command in which a name is replaced by a path.

        The path is quoted, because it can have a space or any other special
        character; except if the name is already between quotes.

        :param command: (str) A command
        :param name: (str) The name to be replaced
        :param path: (str) The path of a file or of a folder
        :return: (str)

        """
        # With the parentheses, split() also returns the texts which are
        # between quotes: they have the odd indexes.
        parts = re.split(r"""("[^"]*"|'[^']*')""", command)
        for i in range(len(parts)):
            if i % 2 == 0:
                parts[i] = parts[i].replace(name, shlex.quote(path))
            else:
                parts[i] = parts[i].replace(name, path)

        return "".join(parts)
