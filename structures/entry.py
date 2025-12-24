"""
Skeleton for COMP3506/7505 A2, S2, 2024
The University of Queensland
Joel Mackenzie and Vladimir Morozov
"""

from typing import Any
from structures.util import Hashable, object_to_byte_array

class Entry(Hashable):
    """
    Implements a simple type that holds keys and values. Extends the Hashable
    type to ensure get_hash() is available/used for arbitrary key types.

    You can add to the API, but do not change what is already here.
    """

    def __init__(self, key: Any, value: Any) -> None:
        """
        An entry has a key (used for comparing to other entries or for hashing)
        and a corresponding value which represents some arbitrary data associated
        with the key.
        """
        self._key = key
        self._value = value

    def get_key(self) -> Any:
        return self._key

    def get_value(self) -> Any:
        return self._value

    def update_key(self, nk: Any) -> None:
        self._key = nk

    def update_value(self, nv: Any) -> None:
        self._value = nv

    def __eq__(self, other) -> bool:
        """
        Compares two Entry objects by their keys; returns true if keys are
        equal, false otherwise. Relies on keys having __eq__ implemented.
        """
        return self.get_key() == other.get_key()

    def __lt__(self, other) -> bool:
        """
        Compares two Entry objects by their keys; returns true if self is less
        than other. Relies on keys having __lt__ implemented.
        """
        return self.get_key() < other.get_key()

    def get_hash(self) -> int:
        """
        Returns a hash of self._key - this hash function MUST be implemented if
        you need to hash Entry types. In other words, do not use Python's magic
        __hash__() function, but rather, you need to make your own. You are
        welcome to use existing functions, but you need to implement it here
        (and cite it in your statement file).

        As a hint: We can treat any object as bytes (and bytes as integers in
        the range [0, 2**8] which may help us with hashing. Look inside util.py
        to see object_to_byte_array() for example.
        """

        # Python trick - prehash of an integer is the integer itself
        if isinstance(self._key, int):
            return self._key

        # Other stuff (not an integer eh)
        prehash = 0
        mask = (1 << 32) - 1
        for element in object_to_byte_array(self._key):
            prehash = (prehash << 13 & mask) | (prehash >> 19) + element
        return prehash

    def __repr__(self):
        return "<" + str(self._key) + "," + str(self._value) + ">"

