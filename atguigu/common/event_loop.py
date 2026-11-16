from typing import Coroutine
import asyncio
import selectors


def run_async(coro: Coroutine):
    asyncio.run(coro, loop_factory=lambda: asyncio.SelectorEventLoop(selectors.SelectSelector()))
