# -*- coding: UTF-8 -*-
"""
:filename: tests.structs.test_dag.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the Direct Acyclic Graph.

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

from sppas.src.structs.dag import DAG

# ---------------------------------------------------------------------------


class TestDAG(unittest.TestCase):

    def setUp(self):
        """Create the graph A->B, A->C, B->C, B->D, C->D and the node E without any edge."""
        self.dag = DAG()
        for node in ("A", "B", "C", "D", "E"):
            self.dag.add_node(node)
        for src, dst in (("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("C", "D")):
            self.dag.add_edge(src, dst)

    # -----------------------------------------------------------------------

    def test_nodes_and_edges(self):
        self.assertEqual(0, len(DAG()))
        self.assertEqual(5, len(self.dag))
        self.assertEqual({"A": ["B", "C"], "B": ["C", "D"], "C": ["D"], "D": [], "E": []}, self.dag.Graph)

        # A node which is already in the graph is not added.
        self.dag.add_node("A")
        self.assertEqual(["B", "C"], self.dag.Graph["A"])

        with self.assertRaises(KeyError):
            self.dag.add_edge("Z", "A")

    # -----------------------------------------------------------------------

    def test_set_graph(self):
        dag = DAG()
        dag.Graph = {1: [2], 2: []}
        self.assertEqual(2, len(dag))
        self.assertEqual([[1, 2]], dag.find_all_paths(1, 2))

    # -----------------------------------------------------------------------

    def test_remove_edge(self):
        self.dag.remove_edge("A", "B")
        self.assertEqual(["C"], self.dag.Graph["A"])
        with self.assertRaises(ValueError):
            self.dag.remove_edge("A", "B")

        # The nodes can be some numbers.
        dag = DAG()
        dag.Graph = {0: [2, 1], 1: [], 2: []}
        dag.remove_edge(0, 1)
        self.assertEqual({0: [2], 1: [], 2: []}, dag.Graph)

    # -----------------------------------------------------------------------

    def test_remove_node(self):
        """The edges to the node are removed too."""
        self.dag.remove_node("C")
        self.assertEqual({"A": ["B"], "B": ["D"], "D": [], "E": []}, self.dag.Graph)
        self.dag.remove_node("Z")
        self.assertEqual(4, len(self.dag))

    # -----------------------------------------------------------------------

    def test_find_path(self):
        """The path is the list of its nodes, and it is the same one each time."""
        for i in range(3):
            self.assertEqual(["A", "B", "C"], self.dag.find_path("A", "C"))
            self.assertEqual(["A", "B", "C", "D"], self.dag.find_path("A", "D"))
            self.assertEqual(["A"], self.dag.find_path("A", "A"))
            self.assertEqual([], self.dag.find_path("A", "E"))
            self.assertEqual([], self.dag.find_path("D", "A"))
            self.assertEqual([], self.dag.find_path("Z", "A"))

    # -----------------------------------------------------------------------

    def test_find_path_dead_end(self):
        """The nodes which do not lead to the end are not in the path."""
        dag = DAG()
        dag.Graph = {1: [2, 3], 2: [4], 3: [4, 5], 4: [], 5: []}
        self.assertEqual([1, 3, 5], dag.find_path(1, 5))
        self.assertEqual([1, 3, 5], dag.find_shortest_path(1, 5))

    # -----------------------------------------------------------------------

    def test_find_all_paths(self):
        for i in range(3):
            self.assertEqual([["A", "B", "C", "D"], ["A", "B", "D"], ["A", "C", "D"]],
                             self.dag.find_all_paths("A", "D"))
            self.assertEqual([["A"]], self.dag.find_all_paths("A", "A"))
            self.assertEqual([], self.dag.find_all_paths("A", "E"))
            self.assertEqual([], self.dag.find_all_paths("Z", "A"))

    # -----------------------------------------------------------------------

    def test_find_shortest_path(self):
        for i in range(3):
            self.assertEqual(["A", "B", "D"], self.dag.find_shortest_path("A", "D"))
            self.assertEqual(["A", "C"], self.dag.find_shortest_path("A", "C"))
            self.assertEqual(["A"], self.dag.find_shortest_path("A", "A"))
            self.assertIsNone(self.dag.find_shortest_path("A", "E"))
            self.assertIsNone(self.dag.find_shortest_path("Z", "A"))

    # -----------------------------------------------------------------------

    def test_given_path(self):
        """The nodes of the given path are at the beginning, and this path is not modified."""
        path = ["Z"]
        self.assertEqual(["Z", "A", "B", "C"], self.dag.find_path("A", "C", path))
        self.assertEqual([["Z", "A", "B", "C"], ["Z", "A", "C"]], self.dag.find_all_paths("A", "C", path))
        self.assertEqual(["Z", "A", "C"], self.dag.find_shortest_path("A", "C", path))
        self.assertEqual(["Z"], path)

    # -----------------------------------------------------------------------

    def test_repr(self):
        dag = DAG()
        dag.Graph = {"A": ["B", "C"], "B": [], "C": []}
        self.assertEqual("Number of nodes: 3\n"
                         "  Node A has edge to --> ['B', 'C']\n"
                         "  Node B has no edge\n"
                         "  Node C has no edge", repr(dag))
