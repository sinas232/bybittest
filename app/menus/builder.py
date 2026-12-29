"""Menu reconstruction engine.

Builds a logical, navigable tree from observed keyboard states. The tree is
from *observed* data, not invented — pagination/labels are derived from
actual keyboard structure.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class MenuNode:
    id: int | None = None
    name: str = ""
    parent_id: int | None = None
    level: int = 1
    order_index: int = 0
    keyboard_id: int | None = None
    buttons: list = field(default_factory=list)
    children: list = field(default_factory=list)

    def to_dict(self) -> dict:
        d = {
            "id": self.id,
            "name": self.name,
            "level": self.level,
            "order_index": self.order_index,
            "buttons": self.buttons,
            "children": [c.to_dict() for c in self.children],
        }
        return d

    def render_text(self, indent: int = 0) -> str:
        lines = ["  " * indent + ("└── " if indent else "") + self.name]
        for child in self.children:
            lines.append(child.render_text(indent + 1))
        return "\n".join(lines)


def build_tree_from_records(records: list[dict]) -> dict:
    """records: [{id, name, parent_id, level, order_index, buttons}].

    Returns a nested dict tree {name, children:[...]}.
    """
    nodes: dict[int | None, dict] = {}
    roots: list[dict] = []
    for r in records:
        node = {
            "id": r.get("id"),
            "name": r.get("name", ""),
            "level": r.get("level", 1),
            "order_index": r.get("order_index", 0),
            "buttons": r.get("buttons", []),
            "children": [],
        }
        nodes[r.get("id")] = node
    for r in records:
        node = nodes[r.get("id")]
        parent_id = r.get("parent_id")
        if parent_id is not None and parent_id in nodes:
            nodes[parent_id]["children"].append(node)
        else:
            roots.append(node)
    roots.sort(key=lambda n: (n["level"], n["order_index"]))
    for n in nodes.values():
        n["children"].sort(key=lambda c: (c["level"], c["order_index"]))
    return {"name": "Main Menu", "children": roots}


def menu_tree_to_text(tree: dict, indent: int = 0) -> str:
    arrows = ["", "├── ", "└── "]
    lines = []
    if indent > 0:
        lines.append("  " * (indent - 1) + "└── " + tree.get("name", ""))
    else:
        lines.append(tree.get("name", "Main Menu"))
    for i, child in enumerate(tree.get("children", [])):
        lines.append("  " * indent + arrows[1 if i < len(tree["children"]) - 1 else 2] + child.get("name", ""))
        if child.get("children"):
            lines.append(menu_tree_to_text(child, indent + 1))
    return "\n".join(lines)


def buttons_from_keyboard(keyboard: dict) -> list[dict]:
    """Normalize a keyboard into flat button dicts for a menu node."""
    if not keyboard:
        return []
    flat = keyboard.get("flat")
    if flat:
        return flat
    rows = keyboard.get("rows") or []
    out = []
    for row in rows:
        for btn in row:
            out.append(btn)
    return out
