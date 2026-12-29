"""Generic client-side pagination helper."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Page:
    items: list
    page: int
    per_page: int
    total: int

    @property
    def total_pages(self) -> int:
        return max(1, (self.total + self.per_page - 1) // self.per_page)

    @property
    def has_prev(self) -> bool:
        return self.page > 1

    @property
    def has_next(self) -> bool:
        return self.page < self.total_pages


def paginate(items: list, page: int, per_page: int) -> Page:
    total = len(items)
    page = max(1, min(page, max(1, (total + per_page - 1) // per_page)))
    start = (page - 1) * per_page
    return Page(items=items[start:start + per_page], page=page,
                 per_page=per_page, total=total)
