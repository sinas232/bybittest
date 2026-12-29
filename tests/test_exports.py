"""Export tests — incl. a no-secrets check."""
from __future__ import annotations

import json
import zipfile

from app.database import crud


def _seed(isolated_db):
    from app.discovery.collector import seed_database
    seed_database(isolated_db)
    # add a message + keyboard so archives have content
    msg = crud.add_message(isolated_db, None, "bot", "test response",
                           [{"type": "bold", "offset": 0, "length": 4}],
                           "photo", "", telegram_message_id=111)
    crud.add_keyboard_structure(isolated_db, msg.id, [[{"text": "Menu", "type": "url", "data_ref": "https://example.com"}]])


def test_export_json_structure(isolated_db, tmp_path):
    from app.exports.exporter import export_json
    _seed(isolated_db)
    path = export_json(isolated_db, tmp_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["stats"]["commands"] >= 50
    assert any(c["command_key"] for c in data["commands"])
    assert "exported_at" in data
    assert "export_full.json" in path.name or path.exists()


def test_export_csv_files(isolated_db, tmp_path):
    from app.exports.exporter import export_csv
    _seed(isolated_db)
    paths = export_csv(isolated_db, tmp_path)
    assert "commands" in paths and "test_results" in paths and "errors" in paths
    for p in paths.values():
        assert p.exists()
        content = p.read_text(encoding="utf-8-sig")
        assert content.count("\n") >= 1


def test_export_html(isolated_db, tmp_path):
    from app.exports.exporter import export_html
    _seed(isolated_db)
    path = export_html(isolated_db, tmp_path)
    doc = path.read_text(encoding="utf-8")
    assert "<html" in doc.lower()
    assert "test_command" in doc or "دستور" in doc


def test_export_zip_packages(isolated_db, tmp_path):
    from app.exports.exporter import export_zip
    _seed(isolated_db)
    path = export_zip(isolated_db, tmp_path)
    assert path.exists()
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        assert "README.txt" in names
        assert "export_full.json" in names
        assert "report.html" in names
        assert "AGENT_REPLICATION_SPEC.md" in names
        assert "commands.csv" in names
        assert "menu_states.csv" in names
        assert "menu_edges.csv" in names


def test_export_contains_no_secrets(isolated_db, tmp_path):
    from app.exports.exporter import export_zip
    _seed(isolated_db)
    path = export_zip(isolated_db, tmp_path)
    with zipfile.ZipFile(path) as zf:
        for name in zf.namelist():
            content = zf.read(name).decode("utf-8", errors="replace")
            assert "test-secret-key" not in content
            assert "not-real-token" not in content
            assert "1Bg" not in content  # telethon session-string prefix
