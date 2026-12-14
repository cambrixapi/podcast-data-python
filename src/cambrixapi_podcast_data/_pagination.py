from __future__ import annotations

from typing import Any, Callable, Dict, Generic, Iterator, List, Mapping, Optional, TypeVar, cast

Item = TypeVar("Item")
Meta = TypeVar("Meta")


class Page(Generic[Item, Meta]):
    """One page of results. Iterate it to walk every item across this page and the ones after it."""

    data: List[Item]
    meta: Meta

    def __init__(
        self,
        body: Dict[str, Any],
        fetch_page: Callable[[Optional[str]], Dict[str, Any]],
        cursor: Optional[str] = None,
    ) -> None:
        self.data = body["data"]
        self.meta = body["meta"]
        self._fetch_page = fetch_page
        self._cursor = cursor

    def has_next_page(self) -> bool:
        meta = cast(Mapping[str, Any], self.meta)
        cursor = meta.get("next_cursor")
        return bool(meta.get("has_more")) and cursor is not None and cursor != self._cursor

    def next_page(self) -> "Page[Item, Meta]":
        if not self.has_next_page():
            raise ValueError("No more pages: check has_next_page() first.")
        cursor = cast(Mapping[str, Any], self.meta).get("next_cursor")
        return Page(self._fetch_page(cursor), self._fetch_page, cursor)

    def iter_pages(self) -> Iterator["Page[Item, Meta]"]:
        page: Page[Item, Meta] = self
        yield page
        while page.has_next_page():
            page = page.next_page()
            yield page

    def auto_paging_iter(self) -> Iterator[Item]:
        for page in self.iter_pages():
            yield from page.data

    def __iter__(self) -> Iterator[Item]:
        return self.auto_paging_iter()

    def to_dict(self) -> Dict[str, Any]:
        return {"data": self.data, "meta": self.meta}

    def __repr__(self) -> str:
        return f"Page(data=<{len(self.data)} items>, meta={self.meta!r})"
