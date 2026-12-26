# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.structs.dag.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  A Direct Acyclic Graph.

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

# ---------------------------------------------------------------------------


class DAG(object):
    """Direct Acyclic Graph.

    Implementation inspired from: http://www.python.org/doc/essays/graphs/

    """

    def __init__(self):
        """Create a new DAG instance.

        This class represents the DAG as a dictionary.
        For example:
            - A -> B
            - A -> C
            - B -> C
            - B -> D
            - C -> D
        will be represented as:
        {'A': ['B', 'C'], 'B': ['C', 'D'], 'C': ['D'],}

        """
        self.__graph = dict()

    # -----------------------------------------------------------------------

    def __get(self) -> dict:
        """Return the dictionary of the nodes, with the list of their edges."""
        return self.__graph

    def __set(self, dag: dict) -> None:
        """Set the dictionary of the nodes, with the list of their edges."""
        self.__graph = dag

    Graph = property(__get, __set)

    # -----------------------------------------------------------------------

    def add_node(self, node) -> None:
        """Add a new node (not added if already in the DAG).

        :param node: (any) A hashable identifier of the node

        """
        if node not in self.__graph.keys():
            self.__graph[node] = list()

    # -----------------------------------------------------------------------

    def add_edge(self, src, dst) -> None:
        """Add a new edge to a node.

        :param src: (any) The node the edge starts from
        :param dst: (any) The node the edge goes to
        :raises: KeyError: The node the edge starts from is not in the DAG

        """
        # TODO. Must check if no cycle...
        self.__graph[src].append(dst)

    # -----------------------------------------------------------------------

    def remove_node(self, node) -> None:
        """Remove a node, and all the edges to this node.

        :param node: (any) The node to remove, ignored if it is not in the DAG

        """
        if node in self.__graph.keys():
            del self.__graph[node]
            for src in self.__graph:
                self.__graph[src] = [dst for dst in self.__graph[src] if dst != node]

    # -----------------------------------------------------------------------

    def remove_edge(self, src, dst) -> None:
        """Remove an edge.

        :param src: (any) The node the edge starts from
        :param dst: (any) The node the edge goes to
        :raises: KeyError: The node the edge starts from is not in the DAG
        :raises: ValueError: There is no edge between these nodes

        """
        self.__graph[src].remove(dst)

    # -----------------------------------------------------------------------

    def find_path(self, start, end, path: list | None = None) -> list:
        """Determine a path between two nodes.

        It takes the start and end nodes as arguments. It will return a list
        of nodes (including the start and end nodes) comprising the path.
        When no path can be found, the list is empty.
        Note: The same node will not occur more than once on the path
        returned (i.e. it won't contain cycles).

            >>> dag.find_path('A', 'C')
            >>> ['A', 'B', 'C']

        :param start: (any) The first node
        :param end: (any) The last node
        :param path: (list|None) The nodes which are already in the path
        :return: (list) The nodes of the path, or an empty list

        """
        if path is None:
            path = list()
        path = path + [start]
        if start == end:
            return path
        if start not in self.__graph:
            return list()

        for node in self.__graph[start]:
            if node not in path:
                new_path = self.find_path(node, end, path)
                if len(new_path) > 0:
                    return new_path
        return list()

    # -----------------------------------------------------------------------

    def find_all_paths(self, start, end, path: list | None = None) -> list:
        """Determine all the paths between two nodes.

        :param start: (any) The first node
        :param end: (any) The last node
        :param path: (list|None) The nodes which are already in the paths
        :return: (list of list) The nodes of each path

        """
        if path is None:
            path = list()
        path = path + [start]
        if start == end:
            return [path]
        if start not in self.__graph:
            return []

        paths = []
        for node in self.__graph[start]:
            if node not in path:
                new_paths = self.find_all_paths(node, end, path)
                for new_path in new_paths:
                    paths.append(new_path)

        return paths

    # -----------------------------------------------------------------------

    def find_shortest_path(self, start, end, path: list | None = None) -> list | None:
        """Determine the path with the fewest nodes between two nodes.

        :param start: (any) The first node
        :param end: (any) The last node
        :param path: (list|None) The nodes which are already in the path
        :return: (list|None) The nodes of the path, or None if there is no path

        """
        if path is None:
            path = list()
        path = path + [start]
        if start == end:
            return path
        if start not in self.__graph.keys():
            return None

        shortest = None
        for node in self.__graph[start]:
            if node not in path:
                new_path = self.find_shortest_path(node, end, path)
                if new_path is not None:
                    if shortest is None or len(new_path) < len(shortest):
                        shortest = new_path

        return shortest

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __repr__(self) -> str:
        """Return the number of nodes, then one line for each node."""
        lines = ["Number of nodes: {:d}".format(len(self.__graph.keys()))]
        for i in self.__graph.keys():
            if self.__graph[i]:
                lines.append("  Node {} has edge to --> {}".format(i, self.__graph[i]))
            else:
                lines.append("  Node {} has no edge".format(i))
        return "\n".join(lines)

    # -----------------------------------------------------------------------

    def __len__(self) -> int:
        """Return the number of nodes of the DAG."""
        return len(self.__graph)
