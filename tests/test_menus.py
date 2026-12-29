"""Menu reconstruction tests."""
from __future__ import annotations

from app.menus.builder import build_tree_from_records, menu_tree_to_text
from app.database import crud


def test_build_tree_from_records():
    records = [
        {"id": 1, "name": "Main", "parent_id": None, "level": 1, "order_index": 0, "buttons": []},
        {"id": 2, "name": "Account", "parent_id": 1, "level": 2, "order_index": 0, "buttons": []},
        {"id": 3, "name": "Messages", "parent_id": 1, "level": 2, "order_index": 1, "buttons": []},
        {"id": 4, "name": "Profile", "parent_id": 2, "level": 3, "order_index": 0, "buttons": []},
    ]
    tree = build_tree_from_records(records)
    assert tree["name"] == "Main Menu"
    assert len(tree["children"]) == 1
    main = tree["children"][0]
    assert main["name"] == "Main"
    assert [c["name"] for c in main["children"]] == ["Account", "Messages"]
    account = main["children"][0]
    assert account["children"][0]["name"] == "Profile"


def test_menu_tree_to_text_renders_nesting():
    records = [
        {"id": 1, "name": "Main", "parent_id": None, "level": 1, "order_index": 0, "buttons": []},
        {"id": 2, "name": "Account", "parent_id": 1, "level": 2, "order_index": 0, "buttons": []},
        {"id": 3, "name": "Messages", "parent_id": 1, "level": 2, "order_index": 1, "buttons": []},
    ]
    tree = build_tree_from_records(records)
    text = menu_tree_to_text(tree)
    assert "Main" in text
    assert "Account" in text
    assert "Messages" in text


def test_menu_nodes_in_db(isolated_db):
    parent = crud.add_menu_node(isolated_db, "Main Menu", parent_id=None, level=1, order_index=0)
    child = crud.add_menu_node(isolated_db, "Account", parent_id=parent.id, level=2, order_index=0)
    mains = crud.list_menus(isolated_db, parent_id=None)
    children = crud.list_menus(isolated_db, parent_id=parent.id)
    assert any(m.id == parent.id for m in mains)
    assert any(m.id == child.id for m in children)
