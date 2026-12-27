"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_criteriasection.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The section of the criteria of the Tailorphon application.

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

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from ..types.tailorphon_actions import swappActions
from ..types.tailorphon_proposedcriteria import swappProposedCriteria

from .tailorphon_criterionline import swappCriterionLine
from .tailorphon_fieldset import swappFieldset
from .tailorphon_taskbutton import swappTaskButton

# ---------------------------------------------------------------------------

MSG_ONE_MORE_CRITERION = _("Add a criterion")
MSG_APPLY_ALL = _("Apply all")
MSG_APPLY_ANY = _("Apply any")

# ---------------------------------------------------------------------------


class swappCriteriaSection(TagNode):
    """The section of the criteria, hidden until the user asks for it.

    The name of the action the criteria serve; the criteria, one line each;
    the button to add a criterion, which has the section asked for again; and
    the two buttons that apply them, "Apply all" and "Apply any", which say
    whether all the criteria have to be met, or only one. Its fields belong to
    the form which carries the record of Tailorphon.

    """

    ID = "tailorphon_criteria"

    # The button to add a criterion.
    ONE_MORE_ID = "tailorphon_one_more_criterion"

    def __init__(self, parent: str, task: str = "", proposed: swappProposedCriteria | None = None):
        """Create the section of the criteria, hidden, with nothing in it, when no action is asked for.

        :param parent: (str) Identifier of the node the section is appended to
        :param task: (str) The task of the action the criteria serve, empty if none
        :param proposed: (swappProposedCriteria | None) The criteria, and what one can bear on

        """
        super(swappCriteriaSection, self).__init__(parent, swappCriteriaSection.ID, "section",
                                                   attributes={"id": swappCriteriaSection.ID})
        if len(task) == 0:
            self.add_attribute("hidden", None)
            return

        _action = swappActions().get_action(task)
        _fieldset = swappFieldset(self.identifier, None, _action.get_text())
        self.append_child(_fieldset)
        for _i, _criterion in enumerate(proposed.get_criteria(), 1):
            _fieldset.append_child(swappCriterionLine(_fieldset.identifier, _i, proposed.get_columns(), _criterion))

        _fieldset.append_child(HTMLNode(_fieldset.identifier, swappCriteriaSection.ONE_MORE_ID, "button",
                                        value=MSG_ONE_MORE_CRITERION,
                                        attributes={"id": swappCriteriaSection.ONE_MORE_ID, "type": "button",
                                                    "data-asks": _action.get_next_form_task()}))
        _fieldset.append_child(swappTaskButton(_fieldset.identifier, None, MSG_APPLY_ALL, task))
        _fieldset.append_child(swappTaskButton(_fieldset.identifier, None, MSG_APPLY_ANY, _action.get_any_task()))
