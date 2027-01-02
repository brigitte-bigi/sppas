"""
:filename: sppas.src.annotations.Activity.activity.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Activity automatic detection.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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

from sppas.core.config import symbols
from sppas.core.coreutils import sppasUnicode
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasAnnotation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasLabel, sppasTag
from sppas.src.anndata.aio.aioutils import fill_gaps
from sppas.src.anndata.aio.aioutils import unfill_gaps

# ---------------------------------------------------------------------------


class Activity(object):
    """Create an activity tier from time-aligned tokens.

    The activity of a token is "speech", except if the token is in the
    dictionary of the non-speech activities.

    """

    def __init__(self) -> None:
        """Create a Activity instance with the default symbols."""
        self._activities = dict()
        self.set_activities()

    # -----------------------------------------------------------------------

    def set_activities(self, activities: dict = symbols.all) -> None:
        """Fix the dictionary of possible non-speech activities.

        :param activities: (dict) Key is the token, value is the name of the activity

        """
        self._activities = dict()
        for token in activities:
            self.append_activity(token, activities[token])

        # For empty intervals... activity is unknown
        self.append_activity(symbols.unk, "")

    # -----------------------------------------------------------------------

    def append_activity(self, token: str, activity: str) -> None:
        """Append a new activity.

        :param token: (str) The token of the tier TokensAlign
        :param activity: (str) Name of the activity

        """
        sp = sppasUnicode(token)
        token = sp.to_strip()

        sp = sppasUnicode(activity)
        activity = sp.to_strip()

        if token not in self._activities:
            self._activities[token] = activity

    # -----------------------------------------------------------------------

    def fix_activity(self, annotation: sppasAnnotation) -> str:
        """Return the activity name of an annotation.

        The activity is the one of the best tag of the labels, whatever its
        score. An empty tag is ignored: an annotation with only empty tags
        has no activity, like an annotation without label.

        :param annotation: (sppasAnnotation) An annotation of the tier with tokens
        :return: (str) Name of the activity or an empty string

        """
        contents = list()
        for tag in annotation.get_labels_best_tag():
            if tag.is_empty() is False:
                contents.append(tag.get_content())

        if len(contents) == 0:
            return ""

        return self._activities.get("\n".join(contents), "speech")

    # -----------------------------------------------------------------------

    def get_tier(self, tokens_tier: sppasTier, tmin: sppasPoint | None, tmax: sppasPoint | None) -> sppasTier:
        """Create and return the activity tier.

        There is no activity where there is no token.

        :param tokens_tier: (sppasTier) a tier with time-aligned tokens
        :param tmin: (sppasPoint|None) Beginning of the activity tier, or None for the one of the tokens
        :param tmax: (sppasPoint|None) End of the activity tier, or None for the one of the tokens
        :return: (sppasTier)

        """
        new_tier = sppasTier('Activity')
        activity = "<INIT>"  # initial activity

        if tokens_tier.is_empty():
            return new_tier
        tokens = fill_gaps(tokens_tier, tmin, tmax)

        if len(tokens) == 0:
            return new_tier

        if len(tokens) == 1:
            activity = self.fix_activity(tokens[0])
            if len(activity) > 0:
                new_tier.create_annotation(
                    tokens[0].get_location().copy(),
                    sppasLabel(sppasTag(activity)))
            return new_tier

        for ann in tokens:
            new_activity = self.fix_activity(ann)
            # The activity has changed
            if activity != new_activity and activity != "<INIT>":
                if len(new_tier) == 0:
                    begin = tokens.get_first_point().copy()
                else:
                    begin = new_tier.get_last_point().copy()

                new_tier.create_annotation(
                    sppasLocation(
                        sppasInterval(
                            begin,
                            ann.get_lowest_localization())),
                    sppasLabel(sppasTag(activity)))

            # In any case, update current activity
            activity = new_activity

        # last registered activity (we ignored it)

        if len(new_tier) == 0:
            # we observed only one activity...
            new_tier.create_annotation(
                sppasLocation(sppasInterval(
                    tokens.get_first_point(),
                    tokens.get_last_point())),
                sppasLabel(sppasTag(activity)))

        else:
            if new_tier.get_last_point() < tokens.get_last_point():
                new_tier.create_annotation(
                    sppasLocation(sppasInterval(
                        new_tier.get_last_point(),
                        tokens.get_last_point())),
                    sppasLabel(sppasTag(activity)))

        new_tier = unfill_gaps(new_tier)
        new_tier.set_name('Activity')
        return new_tier

    # -----------------------------------------------------------------------
    # overloads
    # -----------------------------------------------------------------------

    def __str__(self) -> str:
        """Return the dictionary of activities, as a string."""
        return str(self._activities)

    # -----------------------------------------------------------------------

    def __len__(self) -> int:
        """Return the number of non-speech activities."""
        return len(self._activities)

    # -----------------------------------------------------------------------

    def __contains__(self, item: str) -> bool:
        """Return True if the given token is a non-speech activity.

        :param item: (str)
        :return: (bool)

        """
        return item in self._activities

    # ------------------------------------------------------------------------

    def __iter__(self):
        """Iterate over the tokens of the non-speech activities."""
        for a in self._activities:
            yield a
