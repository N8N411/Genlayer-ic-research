# { "Depends": "py-genlayer:test" }
"""
CPU-bound micro-benchmark: fixed-depth loop using u256 arithmetic only.
"""

from genlayer import *


class BenchLoop(gl.Contract):
    last: u256

    def __init__(self):
        self.last = u256(0)

    @gl.public.write
    def accumulate(self, iterations: int) -> int:
        it = u256(max(0, min(iterations, 200000)))
        acc = u256(0)
        i = u256(0)
        while i < it:
            acc = acc + (i % u256(97))
            i = i + u256(1)
        self.last = acc
        return int(acc)

    @gl.public.view
    def peek(self) -> int:
        return int(self.last)
