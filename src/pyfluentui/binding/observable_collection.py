"""ObservableCollection emitting collection_changed notifications."""

from __future__ import annotations

from typing import Generic, Iterable, Iterator, TypeVar, overload

from pyfluentui.events.event import Event
from pyfluentui.events.event_args import CollectionChangedEventArgs

T = TypeVar("T")


class ObservableCollection(Generic[T]):
    """Mutable sequence notifying bound UI controls when items are added, removed, or reset."""

    collection_changed: Event[CollectionChangedEventArgs] = Event()

    def __init__(self, items: Iterable[T] | None = None) -> None:
        self._items: list[T] = list(items) if items is not None else []

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[T]:
        return iter(self._items)

    def __contains__(self, item: object) -> bool:
        return item in self._items

    @overload
    def __getitem__(self, index: int) -> T: ...

    @overload
    def __getitem__(self, index: slice) -> list[T]: ...

    def __getitem__(self, index: int | slice) -> T | list[T]:
        return self._items[index]

    def __setitem__(self, index: int, value: T) -> None:
        old = self._items[index]
        self._items[index] = value
        self.collection_changed(
            CollectionChangedEventArgs(
                action="replace", new_items=[value], old_items=[old], new_index=index, old_index=index
            )
        )

    def append(self, item: T) -> None:
        idx = len(self._items)
        self._items.append(item)
        self.collection_changed(
            CollectionChangedEventArgs(action="add", new_items=[item], new_index=idx)
        )

    def extend(self, items: Iterable[T]) -> None:
        added = list(items)
        if not added:
            return
        start = len(self._items)
        self._items.extend(added)
        self.collection_changed(
            CollectionChangedEventArgs(action="add", new_items=added, new_index=start)
        )

    def insert(self, index: int, item: T) -> None:
        self._items.insert(index, item)
        self.collection_changed(
            CollectionChangedEventArgs(action="add", new_items=[item], new_index=index)
        )

    def remove(self, item: T) -> None:
        idx = self._items.index(item)
        self._items.pop(idx)
        self.collection_changed(
            CollectionChangedEventArgs(action="remove", old_items=[item], old_index=idx)
        )

    def pop(self, index: int = -1) -> T:
        if index < 0:
            index = len(self._items) + index
        item = self._items.pop(index)
        self.collection_changed(
            CollectionChangedEventArgs(action="remove", old_items=[item], old_index=index)
        )
        return item

    def clear(self) -> None:
        old = list(self._items)
        self._items.clear()
        self.collection_changed(CollectionChangedEventArgs(action="reset", old_items=old))

    def replace_all(self, items: Iterable[T]) -> None:
        old = list(self._items)
        self._items = list(items)
        self.collection_changed(
            CollectionChangedEventArgs(action="reset", new_items=list(self._items), old_items=old)
        )

    def index(self, item: T) -> int:
        return self._items.index(item)

    def __repr__(self) -> str:
        return f"ObservableCollection({self._items!r})"
