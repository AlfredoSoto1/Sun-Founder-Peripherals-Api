"""Immutable success/failure value used across backend service boundaries."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Generic, TypeVar, cast

T = TypeVar("T")
E = TypeVar("E")
U = TypeVar("U")
F = TypeVar("F")


@dataclass(frozen=True, slots=True)
class Result(Generic[T, E]):
    """A value tagged as either success or failure, including successful ``None``."""

    _payload: object
    _is_success: bool

    @classmethod
    def ok(cls, value: T) -> Result[T, E]:
        """Create a successful result. ``None`` is a valid value."""
        return cls(value, True)

    @classmethod
    def fail(cls, error: E) -> Result[T, E]:
        """Create a failed result."""
        return cls(error, False)

    @property
    def is_success(self) -> bool:
        return self._is_success

    @property
    def is_failure(self) -> bool:
        return not self._is_success

    @property
    def value(self) -> T:
        if self.is_failure:
            raise RuntimeError("Cannot access value on a failed Result.")
        return cast(T, self._payload)

    @property
    def error(self) -> E:
        if self.is_success:
            raise RuntimeError("Cannot access error on a successful Result.")
        return cast(E, self._payload)

    def and_then(self, fn: Callable[[T], Result[U, E]]) -> Result[U, E]:
        """Run ``fn`` on success and preserve a failure without calling it."""
        if self.is_failure:
            return cast(Result[U, E], self)
        return fn(self.value)

    def or_else(self, fn: Callable[[E], Result[T, F]]) -> Result[T, F]:
        """Run ``fn`` on failure and preserve a success without calling it."""
        if self.is_success:
            return cast(Result[T, F], self)
        return fn(self.error)

    def transform(self, fn: Callable[[T], U]) -> Result[U, E]:
        """Map a successful value while preserving any failure."""
        if self.is_failure:
            return cast(Result[U, E], self)
        return Result.ok(fn(self.value))

    def map_error(self, fn: Callable[[E], F]) -> Result[T, F]:
        """Map a failure while preserving any successful value."""
        if self.is_success:
            return cast(Result[T, F], self)
        return Result.fail(fn(self.error))
