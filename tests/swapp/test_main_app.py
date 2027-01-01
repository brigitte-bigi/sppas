"""
:filename: test_main_app.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the answers of the local server of swapp.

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

import http.client
import json
import threading
import unittest
from unittest import mock

from whakerpy.httpd import HTTPDAnswer

from sppas.ui.swapp.main_app import sppasWebApp
from sppas.ui.swapp.nodes.feedback.hstatus_node import swappHTMLTreeError403
from sppas.ui.swapp.nodes.feedback.hstatus_node import swappHTMLTreeError404
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

# ---------------------------------------------------------------------------


class TestLocalServer(unittest.TestCase):
    """The local server answers the pages, their data and the error pages of SPPAS."""

    @classmethod
    def setUpClass(cls):
        cls.locally = mock.patch.object(swapp_settings, "served_locally", True)
        cls.locally.start()
        # The port is a free one, chosen by the system.
        cls.server = sppasWebApp.swappServer(("localhost", 0), sppasWebApp.swappHandler)
        cls.server.create_pages("Dashboard")
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()
        cls.locally.stop()

    # -----------------------------------------------------------------------

    def request(self, method: str, path: str, body: str = None, headers: dict = None) -> tuple:
        """Return the status, the type and the content the server answers."""
        if headers is None:
            headers = dict()
        connection = http.client.HTTPConnection("localhost", self.server.server_address[1], timeout=20)
        try:
            connection.request(method, path, body=body, headers=headers)
            response = connection.getresponse()
            return response.status, response.getheader("Content-Type"), response.read()
        finally:
            connection.close()

    # -----------------------------------------------------------------------

    def test_default_page(self):
        """The Dashboard is answered without a page name."""
        status, mime_type, content = self.request("GET", "/")
        self.assertEqual((200, "text/html"), (status, mime_type))
        self.assertIn(b"Dashboard", content)

    def test_page_created_on_demand(self):
        """A page the server did not start with is created when it is requested."""
        status, mime_type, content = self.request("GET", "/about.html")
        self.assertEqual((200, "text/html"), (status, mime_type))
        self.assertIn(b"About", content)

    def test_data(self):
        """A request for data is answered with the data of the page, in JSON."""
        headers = {"Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"}
        status, mime_type, content = self.request("POST", "/dashboard.html", "exit_state=1", headers)
        self.assertEqual((200, "application/json"), (status, mime_type))
        self.assertEqual({"exit_pending": False, "exit_granted": False}, json.loads(content))

    def test_unknown_page(self):
        """The 404 is the one of SPPAS."""
        expected = swappHTMLTreeError404().serialize().encode("utf-8")
        self.assertEqual((404, "text/html", expected), self.request("GET", "/unknown.html"))

    def test_refused_file(self):
        """The 403 is the one of SPPAS."""
        expected = swappHTMLTreeError403().serialize().encode("utf-8")
        with mock.patch.object(self.server, "policy_check_file", return_value=HTTPDAnswer(403)):
            self.assertEqual((403, "text/html", expected), self.request("GET", "/refused.txt"))

    def test_unknown_file_of_the_deposit(self):
        """An address which names no file of the deposit is answered with nothing."""
        self.assertEqual((404, "text/plain", b""), self.request("GET", "/deposit/unknown/a.txt"))


if __name__ == "__main__":
    unittest.main()
