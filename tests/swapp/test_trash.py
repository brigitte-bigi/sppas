# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_trash.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the page Trash of swapp.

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

import os
import re
import shutil
import tempfile
import time
import unittest
from unittest import mock

from sppas.core.coreutils import sppasTrash
from sppas.ui.swapp.swapp_base.swapp_process import PROCESS_FIELD
from sppas.ui.swapp.swapp_base.swapp_process import PROGRESS_EVENT
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.swapp_core.swapps import WEB_PAGES
from sppas.ui.swapp.pages import swappPagesData
from sppas.ui.swapp.pages import trash_maker
from sppas.ui.swapp.pages.trash_maker import swappTrashResponseRecipe
from sppas.ui.swapp.pages.trash_view import TASK_EMPTY
from sppas.ui.swapp.pages.trash_view import TASK_EMPTIED

from tests.swapp.page_requests import swappPageFields
from tests.swapp.page_requests import main_of

# ---------------------------------------------------------------------------


class TestTrashPage(unittest.TestCase):
    """The page, with a trash and the logs in a temporary folder."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="test_trash_page_")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.trash = os.path.join(self.root, "a&b")
        os.mkdir(self.trash)
        for patched in (mock.patch("sppas.core.coreutils.trash.paths", mock.Mock(trash=self.trash)),
                        mock.patch.object(trash_maker, "paths", mock.Mock(trash=self.trash)),
                        mock.patch.object(swapp_settings, "served_locally", True)):
            patched.start()
            self.addCleanup(patched.stop)

    # -----------------------------------------------------------------------

    def write(self, name: str, size: int) -> str:
        """Write a file in the trash."""
        filename = os.path.join(self.trash, name)
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, "wb") as fd:
            fd.write(b"0" * size)
        return filename

    # -----------------------------------------------------------------------

    def rows(self, page: str) -> list:
        """Return the text of the cells of each row, a type being the label of its icon."""
        body = page[page.index("<tbody"):page.index("</tbody>")]
        rows = list()
        for row in re.findall(r"<tr.*?</tr>", body, re.DOTALL):
            row = re.sub(r'<span[^>]*aria-label="([^"]*)"[^>]*>', r"\1", row)
            cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.DOTALL)
            rows.append([re.sub(r"<[^>]*>", "", cell).strip() for cell in cells])
        return rows

    # -----------------------------------------------------------------------

    def empty(self) -> tuple:
        """Empty the trash as the page does, and return the page while it goes and the one once it has ended."""
        recipe = swappTrashResponseRecipe()
        going = recipe.bake(swappPageFields(recipe.bake({})).submitted("event_bake", TASK_EMPTY))
        name = swappPageFields(going).hidden()[PROCESS_FIELD]
        waited = 0.
        recipe.bake({"event_name": PROGRESS_EVENT, PROCESS_FIELD: name})
        while recipe._status.code != 200 and waited < 10.:
            time.sleep(0.05)
            waited += 0.05
            recipe.bake({"event_name": PROGRESS_EVENT, PROCESS_FIELD: name})
        self.assertEqual(200, recipe._status.code)
        return going, recipe.bake({"event_bake": TASK_EMPTIED, PROCESS_FIELD: name})

    # -----------------------------------------------------------------------

    def test_the_page_is_served(self):
        """It is in the registry, with a button in the Dashboard whose image exists."""
        shown = [info.show for info in WEB_PAGES if info.recipe is swappTrashResponseRecipe]
        self.assertEqual([True], shown)
        self.assertIsInstance(swappPagesData(WEB_PAGES).bake_response("trash.html"), swappTrashResponseRecipe)
        image = swapp_settings.images + swappTrashResponseRecipe.icon() + ".png"
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.assertTrue(os.path.exists(image) or os.path.exists(os.path.join(root, image)))

    # -----------------------------------------------------------------------

    def test_an_empty_trash(self):
        """The path is shown, the table has no row, and the button is disabled."""
        main = main_of(swappTrashResponseRecipe().bake({}))
        self.assertIn(self.root + "/a&amp;b", main)
        self.assertEqual(list(), self.rows(main))
        self.assertIn("The trash is empty.", main)
        self.assertNotIn("Total size", main)
        self.assertIsNotNone(re.search(r'<button[^>]*value="' + TASK_EMPTY + r'"[^>]*disabled', main))

        # A request which empties it anyway starts no process.
        main = main_of(swappTrashResponseRecipe().bake({"event_bake": TASK_EMPTY}))
        self.assertNotIn("percent_progress", main)

    # -----------------------------------------------------------------------

    def test_the_content(self):
        """The oldest is the first one, a folder has its total size, and the names are escaped."""
        self.write("a<b-Wed-23-Dec-2026_143012_0000.wav", 34400)
        self.write("corpus-Tue-03-Nov-2026_080000_0000/x.wav", 999600)
        self.write("corpus-Tue-03-Nov-2026_080000_0000/sub/y.wav", 200)
        self.write("z-Tue-03-Nov-2026_090000_0000.txt", 12)
        page = swappTrashResponseRecipe().bake({})
        main = main_of(page)
        self.assertEqual([["Folder", "corpus", "1MB", "2026-11-03 08:00:00"],
                          ["File", "z.txt", "12B", "2026-11-03 09:00:00"],
                          ["File", "a&lt;b.wav", "34kB", "2026-12-23 14:30:12"]], self.rows(main))
        self.assertIn("Files: 2. Folders: 1. Total size: 1MB.", main)
        self.assertNotIn("The trash is empty.", main)

        # A section for the path and the button, then one for the content.
        location, content = main.split('<section id="trash_content">')
        location = location[location.index('<section id="trash_location">'):]
        self.assertIn("Path of the trash:", location)
        self.assertIn(TASK_EMPTY, location)
        self.assertIn("</section>", location)
        self.assertLess(content.index("Total size"), content.index("<table"))
        self.assertIsNone(re.search(r'<button[^>]*value="' + TASK_EMPTY + r'"[^>]*disabled', main))

        # What the table is sorted with.
        self.assertIn("css/extras/sortatable.css", page)
        self.assertIn('data-sort-value="34400"', main)
        for name in ("trash-type center", "trash-size", "trash-date"):
            self.assertEqual(3, len(re.findall(r'<td[^>]*class="' + name + r'"', main)))
        self.assertIn('data-sort-value="20261223143012"', main)
        self.assertEqual(4, len(re.findall(r'<button[^>]*class="sortatable', main)))

    # -----------------------------------------------------------------------

    def test_empty_the_trash(self):
        """The page shows the progress, then the page shows an empty trash and no error."""
        for i in range(5):
            self.write("{:d}-Wed-23-Dec-2026_143012_0000.wav".format(i), 10)
        going, ended = self.empty()
        self.assertIn('id="progress_dialog"', main_of(going))
        self.assertIn('id="percent_progress"', main_of(going))
        self.assertIn('aria-label="Emptying the trash"', main_of(going))

        self.assertEqual(list(), os.listdir(self.trash))
        self.assertEqual(list(), self.rows(ended))
        self.assertNotIn("percent_progress", main_of(ended))
        self.assertNotIn("Not deleted", ended)

    # -----------------------------------------------------------------------

    def test_empty_the_trash_when_a_file_is_denied(self):
        """What remains is in the table, and the dialog of the errors says it."""
        self.write("a-Wed-23-Dec-2026_143012_0000.wav", 10)
        self.write("denied-Wed-23-Dec-2026_143012_0000.wav", 10)
        remove = os.remove

        def denied(filename):
            if os.path.basename(filename).startswith("denied") is True:
                raise PermissionError("denied")
            remove(filename)

        with mock.patch("sppas.core.coreutils.trash.os.remove", side_effect=denied):
            going, ended = self.empty()
        self.assertEqual(["denied.wav"], [row[1] for row in self.rows(ended)])
        dialog = ended[ended.index('<dialog id="error_dialog"'):]
        self.assertIn("Not deleted: 1.", dialog[:dialog.index("</dialog>")])

    # -----------------------------------------------------------------------

    def test_empty_the_trash_fails(self):
        """An unexpected error is said too."""
        self.write("a-Wed-23-Dec-2026_143012_0000.wav", 10)
        with mock.patch.object(sppasTrash, "do_empty", side_effect=RuntimeError("on purpose")):
            going, ended = self.empty()
        self.assertIn("The trash could not be emptied.", ended)

    # -----------------------------------------------------------------------

    def test_a_name_which_is_not_the_one_of_a_process(self):
        """The page is shown, and nothing is read."""
        recipe = swappTrashResponseRecipe()
        main = main_of(recipe.bake({"event_bake": TASK_EMPTIED, PROCESS_FIELD: "../secret.json"}))
        self.assertEqual(200, recipe._status.code)
        self.assertIn("trash_table", main)

    # -----------------------------------------------------------------------

    def test_on_the_web_service(self):
        """The page says it is not available, shows nothing of the server, and deletes nothing."""
        self.write("a-Wed-23-Dec-2026_143012_0000.wav", 10)
        with mock.patch.object(swapp_settings, "served_locally", False):
            for events in ({}, {"event_bake": TASK_EMPTY}):
                main = main_of(swappTrashResponseRecipe().bake(events))
                self.assertIn("This page is only available when SPPAS runs on your computer.", main)
                self.assertIsNotNone(re.search(r'<button[^>]*value="' + TASK_EMPTY + r'"[^>]*disabled', main))
                self.assertNotIn("<table", main)
                self.assertNotIn(self.root, main)
        self.assertEqual(1, len(os.listdir(self.trash)))


if __name__ == "__main__":
    unittest.main()
