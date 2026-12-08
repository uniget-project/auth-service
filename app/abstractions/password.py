from typing import Protocol, runtime_checkable


@runtime_checkable
class IPasswordHasher(Protocol):
    def hash(self, plain: str) -> str: ...
    def verify(self, plain: str, hashed: str) -> bool: ...
