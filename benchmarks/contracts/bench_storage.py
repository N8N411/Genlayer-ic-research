# { "Depends": "py-genlayer:test" }
"""
Storage-heavy micro-benchmark for GenVM / Intelligent Contracts.
Uses bounded keys and TreeMap only (avoid unbounded dynamic structures).
"""

from genlayer import *


class BenchStorage(gl.Contract):
    entries: TreeMap[u256, u256]

    @gl.public.write
    def write_many(self, count: int) -> int:
        """Insert count entries with deterministic keys 0..count-1."""
        c = u256(max(0, min(count, 5000)))
        i = u256(0)
        while i < c:
            self.entries[i] = i * u256(3) + u256(7)
            i = i + u256(1)
        return int(c)

    @gl.public.view
    def sum_values(self, count: int) -> int:
        """Read back and sum; bounded loop."""
        c = u256(max(0, min(count, 5000)))
        total = u256(0)
        i = u256(0)
        while i < c:
            if i in self.entries:
                total = total + self.entries[i]
            i = i + u256(1)
        return int(total)
