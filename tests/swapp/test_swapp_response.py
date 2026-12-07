"""
:filename: test_swapp_response.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the optional arguments the base response of swapp gives to WhakerPy.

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

import unittest

from sppas.ui.swapp.swapp_base.swapp_response import swappBaseResponse

# ---------------------------------------------------------------------------


class swappDescribedResponse(swappBaseResponse):
    """A response writing its description in its head, as the website of SPPAS does."""

    def create(self) -> None:
        """Override. Write the description in the head."""
        super(swappDescribedResponse, self).create()
        self._htree.head.meta({"name": "description", "content": self._description})

# ---------------------------------------------------------------------------


class TestOptionalArguments(unittest.TestCase):
    """The optional arguments of the base response are the ones of WhakerPy."""

    def test_the_description_is_given_to_whakerpy(self):
        """A description given to the response is the one of the page."""
        page = swappDescribedResponse(name=None, description="What the page is about").bake({})
        self.assertIn('<meta name="description" content="What the page is about"', page)

    def test_without_a_description(self):
        """A response given no description has an empty one."""
        page = swappDescribedResponse(name=None).bake({})
        self.assertIn('<meta name="description" content=""', page)

    def test_the_title_is_given_by_its_position(self):
        """The title is still given by its position, and is SPPAS by default."""
        page = swappDescribedResponse(None, None, "Page", description="What the page is about").bake({})
        self.assertIn("Page", page.split("<title>")[1].split("</title>")[0])
        page = swappDescribedResponse(name=None).bake({})
        self.assertIn("SPPAS", page.split("<title>")[1].split("</title>")[0])


if __name__ == "__main__":
    unittest.main()
