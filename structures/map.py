"""
Skeleton for COMP3506/7505 A2, S2, 2024
The University of Queensland
Joel Mackenzie and Vladimir Morozov

Please read the following carefully. This file is used to implement a Map
class which supports efficient insertions, accesses, and deletions of
elements.

There is an Entry type defined in entry.py which *must* be used in your
map interface. The Entry is a very simple class that stores keys and values.
The special reason we make you use Entry types is because Entry extends the
Hashable class in util.py - by extending Hashable, you must implement
and use the `get_hash()` method inside Entry if you wish to use hashing to
implement your map. We *will* be assuming Entry types are used in your Map
implementation.
Note that if you opt to not use hashing, then you can simply override the
get_hash function to return -1 for example.
"""

from typing import Any
from structures.entry import Entry
from structures.linked_list import DLLNode, DoublyLinkedList
import random

class Map:
    """
    An implementation of the Map ADT.
    The provided methods consume keys and values via the Entry type.
    """
    # Although for universal hashing, we'd typically like p to be > U,
    # I assume we are hashing 32-bit ints and so this means p =~ U
    BIG_PRIME = 2_147_483_647 #https://en.wikipedia.org/wiki/2,147,483,647

    def __init__(self) -> None:
        """
        Construct the map.
        You are free to make any changes you find suitable in this function
        to initialise your map.
        """
        # A list of 15 primes, all roughly doubling in size. Once we get to 10 million, we jump to 50 million, and we stop there.
        # These are used as table sizes.
        # If you want to be safe, you could list out 32 primes that roughly double, that would give you a maximal table size of around 2^32 plus change
        self._primes = [433, 971, 2003, 4093, 7919, 19937, 39119, 91193, 250007, 500009, 1002577, 2002907, 5002211, 10002463, 50003203]
        self._current_prime = 0
        self._capacity = self._primes[self._current_prime]
        # Hashing params (Universal hashing)
        self._hash_a = random.randint(1, self.BIG_PRIME)
        self._hash_b = random.randint(0, self.BIG_PRIME)
        self._storage = [DoublyLinkedList() for _ in range(self._capacity)]
        self._size = 0

    def __universal_hash(self, prehash: int) -> int:
        """
        Take a prehash integer (see Entry.get_hash()) and hash it
        into this table.
        """
        return ((self._hash_a * prehash + self._hash_b) % self.BIG_PRIME) % self._capacity

    def __grow_and_rehash(self) -> None:
        """
        Increase the hash table to about double the current size, and then
        re-hash all of the current elements into the new table
        """
        # Rejig the hash function
        self._hash_a = random.randint(1, self.BIG_PRIME)
        self._hash_b = random.randint(0, self.BIG_PRIME)

        # Get a bigger table
        self._current_prime += 1
        if self._current_prime == len(self._primes):
            raise Exception("Hash Table is maxxed out. Make bigger primes.")
        self._capacity = self._primes[self._current_prime]
        new_storage = [DoublyLinkedList() for _ in range(self._capacity)]

        # Now hash everything into the new storage
        # Iterate each bucket
        for ll in self._storage:
            # if the LL has something in it, iterate the chain
            cur = ll.get_head_node()
            while cur is not None:
                # Grab the entry, rehash it, and place it into the new store
                entry = cur.get_data()
                key_hash = self.__universal_hash(entry.get_hash())
                new_storage[key_hash].insert_to_front(entry)
                cur = cur.get_next()
        # Now forget the old storage in favour of the new one
        self._storage = new_storage

    def __load_factor(self) -> float:
        """
        Return alpha = n/N
        """
        return self._size / self._capacity

    def enumerate_chain_lengths(self) -> list[int]:
        lengths = [] 
        for ll in self._storage:
            lengths.append(ll.get_size())
        return lengths

    def __insert_entry(self, entry: Entry) -> Any | None:
        """
        The private insert function that checks for duplicate keys
        """
        key_hash = self.__universal_hash(entry.get_hash())
        chain = self._storage[key_hash]
        cur = chain.get_head_node()
        # Look for dup keys
        while cur is not None:
            # Found one, handle it...
            if cur.get_data().get_key() == entry.get_key():
                old = cur.get_data()
                cur.set_data(entry)
                return old.get_value()
            cur = cur.get_next()
        # No duplicate key found, insert the entry
        chain.insert_to_front(entry)
 
    def insert(self, entry: Entry) -> Any | None:
        """
        Associate value v with key k for efficient lookups. If k already exists
        in your map, you must return the old value associated with k. Return
        None otherwise. (We will not use None as a key or a value in our tests).
        Time complexity for full marks: O(1*)
        """
        # 1. Check the load factor and trigger a resize if necessary
        if self.__load_factor() > 0.7:
            self.__grow_and_rehash()
        # 2. Try to insert
        old = self.__insert_entry(entry)
        # Only increment size if we didn't have a duplicate key
        if old is None:
            self._size += 1
        return old 

    def insert_kv(self, key: Any, value: Any) -> Any | None:
        """
        A version of insert which takes a key and value explicitly.
        Handy if you wish to provide keys and values directly to the insert
        function. It will return the value returned by insert, so keep this
        in mind. You can modify this if you want, as long as it behaves.
        Time complexity for full marks: O(1*)
        """
        entry = Entry(key, value)
        return self.insert(entry)

    def __setitem__(self, key: Any, value: Any) -> None:
        """
        For convenience, you may wish to use this as an alternative
        for insert as well. However, this version does _not_ return
        anything. Can be used like: my_map[some_key] = some_value
        Time complexity for full marks: O(1*)
        """
        entry = Entry(key, value)
        return self.insert(entry)

    def remove(self, key: Any) -> None:
        """
        Remove the key/value pair corresponding to key k from the
        data structure. Don't return anything.
        Time complexity for full marks: O(1*)
        """
        entry = Entry(key, None)
        key_hash = self.__universal_hash(entry.get_hash())
        chain = self._storage[key_hash]
        removed = chain.find_and_remove_element(entry)
        if removed:
            self._size -= 1

    def find(self, key: Any) -> Any | None:
        """
        Find and return the value v corresponding to key k if it
        exists; return None otherwise.
        Time complexity for full marks: O(1*)
        """
        entry = Entry(key, None)
        key_hash = self.__universal_hash(entry.get_hash())
        chain = self._storage[key_hash]
        # If found, then found is an Entry type.
        found = chain.find_and_return_element(entry)
        if found is not None:
            return found.get_value()
        return None

    def get_all_entries(self) -> list[Entry]:
        """
        Give me all Entries in the hash table as a list.
        """
        entries = [] 
        for ll in self._storage:
            cur = ll.get_head_node()
            while cur is not None:
                entries.append(cur.get_data())
                cur = cur.get_next()
        return entries

    def get_all_values(self) -> list[Any]:
        """
        Give me all the values from the entries in the hash table as a list.
        """
        values = [] 
        for ll in self._storage:
            cur = ll.get_head_node()
            while cur is not None:
                values.append(cur.get_data().get_value())
                cur = cur.get_next()
        return values

    def __getitem__(self, key: Any) -> Any | None:
        """
        For convenience, you may wish to use this as an alternative
        for find()
        Time complexity for full marks: O(1*)
        """
        return self.find(key)

    def get_size(self) -> int:
        """
        Time complexity for full marks: O(1)
        """
        return self._size

    def is_empty(self) -> bool:
        """
        Time complexity for full marks: O(1)
        """
        return self._size == 0
