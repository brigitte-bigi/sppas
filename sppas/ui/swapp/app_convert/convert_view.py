"""
:filename: sppas.ui.swapp.app_convert.convert_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The view of the Convert application.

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

from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import HTMLTree
from whakerpy.htmlmaker import TagNode

from sppas.core.config import sg
from sppas.ui import _

from ..swapp_base.swapp_view import swappBaseView
from ..swapp_core.swappsg import swapp_settings
from ..services.process import swappProcessManager
from ..services.process import swappProgressDialog

from .convert_record import swappConvertRecord
from sppas.ui.swapp.services.files.files_view import MSG_ADD_FILES

from .nodes.convert_destination import swappFormatsPanel
from .nodes.convert_destination import swappDestinationPanel
from .nodes.convert_compare import swappComparePanel
from .nodes.convert_options import swappGeneralPanel
from .nodes.convert_options import ID_FORM
from .nodes.convert_destination import ID_FORMATS
from .nodes.convert_results import swappResultsPanel

# ---------------------------------------------------------------------------

ID_SECTION = "convert_section"
ID_DESTINATION_SECTION = "convert_destination_section"

MSG_HEADER = f"SPPAS {sg.__release__} » " + _("Convert")
MSG_TITLE = _("Conversion options")
MSG_DESTINATION_TITLE = _("Destination format")
MSG_PROGRESS = _("Conversion")
MSG_INTRO = _("Convert writes annotated files into another format. Choose the destination "
              "format, add the files to convert, then convert. What the chosen format does not "
              "support is said beside the list of formats.")
MSG_MISSING = {"batch": _("No file is checked to be converted.")}
MSG_STOPPED = _("The conversion stopped before its last file.")

# The script of the page, filled in with the folder of the scripts
# and the identifier of the section of the conversion.
BODY_SCRIPT = """
        import {{ ConvertManager }} from '/{js}sppas.js';
        import SwappFiles from '/{js}swapp_files.js';

        // The two managers drive the section of the conversion and the
        // container of the provision of files: they are started when the
        // page shows them, and not while it shows the help.
        if (document.getElementById('{section}') !== null) {{
            const swappFiles = new SwappFiles();
            swappFiles.handleSwappFilesOnLoad();
            const convertManager = new ConvertManager(swappFiles);
            convertManager.handleConvertManagerOnLoad();
        }}
"""

# ---------------------------------------------------------------------------


class swappConvertView(swappBaseView):
    """View class responsible for populating the page of Convert.

    It builds the panel of the conversion, made of its five panels, from
    a record. It decides nothing: what it shows was decided before it was
    called.

    """

    def __init__(self, tree: HTMLTree, form_id: str):
        """Initialize and populate the Convert view structure.

        :param tree: (HTMLTree) An existing HTML tree to populate
        :param form_id: (str) Identifier of the form which carries the record of the app
        :raises: TypeError: tree is not an instance of HTMLTree

        """
        if isinstance(tree, HTMLTree) is False:
            raise TypeError("swappConvertView: tree must be an instance of HTMLTree. "
                            "Got {} instead.".format(type(tree)))
        self.__section = None
        self.__destination = None
        self.__progress = None
        self.__info = ""
        # Set before the base view populates the nav with it.
        self.__form_id = form_id
        super(swappConvertView, self).__init__(tree, MSG_HEADER)

    # -----------------------------------------------------------------------

    def get_info(self) -> str:
        """Return what was said in the dialog of information, empty if nothing (str)."""
        return self.__info

    # -----------------------------------------------------------------------

    def get_section(self) -> TagNode:
        """Return the panel of the conversion, as it was last built.

        :return: (TagNode) None before it was built

        """
        return self.__section

    # -----------------------------------------------------------------------

    def get_destination(self) -> TagNode:
        """Return the panel of the destination format, as it was last built.

        :return: (TagNode) None before it was built

        """
        return self.__destination

    # -----------------------------------------------------------------------

    def get_progress(self) -> swappProgressDialog:
        """Return the dialog of the progress of the conversion, as it was last built.

        :return: (swappProgressDialog) None when no conversion goes

        """
        return self.__progress

    # -----------------------------------------------------------------------
    # Populate the tree
    # -----------------------------------------------------------------------

    def _populate_body_header(self):
        """Override. Populate the header area of the page."""
        self.append_responsive_menu_button(self._htree.body_header)

    # -----------------------------------------------------------------------

    def _form_id(self) -> str:
        """Override. Return the identifier of the form which carries the record of the app."""
        return self.__form_id

    # -----------------------------------------------------------------------

    def _populate_head_css(self, *args, **kwargs):
        """Override. Add the sheets of the table which compares the formats, and the one of Convert."""
        super()._populate_head_css(*args, **kwargs)
        self._htree.head.link("stylesheet", swapp_settings.wexa_statics + "css/extras/sortatable.css",
                              link_type="text/css")
        self._htree.head.link("stylesheet", swapp_settings.wexa_statics + "css/toggleselect.css",
                              link_type="text/css")
        self._htree.head.link("stylesheet", swapp_settings.css + "app_convert.css", link_type="text/css")

    # -----------------------------------------------------------------------

    def populate_body_script(self):
        """Override. Populate the script body section."""
        self._htree.body_script.add_attribute("type", "module")
        self._htree.body_script.set_value(BODY_SCRIPT.format(js=swapp_settings.js, section=ID_SECTION))

    # -----------------------------------------------------------------------
    # Update the tree -- for baking the page
    # -----------------------------------------------------------------------

    def populate_introduction(self) -> None:
        """Append to the main content what the page is for, and in which order."""
        self._htree.body_main.append_child(HTMLNode(self._htree.body_main.identifier, None, "p", value=MSG_INTRO))

    # -----------------------------------------------------------------------

    def populate_files_title(self) -> None:
        """Append the title of the files the page is given.

        The service of the files builds a container and names it; what the
        title says, and at which level it stands, belongs to the page which
        places that container.

        """
        self._htree.body_main.append_child(
            HTMLNode(self._htree.body_main.identifier, None, "h2", value=MSG_ADD_FILES))

    # -----------------------------------------------------------------------

    def populate_conversion(self) -> None:
        """Append the panel of the conversion, as it was last built.

        The files are given between the destination format and the
        conversion: the page which places their container appends this panel
        after it.

        """
        self._htree.body_main.append_child(self.__section)

    # -----------------------------------------------------------------------

    def populate_progress(self) -> None:
        """Append the dialog of the progress, at the end of the main content, while a conversion goes."""
        if self.__progress is not None:
            self._htree.body_main.append_child(self.__progress)

    # -----------------------------------------------------------------------

    def populate_tree_content(self, record: swappConvertRecord) -> None:
        """Append the panel of the destination format, and build the one of the conversion.

        The panel of the conversion is appended by populate_conversion().

        :param record: (swappConvertRecord) What is to be shown
        :raises: TypeError: The given record is not a swappConvertRecord

        """
        if isinstance(record, swappConvertRecord) is False:
            raise TypeError("swappConvertView: record must be an instance of swappConvertRecord. "
                            "Got {} instead.".format(type(record)))

        self.append_alert_dialogs(self._htree.body_main)

        _shown = record.to_be_shown
        if _shown.get("stopped", False) is True:
            _dialog = self._htree.body_main.get_child("error_dialog")
            _dialog.append_child(HTMLNode(_dialog.identifier, None, "p", value=MSG_STOPPED))

        _conversion = record.conversion
        _destination = TagNode(self._htree.body_main.identifier, ID_DESTINATION_SECTION, "section",
                               attributes={"id": ID_DESTINATION_SECTION, "class": "panel"})
        self._htree.body_main.append_child(_destination)
        _destination.append_child(HTMLNode(_destination.identifier, None, "h2", value=MSG_DESTINATION_TITLE,
                                           attributes={"id": ID_FORMATS}))

        _destination.append_child(swappComparePanel(_destination.identifier, _shown.get("formats", list())))

        _flex = TagNode(_destination.identifier, None, "div", attributes={"class": "flex-panel"})
        _destination.append_child(_flex)
        _flex.append_child(swappFormatsPanel(_flex.identifier, _shown.get("formats", list()),
                                             _conversion.destination))
        _flex.append_child(swappDestinationPanel(_flex.identifier, _shown.get("formats", list()),
                                                 _conversion.destination))

        _section = TagNode(self._htree.body_main.identifier, ID_SECTION, "section",
                           attributes={"id": ID_SECTION, "class": "panel"})
        _section.append_child(HTMLNode(_section.identifier, None, "h2", value=MSG_TITLE))

        _section.append_child(swappGeneralPanel(_section.identifier, _conversion.override, _conversion.heuristic))

        # While the conversion runs, the page follows it: the dialog of its
        # progress, and the name of the report the results are read in, which
        # the form transmits.
        self.__progress = None
        if _shown.get("converting", False) is True:
            _manager = swappProcessManager(self._htree.body_main.identifier, ID_FORM)
            self.__progress = _manager.container(_shown["process"], MSG_PROGRESS)
            _section.append_child(EmptyNode(_section.identifier, None, "input",
                                            attributes={"type": "hidden", "form": ID_FORM,
                                                        "name": "convert_report", "value": record.report}))

        if "results" in _shown:
            _section.append_child(swappResultsPanel(_section.identifier, _shown["results"],
                                                    _shown.get("addresses", dict()),
                                                    _shown.get("archive", "")))

        self.__info = ""
        if record.task == "convert" or _shown.get("ready", False) is True:
            self.__say_what_is_missing(_shown.get("missing", list()))

        self.__section = _section
        self.__destination = _destination

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __say_what_is_missing(self, missing: list) -> None:
        """Say in the dialog of information what is missing for the conversion to run.

        :param missing: (list of str) What is missing, empty when nothing is

        """
        if len(missing) == 0:
            return

        _dialog = self._htree.body_main.get_child("info_dialog")
        _said = list()
        for _missing in missing:
            _dialog.append_child(HTMLNode(_dialog.identifier, None, "p", value=MSG_MISSING[_missing]))
            _said.append(MSG_MISSING[_missing])
        self.__info = " ".join(_said)

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    section = property(get_section, None)
    destination = property(get_destination, None)
    progress = property(get_progress, None)
    info = property(get_info, None)
