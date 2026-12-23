"""
:filename: sppas.ui.swapp.services.filters.filters_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form of the filters.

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

from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.core.coreutils import sppasTypeError
from sppas.ui import _

from .filters_choices import BOOLEAN
from .filters_choices import DURATION
from .filters_choices import FLOAT
from .filters_choices import INTEGER
from .filters_choices import LENGTH
from .filters_choices import LOC_FLOAT
from .filters_choices import LOC_INTEGER
from .filters_choices import MAX_DELAY
from .filters_choices import NB_LABELS
from .filters_choices import OVERLAP_MIN
from .filters_choices import PERCENT
from .filters_choices import TEXT
from .filters_choices import swappFilterChoices
from .filters_record import APPLY_ALL
from .filters_record import APPLY_ANY
from .filters_record import FIELD_ANNOT_FORMAT
from .filters_record import FIELD_CASE
from .filters_record import FIELD_CHOSEN
from .filters_record import FIELD_COMPARISON
from .filters_record import FIELD_FIT
from .filters_record import FIELD_NEGATED
from .filters_record import FIELD_PROPERTY
from .filters_record import FIELD_SELECTED
from .filters_record import FIELD_TIERNAME
from .filters_record import FIELD_VALUE
from .filters_record import NEGATED_PREFIX
from .filters_record import TASK_ADD
from .filters_record import TASK_APPLY
from .filters_record import TASK_CANCEL
from .filters_record import TASK_REMOVE
from .filters_record import swappFiltersRecord
from .filters_setting import SYSTEM_SINGLE
from .filters_tier import swappFilterTier

# ---------------------------------------------------------------------------

ID_CONTAINER = "filters_container"
ID_TITLE = "filters_title"
ID_FORM = "filters_form"
ID_RELATIONS = "filters_relations"
ID_DIALOG = "filters_dialog_{:s}"

# The attribute of the node which gets the focus once the form is in the page.
FOCUS_ATTRIBUTE = "data-focus"

MSG_SINGLE = _("Single filter")
MSG_RELATION = _("Relation filter")
MSG_HOW_TO = _("Add filters to the table, then apply them to create the filtered tier.")
MSG_TIERNAME = _("Name of the filtered tier:")
MSG_ANNOT_FORMAT = _("Replace the tag by the name of the filter")
MSG_FIT = _("Keep only the intersection of X intervals with Y ones, i.e. fit the tiers.")
MSG_APPLY_ALL = _("Apply - AND")
MSG_APPLY_ANY = _("Apply - OR")
MSG_OKAY = _("Okay")
MSG_CANCEL = _("Cancel")
MSG_REMOVE = _("Remove")

MSG_FILTER_NAME = _("filter name")
MSG_FUNCTION = _("function")
MSG_VALUE = _("value")
MSG_NEGATE = _("Negate the comparison")
MSG_CASE = _("Case sensitive")
MSG_TRUE = _("True")
MSG_FALSE = _("False")
MSG_THIS_VALUE = _("this value:")

MSG_X_AND_Y = _("X is an annotation of the tier to filter, and Y is an annotation of the tier to compare with.")
MSG_NAME = _("Name")
MSG_DESCRIPTION = _("Description")
MSG_NON_EFFICIENT = _("Non efficient")
MSG_OPTION = _("Option")
MSG_MAX_DELAY = _("Max delay in seconds:")
MSG_OVERLAP_MIN = _("Min overlap:")
MSG_UNIT = _("Unit of the overlap:")
MSG_SECONDS = _("in seconds")
MSG_PERCENT = _("as a percentage of the duration of X")
MSG_LENGTH = _("Duration of X, compared to the one of Y:")

MSG_LOC = _("The localization is:")

# What the placeholder of the texts to find shows.
PATTERNS_EXAMPLE = "tag1, tag2, ..."

# The button of each filter: its text, and its icon.
BUTTONS = {
    "tag": (_("Label tags"), "text"),
    "loc": (_("Location"), "target"),
    "dur": (_("Duration"), "clock"),
    "nlab": (_("Nb labels"), "tag")
}

# The title of the dialog of each filter.
TITLES = {
    "tag": _("Filter on tags of annotations"),
    "loc": _("Filter on localization of annotations"),
    "dur": _("Filter on duration of annotations"),
    "nlab": _("Filter on number of labels of annotations")
}

# What introduces the fields of each property.
GROUPS = {
    TEXT: _("Patterns to find, separated by commas:"),
    INTEGER: _("Integer value of the tag is:"),
    FLOAT: _("Float value of the tag is:"),
    BOOLEAN: _("Boolean value of the tag is:"),
    LOC_FLOAT: MSG_LOC,
    LOC_INTEGER: MSG_LOC,
    DURATION: _("The duration is:"),
    NB_LABELS: _("The number of labels is:")
}

# What X and Y are in each column of drawings of the time relations.
DRAWING_COLUMNS = (
    _("X: Interval, Y: Interval"),
    _("X: Interval, Y: Point"),
    _("X: Point, Y: Interval"),
    _("X: Point, Y: Point")
)

# The comparisons of a text, when they are negated.
NEGATED_COMPARISONS = {
    "exact": _("not exact"),
    "contains": _("not contains"),
    "starts_with": _("not starts with"),
    "ends_with": _("not ends with"),
    "regexp": _("not match (regexp)")
}

# What the arrow keys add to the value of the field of a number.
STEP_INTEGER = "1"
STEP_NUMBER = "0.01"

# ---------------------------------------------------------------------------


class swappFiltersView:
    """Build the form of one of the two filter systems.

    It is filled in with what is set and with what the user gave. Nothing is
    decided here.

    """

    def __init__(self, parent: str | None = None):
        """Create the container, with nothing in it.

        :param parent: (str) Identifier of the node an app appends it to

        """
        self.__choices = swappFilterChoices()
        self.__node = TagNode(parent, ID_CONTAINER, "section",
                              attributes={"id": ID_CONTAINER, "aria-labelledby": ID_TITLE})

    # -----------------------------------------------------------------------

    def get_node(self) -> TagNode:
        """Return the container, to be appended by an app.

        :return: (TagNode)

        """
        return self.__node

    # -----------------------------------------------------------------------

    def populate_tree_content(self, record: swappFiltersRecord, with_points: bool = False) -> None:
        """Build the form of the filter system of the record.

        :param record: (swappFiltersRecord) What is to be shown
        :param with_points: (bool) A tier has points: the intersection can't be asked for
        :raises: sppasTypeError: The given record is not a swappFiltersRecord

        """
        if isinstance(record, swappFiltersRecord) is False:
            raise sppasTypeError(record, "swappFiltersRecord")

        self.__node.clear_children()
        _single = record.setting.system == SYSTEM_SINGLE
        _title = MSG_RELATION
        if _single is True:
            _title = MSG_SINGLE
        self.__node.append_child(HTMLNode(self.__node.identifier, None, "h2", value=_title,
                                          attributes={"id": ID_TITLE}))
        if _single is True:
            self.__node.append_child(HTMLNode(self.__node.identifier, None, "p", value=MSG_HOW_TO))

        # The values are verified by the server only: it says which one can't
        # be used, and why.
        _form = TagNode(self.__node.identifier, ID_FORM, "form",
                        attributes={"id": ID_FORM, "method": "post", "novalidate": None})
        self.__node.append_child(_form)
        _carried = record.serialize()
        for _name in _carried:
            _form.append_child(EmptyNode(_form.identifier, None, "input",
                                         attributes={"type": "hidden", "name": _name,
                                                     "value": html.escape(_carried[_name], quote=True)}))

        if _single is True:
            swappFiltersView.__append_toolbar(_form)
            swappFiltersView.__append_criteria(_form, record)
            self.__append_end(_form, record, with_points)
            for _filter, _properties in self.__choices.get_filters().items():
                self.__append_dialog(record, _filter, _properties)
        else:
            self.__append_relations(_form, record)
            self.__append_end(_form, record, with_points)

    # -----------------------------------------------------------------------
    # The form of the criteria
    # -----------------------------------------------------------------------

    @staticmethod
    def __append_toolbar(form: TagNode) -> None:
        """Append the buttons which open the dialogs, and the one which removes."""
        _p = TagNode(form.identifier, None, "p")
        form.append_child(_p)
        for _filter in BUTTONS:
            _text, _icon = BUTTONS[_filter]
            _p.append_child(HTMLNode(_p.identifier, None, "button", value=_text,
                                     attributes={"type": "button", "class": "action-button", "data-icon": _icon,
                                                 "aria-haspopup": "dialog",
                                                 "aria-controls": ID_DIALOG.format(_filter)}))
        swappFiltersView.__append_button(_p, TASK_REMOVE, "", MSG_REMOVE, "remove")

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_criteria(form: TagNode, record: swappFiltersRecord) -> None:
        """Append the table of the criteria which are set, one of them can be selected.

        It gets the focus when a criterion was added or removed: what is set
        is then read by a screen reader.

        """
        _attributes = {"aria-labelledby": ID_TITLE, "tabindex": "-1"}
        if record.task in (TASK_ADD, TASK_REMOVE) and len(record.said) == 0:
            _attributes[FOCUS_ATTRIBUTE] = "true"
        _body = swappFiltersView.__append_table(form, (MSG_FILTER_NAME, MSG_FUNCTION, MSG_VALUE), _attributes)

        for _rank, _criterion in enumerate(record.setting.get_criteria()):
            _filter, _function, _values = swappFilterTier.criterion_of(_criterion)
            _field = FIELD_SELECTED + "_" + str(_rank)
            _tr = TagNode(_body.identifier, None, "tr")
            _body.append_child(_tr)

            # The row is named by all its cells: several criteria can have
            # the same filter name.
            _named = (_field + "_label", _field + "_function", _field + "_value")
            _th = TagNode(_tr.identifier, None, "th", attributes={"scope": "row"})
            _tr.append_child(_th)
            _th.append_child(EmptyNode(_th.identifier, None, "input",
                                       attributes={"type": "radio", "id": _field, "name": FIELD_SELECTED,
                                                   "value": str(_rank), "aria-labelledby": " ".join(_named)}))
            swappFiltersView.__append_label(_th, _field, _filter)
            _tr.append_child(HTMLNode(_tr.identifier, None, "td", value=_function, attributes={"id": _named[1]}))
            _tr.append_child(HTMLNode(_tr.identifier, None, "td", value=html.escape(" ".join(_values), quote=False),
                                      attributes={"id": _named[2]}))

    # -----------------------------------------------------------------------

    def __append_dialog(self, record: swappFiltersRecord, name: str, properties: tuple) -> None:
        """Append the dialog in which a criterion is set.

        It has its own form. When a filter can be set on several properties,
        the user chooses one, and the fields of the other ones are hidden.

        :param record: (swappFiltersRecord)
        :param name: (str) The filter
        :param properties: (tuple of str) The properties it can be set on

        """
        _identifier = ID_DIALOG.format(name)
        _dialog = TagNode(self.__node.identifier, _identifier, "dialog",
                          attributes={"id": _identifier, "aria-labelledby": _identifier + "_title"})
        self.__node.append_child(_dialog)
        _dialog.append_child(HTMLNode(_dialog.identifier, None, "h2", value=TITLES[name],
                                      attributes={"id": _identifier + "_title"}))
        _form = TagNode(_dialog.identifier, None, "form", attributes={"method": "post", "novalidate": None})
        _dialog.append_child(_form)

        # The property whose value was refused, or the first one.
        _shown = properties[0]
        if record.get_property_given() in record.said and record.get_property_given() in properties:
            _shown = record.get_property_given()
        if len(properties) > 1:
            self.__append_properties(_form, TITLES[name], properties, _shown)
        else:
            _form.append_child(EmptyNode(_form.identifier, None, "input",
                                         attributes={"type": "hidden", "name": FIELD_PROPERTY, "value": _shown}))
        for _property in properties:
            self.__append_group(_form, record, _property, _property == _shown)

        # This button has no name: it closes the dialog, and sends nothing.
        _form.append_child(HTMLNode(_form.identifier, None, "button", value=MSG_CANCEL,
                                    attributes={"type": "button", "class": "action-button", "data-icon": "cancel"}))
        _form.append_child(HTMLNode(_form.identifier, None, "button", value=MSG_OKAY,
                                    attributes={"type": "submit", "class": "action-button", "data-icon": "valid",
                                                "name": TASK_ADD, "value": name}))

    # -----------------------------------------------------------------------

    def __append_properties(self, form: TagNode, title: str, properties: tuple, shown: str) -> None:
        """Append the choice of the property a criterion is about."""
        _group = TagNode(form.identifier, None, "section",
                         attributes={"class": "toggle-group", "role": "radiogroup", "aria-label": title})
        form.append_child(_group)
        _names = self.__choices.get_properties()
        for _property in properties:
            _field = FIELD_PROPERTY + "_" + _property
            _label = TagNode(_group.identifier, None, "label",
                             attributes={"class": "menuitem", "for": _field, "id": _field + "_label"})
            _group.append_child(_label)
            _attributes = {"type": "radio", "id": _field, "name": FIELD_PROPERTY, "value": _property}
            if _property == shown:
                _attributes["checked"] = None
            _label.append_child(EmptyNode(_label.identifier, None, "input", attributes=_attributes))
            _label.append_child(HTMLNode(_label.identifier, None, "span", value=_names[_property]))

    # -----------------------------------------------------------------------

    def __append_group(self, form: TagNode, record: swappFiltersRecord, name: str, shown: bool) -> None:
        """Append the fields of a criterion on a property.

        :param form: (TagNode)
        :param record: (swappFiltersRecord)
        :param name: (str) The property
        :param shown: (bool) False to hide these fields

        """
        _group = TagNode(form.identifier, None, "fieldset", attributes={"data-property": name})
        if shown is False:
            _group.set_attribute("hidden", None)
        form.append_child(_group)

        # What the user gave, or the starting values.
        _comparison, _value = self.__choices.get_starting_criterion(name)
        _is_given = swappFiltersRecord.field_of(name, FIELD_COMPARISON) in record.given
        if _is_given is True:
            _comparison = record.given[swappFiltersRecord.field_of(name, FIELD_COMPARISON)]
            _value = record.given.get(swappFiltersRecord.field_of(name, FIELD_VALUE), "")

        if name == TEXT:
            _group.set_attribute("aria-label", self.__choices.get_properties()[name])
            self.__append_value(_group, record, name, GROUPS[name], _value)
            self.__append_text_comparisons(_group, _comparison)
            _field = swappFiltersRecord.field_of(name, FIELD_CASE)
            swappFiltersView.__append_box(_group, _field, MSG_CASE, _is_given is False or _field in record.given)
            return

        _group.append_child(HTMLNode(_group.identifier, None, "legend", value=GROUPS[name]))
        if name == BOOLEAN:
            _group.append_child(EmptyNode(_group.identifier, None, "input",
                                          attributes={"type": "hidden", "value": _comparison,
                                                      "name": swappFiltersRecord.field_of(name, FIELD_COMPARISON)}))
            swappFiltersView.__append_radios(_group, swappFiltersRecord.field_of(name, FIELD_VALUE),
                                             {"False": MSG_FALSE, "True": MSG_TRUE}, _value)
        else:
            swappFiltersView.__append_radios(_group, swappFiltersRecord.field_of(name, FIELD_COMPARISON),
                                             self.__choices.get_comparisons(name), _comparison)
            self.__append_value(_group, record, name, MSG_THIS_VALUE, _value)

        if self.__choices.can_be_negated(name) is True:
            _field = swappFiltersRecord.field_of(name, FIELD_NEGATED)
            swappFiltersView.__append_box(_group, _field, MSG_NEGATE, _field in record.given)

    # -----------------------------------------------------------------------

    def __append_text_comparisons(self, group: TagNode, chosen: str) -> None:
        """Append the comparisons of a text in a column, and the negated ones in another."""
        _comparisons = self.__choices.get_comparisons(TEXT)
        _negated = dict()
        for _comparison in _comparisons:
            _negated[NEGATED_PREFIX + _comparison] = NEGATED_COMPARISONS[_comparison]

        _panel = TagNode(group.identifier, None, "div", attributes={"class": "flex-panel"})
        group.append_child(_panel)
        for _choices in (_comparisons, _negated):
            _column = TagNode(_panel.identifier, None, "div", attributes={"class": "flex-item width_50"})
            _panel.append_child(_column)
            swappFiltersView.__append_radios(_column, swappFiltersRecord.field_of(TEXT, FIELD_COMPARISON),
                                             _choices, chosen)

    # -----------------------------------------------------------------------

    def __append_value(self, group: TagNode, record: swappFiltersRecord, name: str, label: str, value: str) -> None:
        """Append the field of the value of a criterion, and why it can't be used."""
        _p = TagNode(group.identifier, None, "p")
        group.append_child(_p)
        _field = swappFiltersRecord.field_of(name, FIELD_VALUE)
        swappFiltersView.__append_label(_p, _field, label)

        _attributes = {"type": "text", "value": html.escape(value, quote=True)}
        if name == TEXT:
            _attributes["placeholder"] = PATTERNS_EXAMPLE
            _attributes["autofocus"] = None
        else:
            _attributes["type"] = "number"
            _attributes["step"] = STEP_NUMBER
            if name in (INTEGER, LOC_INTEGER, NB_LABELS):
                _attributes["step"] = STEP_INTEGER
            if name not in (INTEGER, FLOAT):
                _attributes["min"] = "0"
        swappFiltersView.__append_input(_p, _field, _attributes, record.said.get(name, ""))

    # -----------------------------------------------------------------------
    # The form of the time relations
    # -----------------------------------------------------------------------

    def __append_relations(self, form: TagNode, record: swappFiltersRecord) -> None:
        """Append the table of the time relations: name, options, description, drawings.

        It is wider than the page: it is in a panel which scrolls, and which
        is reached with the keyboard.

        """
        form.append_child(HTMLNode(form.identifier, None, "p", value=MSG_X_AND_Y))
        _panel = TagNode(form.identifier, None, "div",
                         attributes={"class": "scrolled-panel", "role": "group", "tabindex": "0",
                                     "aria-labelledby": ID_TITLE})
        form.append_child(_panel)
        _body = swappFiltersView.__append_table(_panel, (MSG_NAME, MSG_OPTION, MSG_DESCRIPTION) + DRAWING_COLUMNS,
                                                {"id": ID_RELATIONS, "aria-labelledby": ID_TITLE})
        _relations = self.__choices.get_relations()
        for _name in _relations:
            self.__append_relation(_body, record, _name, _relations[_name].capitalize())

    # -----------------------------------------------------------------------

    def __append_relation(self, body: TagNode, record: swappFiltersRecord, name: str, text: str) -> None:
        """Append the row of a time relation.

        :param body: (TagNode) The body of the table
        :param record: (swappFiltersRecord)
        :param name: (str) The relation
        :param text: (str) Its name in words

        """
        _field = swappFiltersRecord.field_of(name, FIELD_CHOSEN)
        _described = _field + "_description"
        _tr = TagNode(body.identifier, None, "tr")
        body.append_child(_tr)

        # The relations are read in the fields if they were sent, and in what
        # is set otherwise.
        if FIELD_TIERNAME in record.given:
            _chosen = _field in record.given
        else:
            _chosen = name in [_relation.name for _relation in record.setting.get_relations()]
        _th = TagNode(_tr.identifier, None, "th", attributes={"scope": "row"})
        _tr.append_child(_th)
        swappFiltersView.__append_switch(_th, _field, text, _chosen, _described)

        _td = TagNode(_tr.identifier, None, "td", attributes={"class": "filters-texts"})
        _tr.append_child(_td)
        _options = self.__choices.get_options(name)
        if len(_options) > 0:
            _group = TagNode(_td.identifier, None, "div",
                             attributes={"role": "group", "aria-labelledby": _field + "_label"})
            _td.append_child(_group)
            self.__append_options(_group, record, name, _options)

        _words = self.__choices.get_description(name)
        _tr.append_child(HTMLNode(_tr.identifier, None, "td", value=_words,
                                  attributes={"id": _described, "class": "filters-texts"}))
        for _drawing in self.__choices.get_drawings(name):
            if len(_drawing) == 0:
                _tr.append_child(HTMLNode(_tr.identifier, None, "td", value=MSG_NON_EFFICIENT))
                continue
            _td = TagNode(_tr.identifier, None, "td")
            _tr.append_child(_td)
            _td.append_child(HTMLNode(_td.identifier, None, "pre", value=_drawing,
                                      attributes={"role": "img", "aria-label": _words}))

    # -----------------------------------------------------------------------

    def __append_options(self, group: TagNode, record: swappFiltersRecord, name: str, options: dict) -> None:
        """Append the fields of the options of a time relation.

        :param group: (TagNode)
        :param record: (swappFiltersRecord)
        :param name: (str) The relation
        :param options: (dict) Its options, with their starting values

        """
        _values = dict(options)
        for _relation in record.setting.get_relations():
            if _relation.name == name:
                _values = _relation.get_options()

        _said = record.said.get(name, "")
        for _option, _label in ((MAX_DELAY, MSG_MAX_DELAY), (OVERLAP_MIN, MSG_OVERLAP_MIN)):
            if _option in options:
                _p = TagNode(group.identifier, None, "p")
                group.append_child(_p)
                _field = swappFiltersRecord.field_of(name, _option)
                _value = html.escape(record.given.get(_field, str(_values[_option])), quote=True)
                swappFiltersView.__append_label(_p, _field, _label)
                swappFiltersView.__append_input(_p, _field, {"type": "number", "min": "0", "step": STEP_NUMBER,
                                                             "value": _value}, _said)

        if PERCENT in options:
            _p = TagNode(group.identifier, None, "p")
            group.append_child(_p)
            _field = swappFiltersRecord.field_of(name, PERCENT)
            swappFiltersView.__append_label(_p, _field, MSG_UNIT)
            swappFiltersView.__append_select(_p, _field, {"False": MSG_SECONDS, "True": MSG_PERCENT},
                                             record.given.get(_field, str(_values[PERCENT])))

        _p = TagNode(group.identifier, None, "p")
        group.append_child(_p)
        _field = swappFiltersRecord.field_of(name, LENGTH)
        swappFiltersView.__append_label(_p, _field, MSG_LENGTH)
        swappFiltersView.__append_select(_p, _field, self.__choices.get_lengths(),
                                         record.given.get(_field, str(_values[LENGTH])))

    # -----------------------------------------------------------------------
    # The end of both forms
    # -----------------------------------------------------------------------

    def __append_end(self, form: TagNode, record: swappFiltersRecord, with_points: bool) -> None:
        """Append how the tier is filtered, and what applies or cancels."""
        _p = TagNode(form.identifier, None, "p")
        form.append_child(_p)
        swappFiltersView.__append_label(_p, FIELD_TIERNAME, MSG_TIERNAME)
        swappFiltersView.__append_input(_p, FIELD_TIERNAME,
                                        {"type": "text", "value": html.escape(record.setting.tiername, quote=True)})
        swappFiltersView.__append_box(form, FIELD_ANNOT_FORMAT, MSG_ANNOT_FORMAT, record.setting.annot_format)

        if record.setting.system == SYSTEM_SINGLE:
            swappFiltersView.__append_button(form, TASK_CANCEL, "", MSG_CANCEL, "cancel")
            swappFiltersView.__append_button(form, TASK_APPLY, APPLY_ANY, MSG_APPLY_ANY, "checked")
            swappFiltersView.__append_button(form, TASK_APPLY, APPLY_ALL, MSG_APPLY_ALL, "valid")
        else:
            swappFiltersView.__append_box(form, FIELD_FIT, MSG_FIT, record.setting.fit, with_points)
            swappFiltersView.__append_button(form, TASK_CANCEL, "", MSG_CANCEL, "cancel")
            swappFiltersView.__append_button(form, TASK_APPLY, "", MSG_OKAY, "valid")

    # -----------------------------------------------------------------------
    # The fields
    # -----------------------------------------------------------------------

    @staticmethod
    def __append_label(parent: TagNode, field: str, text: str) -> None:
        """Append the label of a field."""
        parent.append_child(HTMLNode(parent.identifier, None, "label", value=text,
                                     attributes={"for": field, "id": field + "_label"}))

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_input(parent: TagNode, field: str, attributes: dict, said: str = "") -> None:
        """Append a field to fill in, and why its value can't be used, if so.

        :param parent: (TagNode)
        :param field: (str) The name of the field, and its identifier
        :param attributes: (dict) What suits the kind of the field
        :param said: (str) Why its value can't be used, empty if it can

        """
        _attributes = {"id": field, "name": field}
        _attributes.update(attributes)
        if len(said) > 0:
            _attributes["aria-invalid"] = "true"
            _attributes["aria-describedby"] = field + "_said"
            _attributes[FOCUS_ATTRIBUTE] = "true"
        parent.append_child(EmptyNode(parent.identifier, None, "input", attributes=_attributes))
        if len(said) > 0:
            parent.append_child(HTMLNode(parent.identifier, None, "strong", value=said,
                                         attributes={"id": field + "_said"}))

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_box(parent: TagNode, field: str, text: str, checked: bool, disabled: bool = False) -> None:
        """Append a box to check, and its label."""
        _p = TagNode(parent.identifier, None, "p")
        parent.append_child(_p)
        _attributes = {"type": "checkbox", "id": field, "name": field, "value": "True"}
        if checked is True:
            _attributes["checked"] = None
        if disabled is True:
            _attributes["disabled"] = None
        _p.append_child(EmptyNode(_p.identifier, None, "input", attributes=_attributes))
        swappFiltersView.__append_label(_p, field, text)

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_switch(parent: TagNode, field: str, text: str, checked: bool, described: str) -> None:
        """Append a switch, and its label beside it.

        :param parent: (TagNode)
        :param field: (str) The name of the field, and its identifier
        :param text: (str) Its label
        :param checked: (bool)
        :param described: (str) Identifier of the node which describes it

        """
        _switch = TagNode(parent.identifier, None, "label", attributes={"class": "switch", "for": field})
        parent.append_child(_switch)
        _attributes = {"type": "checkbox", "role": "switch", "id": field, "name": field, "value": "True",
                       "aria-describedby": described}
        if checked is True:
            _attributes["checked"] = None
        _switch.append_child(EmptyNode(_switch.identifier, None, "input", attributes=_attributes))
        _switch.append_child(HTMLNode(_switch.identifier, None, "span",
                                      attributes={"class": "switch-slider switch-no-text round"}))
        swappFiltersView.__append_label(parent, field, text)

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_radios(parent: TagNode, field: str, choices: dict, chosen: str) -> None:
        """Append one radio button per choice, each one beside its label."""
        for _choice in choices:
            _p = TagNode(parent.identifier, None, "p")
            parent.append_child(_p)
            _identifier = field + "_" + _choice
            _attributes = {"type": "radio", "id": _identifier, "name": field, "value": _choice}
            if _choice == chosen:
                _attributes["checked"] = None
            _p.append_child(EmptyNode(_p.identifier, None, "input", attributes=_attributes))
            swappFiltersView.__append_label(_p, _identifier, choices[_choice])

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_select(parent: TagNode, field: str, choices: dict, chosen: str) -> None:
        """Append a list of choices, the chosen one selected."""
        _select = TagNode(parent.identifier, None, "select", attributes={"id": field, "name": field})
        parent.append_child(_select)
        for _choice in choices:
            _attributes = {"value": _choice}
            if _choice == chosen:
                _attributes["selected"] = None
            _select.append_child(HTMLNode(_select.identifier, None, "option", value=choices[_choice],
                                          attributes=_attributes))

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_table(parent: TagNode, columns: tuple, attributes: dict) -> TagNode:
        """Append a table with the head of its columns, and return its body.

        :param parent: (TagNode)
        :param columns: (tuple of str) The head of each column
        :param attributes: (dict) The ones of the table
        :return: (TagNode) The body, with no row

        """
        _table = TagNode(parent.identifier, None, "table", attributes=attributes)
        parent.append_child(_table)
        _head = TagNode(_table.identifier, None, "thead")
        _table.append_child(_head)
        _tr = TagNode(_head.identifier, None, "tr")
        _head.append_child(_tr)
        for _text in columns:
            _tr.append_child(HTMLNode(_tr.identifier, None, "th", value=_text, attributes={"scope": "col"}))

        _body = TagNode(_table.identifier, None, "tbody")
        _table.append_child(_body)
        return _body

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_button(parent: TagNode, task: str, asked: str, text: str, icon: str) -> None:
        """Append the button of a task.

        It is not a submit button: the Enter key, in a field, would use the
        first one of the form.

        """
        parent.append_child(HTMLNode(parent.identifier, None, "button", value=text,
                                     attributes={"type": "button", "name": task, "value": asked,
                                                 "class": "action-button", "data-icon": icon}))
