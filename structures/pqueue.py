"""
Skeleton for COMP3506/7505 A2, S2, 2024
The University of Queensland
Joel Mackenzie and Vladimir Morozov
"""

from typing import Any
from structures.entry import Entry
from structures.dynamic_array import DynamicArray

class PriorityQueue:
    """
    An implementation of the PriorityQueue ADT. We have used the implicit
    tree method: an array stores the data, and we use the heap shape property
    to directly index children/parents.

    The provided methods consume keys and values. Keys are called "priorities"
    and should be comparable numeric values; smaller numbers have higher
    priorities.
    Values are called "data" and store the payload data of interest.
    We use the Entry types to store (k, v) pairs.
    """
    
    def __init__(self):
        """
        Empty construction
        """
        self._arr = DynamicArray()
        self._max_priority = 0

    def _parent(self, ix: int) -> int:
        """
        Given index ix, return the index of the parent
        """
        return (ix - 1) // 2 # Bug One: (ix) -> (ix - 1)

    def insert(self, priority: int, data: Any) -> None:
        """
        Insert some data to the queue with a given priority.
        """
        new = Entry(priority, data)
        # Put it at the back of the heap
        self._arr.append(new)
        ix = self._arr.get_size() - 1
        # Now swap it upwards with its parent until heap order is restored
        while ix > 0 and self._arr[ix].get_key() < self._arr[self._parent(ix)].get_key():
            parent_ix = self._parent(ix)
            self._arr[ix], self._arr[parent_ix] = self._arr[parent_ix], self._arr[ix]
            ix = parent_ix

    def insert_fifo(self, data: Any) -> None:
        """
        Insert some data to the queue in FIFO mode. Note that a user
        should never mix `insert` and `insert_fifo` calls, and we assume
        that nobody is silly enough to do this (we do not test this).
        """
        self.insert(self._max_priority, data)
        self._max_priority += 1

    def get_min_priority(self) -> Any:
        """
        Return the priority of the min element
        """
        if self.is_empty():
            return None
        return self._arr[0].get_key()

    def get_min_value(self) -> Any:
        """
        Return the highest priority value from the queue, but do not remove it
        """
        if self.is_empty():
            return None
        return self._arr[0].get_value() # Bug Two: This should be .get_value()

    def remove_min(self) -> Any:
        """
        Extract (remove) the highest priority value from the queue.
        You must then maintain the queue to ensure priority order.
        """
        if self.is_empty():
            return None
        result = self._arr[0]
        self._arr[0] = self._arr[self.get_size() - 1]
        self._arr.remove_at(self.get_size() - 1)

        cur = 0 # Bug 3: This should start at 0 (root), not the left child
        while cur < self.get_size():
            left = cur * 2 + 1 # Bug 4: This should be + 1
            right = cur * 2 + 2 # Bug 5: This should be + 2

            smallest = cur
            if left < self.get_size() and self._arr[smallest].get_key() > self._arr[left].get_key():
                smallest = left
            if right < self.get_size() and self._arr[smallest].get_key() > self._arr[right].get_key():
                smallest = right
            if smallest != cur:
                self._arr[cur], self._arr[smallest] = (
                    self._arr[smallest],
                    self._arr[cur],
                )
                cur = smallest
            else:
                break
        return result.get_value()

    def get_size(self) -> int:
        """
        Does what it says on the tin
        """
        return self._arr.get_size()

    def is_empty(self) -> bool:
        """
        Ditto above
        """
        return self._arr.is_empty() # Bug 6: Syntax

    def ip_build(self, input_list: DynamicArray) -> None:
        """
        Take ownership of the list of Entry types, and build a heap
        in-place. That is, turn input_list into a heap, and store it
        inside the self._arr as a DynamicArray. You might like to
        use the DynamicArray build_from_list function. You must use
        only O(1) extra space.
        """
        self._arr = input_list # pwnd

        # 1. Observe that the heap is an array of length n, indexed [0, n-1]
        # We know that the elements from [n/2, n-1] are already heaps; they are
        # just single element heaps! So we don't do anything there.
        
        # 2. OK, so we start iterating from n/2 back towards 0
        arr_length = self._arr.get_size()
        cur = arr_length // 2
        while cur >= 0:
            # This part handles top-down fixing of a 'sub'-heap
            # We start at a root, and keep swapping downwards to restore
            # the min-heap property in this sub tree. If no swaps occur,
            # then we already have a heap!
            # This is probably more elegant as a recursive function but YOLO
            swap = True
            while swap:
              
                l_child_idx = cur * 2 + 1
                r_child_idx = cur * 2 + 2
                min_idx = cur
               
                # We are looking for the index of the smallest element in this
                # 'local' heap. So first, check the left child
                if (l_child_idx < arr_length and
                    self._arr[l_child_idx].get_key() < self._arr[cur].get_key()):
                    min_idx = l_child_idx
                # Then check the right child
                if (r_child_idx < arr_length and
                    self._arr[r_child_idx].get_key() < self._arr[cur].get_key()):
                    min_idx = r_child_idx
                # if we found that the min element is NOT the root, we need to fix
                # the heap up, so do that now
                if min_idx != cur:
                    self._arr[cur], self._arr[min_idx] = self._arr[min_idx], self._arr[cur]
                    cur = min_idx
                else:
                    swap = False # Back out of the inner loop
            cur = cur - 1


    def sort(self) -> DynamicArray:
        """
        Use HEAPSORT to sort the heap being maintained in self._arr, using
        self._arr to store the output (in-place). You must use only O(1)
        extra space. Once sorted, return self._arr (the DynamicArray of
        Entry types).

        Once this sort function is called, the heap can be considered as
        destroyed and will not be used again (hence returning the underlying
        array back to the caller).
        """
        if self.is_empty():
            return self._arr

        logical_size = self.get_size()
        
        # Repeat until the heap is empty
        while logical_size > 0:
            # Put the min element at the back
            self._arr[0], self._arr[logical_size - 1] = (
                self._arr[logical_size - 1],
                self._arr[0]
            )
            # Reduce the logical size by 1
            logical_size -= 1
       
            # This is just downheap from insert, more or less
            cur = 0
            while cur < logical_size:
                left = cur * 2 + 1
                right = cur * 2 + 2

                smallest = cur
                if left < logical_size and self._arr[smallest].get_key() > self._arr[left].get_key():
                    smallest = left
                if right < logical_size and self._arr[smallest].get_key() > self._arr[right].get_key():
                    smallest = right
                if smallest != cur:
                    self._arr[cur], self._arr[smallest] = (
                        self._arr[smallest],
                        self._arr[cur],
                    )
                    cur = smallest
                else:
                    break
        # Done!
        return self._arr
