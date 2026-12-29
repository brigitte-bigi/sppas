"""
:filename: sppas.ui.swapp.app_annotate.nodes.annotate_selection.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The annotations of one type, to be selected and configured, in the Annotate application.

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
import html

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from ...nodes import swappMessageParagraph
from ...nodes import swappPanelItem
from ...nodes import swappPanelsList
from ...services.options import swappOptionsDialog

from ..models.annotate_annotations import LANG_NONE

from .annotate_head import append_head

# ---------------------------------------------------------------------------

MSG_SELECT_TYPE = _("Select annotations of type {:s}")
MSG_CONFIGURE = _("Configure...")
MSG_DEVEL = _("Development")
MSG_DISABLED = _("Not installed on this machine.")
MSG_REQUIRED_FILES = _("Required files")
MSG_REQUIRED_ANNOTATION = _("Required annotation")
MSG_REQUIRED_ANNOTATIONS = _("Required annotations")
MSG_LANG_OF = _("Language of {:s}")

# What a person reads of each type of file an annotation reads.
MSG_FILETYPES = {"AUDIO": _("audio"),
                 "VIDEO": _("video"),
                 "IMAGE": _("image"),
                 "ANNOT": _("annotated file"),
                 "ANNOT_ANNOT": _("annotated file"),
                 "ANNOT_MEASURE": _("measure file")}

# ---------------------------------------------------------------------------


class swappAnnotationsPanel(TagNode):
    """The annotations of one type, and the button which comes back to the six steps.

    One item per annotation: what selects it, with its name, and what
    configures it; its references, or the gauge of its development when it
    has none; the choice of its language, when it has language resources;
    its description, then the files and the annotations it requires, or why
    it is not installed. The
    options of an annotation are in a dialog of their
    own: they need the width of the page, which a column of the list cannot
    give them. An annotation which can't be performed on that machine is
    shown, disabled: nothing of it can be set.

    """

    def __init__(self, parent: str, ann_type: str, annotations: list, selected: list, langs: dict,
                 disabled: list, reasons: dict, required: dict, filetypes: dict, configured: str,
                 options: TagNode | None):
        """Create the panel of the annotations of one type.

        :param parent: (str) Identifier of the node the panel is appended to
        :param ann_type: (str) The type of the annotations
        :param annotations: (list) What each step of the API answers, for the annotations of that type
        :param selected: (list of str) The keys of the selected annotations
        :param langs: (dict) The language chosen for each annotation, by its key
        :param disabled: (list of str) The keys of the annotations which can't be performed on that machine
        :param reasons: (dict) Why each one which can't be performed is not installed, by its key
        :param required: (dict) The names of the annotations each one requires, by its key
        :param filetypes: (dict) The types of file each one reads, by its key
        :param configured: (str) The key of the annotation which is configured, empty if none
        :param options: (TagNode) The container of the service of the options for that annotation, None if none

        """
        _title_id = "annotate_{:s}_h".format(ann_type.lower())
        super(swappAnnotationsPanel, self).__init__(parent, None, "section",
                                                    attributes={"id": "annotate_annotations_panel",
                                                                "class": "annotate-annotations",
                                                                "aria-labelledby": _title_id})
        append_head(self, _title_id, MSG_SELECT_TYPE.format(ann_type))

        _list = swappPanelsList(self.identifier, None)
        self.append_child(_list)
        for _annotation in annotations:
            _key = _annotation.get_key()
            swappAnnotationsPanel.__append_annotation(_list, _annotation, _key in selected, langs.get(_key, ""),
                                                      _key in disabled, reasons.get(_key, ""),
                                                      required.get(_key, list()), filetypes.get(_key, list()))

        # The window of the options of every annotation, which the service of
        # the options offers: the container stands in the one which is
        # configured.
        for _annotation in annotations:
            _options = None
            if _annotation.get_key() == configured:
                _options = options
            self.append_child(swappOptionsDialog(self.identifier, "annotate_options_" + _annotation.get_key(),
                                                 _annotation.get_name(), _options))

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __append_annotation(parent: TagNode, annotation, selected: bool, lang: str, disabled: bool,
                            reason: str, required: list, filetypes: list) -> None:
        """Append the item of one annotation.

        :param parent: (TagNode) The list of the annotations
        :param annotation: What the step of the API answers
        :param selected: (bool) The annotation is selected
        :param lang: (str) The language chosen for it, empty if none
        :param disabled: (bool) The annotation can't be performed on that machine
        :param reason: (str) Why it is not installed, empty if it is
        :param required: (list of str) The names of the annotations it requires
        :param filetypes: (list of str) The types of file it reads

        """
        _key = annotation.get_key()
        _name = annotation.get_name()
        _item = swappPanelItem(parent.identifier)
        parent.append_child(_item)

        # What selects it, with its name, and what configures it.
        _column = _item.append_column(25)
        _attributes = {"form": "annotate_form"}
        if disabled is True:
            _attributes["disabled"] = None
        _label = _item.append_name(_column, "annotate_ann_" + _key, _name, selected, _attributes)
        _label.set_attribute("id", "annotate_name_" + _key)
        _p = TagNode(_column.identifier, None, "p")
        _column.append_child(_p)
        _attributes = {"type": "submit", "form": "annotate_form", "name": "event_bake",
                       "value": "annotate_options_" + _key,
                       "class": "text-reveal-button", "data-icon": "parameters"}
        if disabled is True:
            _attributes["disabled"] = None
        _button = TagNode(_p.identifier, None, "button", attributes=_attributes)
        _p.append_child(_button)
        _button.append_child(HTMLNode(_button.identifier, None, "span", value=MSG_CONFIGURE))

        # Its references, or the gauge of its development when it has none.
        _column = _item.append_column(10)
        _references = annotation.get_reference_identifiers()
        if len(_references) > 0:
            for _reference in _references:
                _url = annotation.get_reference_url(_reference)
                # A document is told from a web page.
                _icon = "external-link"
                if _url.endswith("pdf") is True:
                    _icon = "file"
                # A published work is opened in a tab of its own: this page
                # stays where it is, and one comes back to it by closing that tab.
                _column.append_child(HTMLNode(_column.identifier, None, "a",
                                              attributes={"href": _url, "class": "icon-button",
                                                          "data-icon": _icon,
                                                          "aria-label": _url, "title": _url,
                                                          "target": "_blank", "rel": "noopener"}))
        else:
            _devel = min(100, max(0, annotation.get_devel()))
            _p = TagNode(_column.identifier, None, "p", attributes={"class": "annotate-ann-devel"})
            _column.append_child(_p)
            _p.append_child(HTMLNode(_p.identifier, None, "progress",
                                     attributes={"id": "annotate_devel_" + _key, "value": str(_devel),
                                                 "max": "100", "aria-label": MSG_DEVEL}))
            _p.append_child(HTMLNode(_p.identifier, None, "span", value="{:d}%".format(_devel)))

        # The choice of its language, when it has language resources.
        _column = _item.append_column(10)
        _languages = annotation.get_langlist()
        if len(_languages) > 0:
            _attributes = {"id": "annotate_lang_" + _key, "name": "annotate_lang_" + _key,
                           "form": "annotate_form", "aria-label": MSG_LANG_OF.format(_name)}
            if disabled is True:
                _attributes["disabled"] = None
            _select = TagNode(_column.identifier, None, "select", attributes=_attributes)
            _column.append_child(_select)
            _choices = list(_languages)
            _choices.append(LANG_NONE)
            _selected = lang
            if len(_selected) == 0:
                _selected = LANG_NONE
            for _lang in sorted(_choices):
                _attributes = {"value": _lang}
                if _lang == _selected:
                    _attributes["selected"] = None
                _select.append_child(HTMLNode(_select.identifier, None, "option", value=_lang,
                                              attributes=_attributes))

        # Its description, after the reason why it is disabled.
        _column = _item.append_column(45)
        _descr = html.escape(annotation.get_descr().strip())
        if disabled is True:
            _descr = MSG_DISABLED + " " + _descr
        _column.append_child(HTMLNode(_column.identifier, None, "p", value=_descr))

        # Why it is not installed is said where what it requires would be,
        # in the color of what is missing.
        if len(reason) > 0:
            _column.append_child(swappMessageParagraph(_column.identifier, None, html.escape(reason), missing=True))

        # What it requires is a precision given after its description: a
        # description list, one term and its description for the files it
        # reads, by the names a person reads of their types, each name once
        # since two types may be read under the same name; one for the
        # annotations it requires, by their names.
        _names = list()
        for _type in filetypes:
            _name = MSG_FILETYPES.get(_type, _type)
            if (_name in _names) is False:
                _names.append(_name)
        if len(_names) > 0 or len(required) > 0:
            _dl = TagNode(_column.identifier, None, "dl", attributes={"class": "annotate-ann-precision"})
            _column.append_child(_dl)
            if len(_names) > 0:
                _dl.append_child(HTMLNode(_dl.identifier, None, "dt", value=MSG_REQUIRED_FILES))
                _dl.append_child(HTMLNode(_dl.identifier, None, "dd", value=html.escape(", ".join(_names))))
            if len(required) > 0:
                _term = MSG_REQUIRED_ANNOTATION
                if len(required) > 1:
                    _term = MSG_REQUIRED_ANNOTATIONS
                _dl.append_child(HTMLNode(_dl.identifier, None, "dt", value=_term))
                _dl.append_child(HTMLNode(_dl.identifier, None, "dd", value=html.escape(", ".join(required))))
