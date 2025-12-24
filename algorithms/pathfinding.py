"""
Skeleton for COMP3506/7505 A2, S2, 2024
The University of Queensland
Joel Mackenzie and Vladimir Morozov

You may wish to import your data structures to help you with some of the
problems. Or maybe not. We did it for you just in case.
"""
from structures.entry import Entry
from structures.dynamic_array import DynamicArray
from structures.graph import Graph, LatticeGraph
from structures.map import Map
from structures.pqueue import PriorityQueue
from structures.util import Hashable

def bfs_traversal(
    graph: Graph | LatticeGraph, origin: int, goal: int
    ) -> tuple[DynamicArray, DynamicArray]:
    """
    Task 2.1: Breadth First Search

    @param: graph
      The general graph or lattice graph to process
    @param: origin
      The ID of the node from which to start traversal
    @param: goal
      The ID of the target node

    @returns: tuple[DynamicArray, DynamicArray]
      1. The ordered path between the origin and the goal in node IDs
      (or an empty DynamicArray if no path exists);
      2. The IDs of all nodes in the order they were visited.
    """
    # Stores the keys of the nodes in the order they were visited
    visited_order = DynamicArray()
    # Stores the path from the origin to the goal
    path = DynamicArray()

    # Use a map to store the discovery node
    discovered_by = Map()
    # Mark the origin as discovered by itself
    discovered_by[origin] = origin

    # We use a FIFO queue for the next node
    candidates = PriorityQueue()
    candidates.insert_fifo(origin)
    
    while not candidates.is_empty():
        current_vertex = candidates.remove_min()
        visited_order.append(current_vertex)
        
        # We found the goal!
        if current_vertex == goal:
            # Time to find the path by backtracking
            while current_vertex is not origin:
                path.append(current_vertex)
                current_vertex = discovered_by[current_vertex]
            path.append(origin)
            path.reverse()
            return (path, visited_order)

        # Continue exploring; we will push all of the neighbors of
        # the current vertex into the candidate queue, and we will mark
        # them as "found" from the current vertex if they were not found
        # already.
        for neighbour in graph.get_neighbours(current_vertex):
            nid = neighbour.get_id()
            # I have not yet seen this node, so I add it to the queue and I
            # take note of which node I discovered it from
            if discovered_by.find(nid) is None:
                candidates.insert_fifo(nid)
                discovered_by[nid] = current_vertex

    # Return the path and the visited nodes list
    return (path, visited_order)


def dijkstra_traversal(graph: Graph, origin: int) -> DynamicArray:
    """
    Task 2.2: Dijkstra Traversal

    @param: graph
      The *weighted* graph to process (POSW graphs)
    @param: origin
      The ID of the node from which to start traversal.

    @returns: DynamicArray containing Entry types.
      Entry key is a node identifier, Entry value is the cost of the
      shortest path from the origin.

    NOTE: Dijkstra does not work (by default) on LatticeGraph types.
    This is because there is no inherent weight on an edge of these
    graphs. It should of course work where edge weights are uniform.
    """

    # We need to track costs - we use a map for this
    cost_to_node = Map()
    cost_to_node[origin] = 0 # origin is free
    # Instead of implementing an adaptable priority queue, I will just keep
    # track of nodes that are already visited. Then I can check to ensure I
    # do not use duplicates anywhere.
    visited_node = Map()

    # We use a priority queue for the next node
    candidates = PriorityQueue()
    candidates.insert(0, origin)
    
    while not candidates.is_empty():
        current_vertex = candidates.remove_min()
        visited_node[current_vertex] = True

        # How much does it cost to get to this node?
        cost_to_current = cost_to_node[current_vertex]

        # Continue exploring; we will push all of the neighbors of
        # the current vertex into the candidate queue with their relaxed
        # edge weight
        for neighbour, weight in graph.get_neighbours(current_vertex):
            nid = neighbour.get_id()
            
            # I have actually already processed this node and found the
            # shortest path - this is just handling dups in the heap.
            if visited_node[nid] == True:
                continue

            # Cost to get to this node so far
            cost_to_neighbour = cost_to_node[nid]
            if cost_to_neighbour is None:
                cost_to_neighbour = float('inf')

            # Can I get to this node cheaper than before?
            if cost_to_current + weight < cost_to_neighbour:
                cost_to_neighbour = cost_to_current + weight
                cost_to_node[nid] = cost_to_neighbour
                candidates.insert(cost_to_neighbour, nid)

    shortest_paths = DynamicArray()
    shortest_paths.build_from_list(cost_to_node.get_all_entries())
    return shortest_paths
    

def dfs_traversal(
    graph: Graph | LatticeGraph, origin: int, goal: int
    ) -> tuple[DynamicArray, DynamicArray]: 
    """
    Task 2.3: Depth First Search **** COMP7505 ONLY ****
    COMP3506 students can do this for funsies.

    @param: graph
      The general graph or lattice graph to process
    @param: origin
      The ID of the node from which to start traversal
    @param: goal
      The ID of the target node

    @returns: tuple[DynamicArray, DynamicArray]
      1. The ordered path between the origin and the goal in node IDs
      (or an empty DynamicArray if no path exists);
      2. The IDs of all nodes in the order they were visited.
    
    """
    # Stores the keys of the nodes in the order they were visited
    visited_order = DynamicArray()
    # Stores the path from the origin to the goal
    path = DynamicArray()

    # Use a map to store the discovery node
    discovered_by = Map()
    # Mark the origin as discovered by itself
    discovered_by[origin] = origin

    # We use a LIFO stack for the next node; we augmented the DynamicArray
    # class to support pop... You could use a python list, though.
    candidates = DynamicArray() # BFS <-> DFS: Change 1
    candidates.append(origin) # BFS <-> DFS: Change 2

    while not candidates.is_empty():
        current_vertex = candidates.pop() # BFS <-> DFS: Change 3
        visited_order.append(current_vertex)
        
        # We found the goal!
        if current_vertex == goal:
            # Time to find the path by backtracking
            while current_vertex is not origin:
                path.append(current_vertex)
                current_vertex = discovered_by[current_vertex]
            path.append(origin)
            path.reverse()
            return (path, visited_order)

        # Continue exploring; we will push all of the neighbors of
        # the current vertex into the candidate queue, and we will mark
        # them as "found" from the current vertex if they were not found
        # already.
        for neighbour in graph.get_neighbours(current_vertex):
            nid = neighbour.get_id()
            # I have not yet seen this node, so I add it to the queue and I
            # take note of which node I discovered it from
            if discovered_by.find(nid) is None:
                candidates.append(nid) # BFS <-> DFS: Change 4
                discovered_by[nid] = current_vertex

    # Return the path and the visited nodes list
    return (path, visited_order)

