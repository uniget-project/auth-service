from typing import Protocol, runtime_checkable


@runtime_checkable
class ITransaction(Protocol):
    async def commit(self) -> None: ...
