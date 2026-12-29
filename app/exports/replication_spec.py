"""Generate an agent-ready Markdown specification from observed evidence."""
from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import select

from app.database.base import Commands, MenuCrawlEdge, MenuCrawlState


def _load(value: str, fallback):
    try:
        return json.loads(value or "")
    except Exception:
        return fallback


def _cell(value) -> str:
    return str(value or "").replace("|", "\\|")


def build_replication_spec(db, path: Path) -> Path:
    states = {row.id: row for row in db.execute(select(MenuCrawlState)).scalars().all()}
    edges = list(db.execute(select(MenuCrawlEdge).order_by(
        MenuCrawlEdge.run_id, MenuCrawlEdge.from_state_id,
        MenuCrawlEdge.row_index, MenuCrawlEdge.column_index,
    )).scalars().all())
    commands = list(db.execute(select(Commands).order_by(Commands.category, Commands.id)).scalars().all())

    lines = [
        "# Agent Replication Specification",
        "",
        "> Evidence-first specification generated from the connected account's live observations.",
        "> Telegram clients render pixel sizes; RGB values are unavailable unless Telegram exposes a semantic button style.",
        "",
        "## Implementation contract",
        "",
        "- Preserve button row/column order exactly.",
        "- Use the observed callback transition graph below.",
        "- Treat DOCUMENTED-only commands as unverified until a TESTED/OBSERVED result exists.",
        "- Do not infer missing argument values or behavior from a NO_RESPONSE result.",
        "",
        f"## Commands ({len(commands)})",
        "",
        "| Category | Syntax | Safety | Test status | Observed response |",
        "|---|---|---|---|---|",
    ]
    for cmd in commands:
        response = (cmd.actual_response or "").replace("|", "\\|").replace("\n", "<br>")[:500]
        lines.append(
            f"| {cmd.category} | `{cmd.original_syntax}` | {cmd.safety_class} | "
            f"{cmd.test_status} | {response or '—'} |"
        )

    lines += ["", f"## Observed menu states ({len(states)})", ""]
    for state in states.values():
        snapshot = _load(state.snapshot_json, {})
        buttons = _load(state.buttons_json, [])
        lines += [
            f"### State {state.id}: {state.title}",
            "",
            f"- Run: `{state.run_id}`",
            f"- Depth: `{state.depth}`",
            f"- Replay path: `{state.path_json}`",
            f"- Message/media type: `{(snapshot.get('media') or {}).get('type', 'text')}`",
            f"- Keyboard rows/buttons: `{len((snapshot.get('keyboard') or {}).get('rows', []))}` / `{(snapshot.get('keyboard') or {}).get('buttons_total', 0)}`",
            f"- Entities: `{json.dumps(snapshot.get('entities', []), ensure_ascii=False)}`",
            f"- Media metadata: `{json.dumps(snapshot.get('media'), ensure_ascii=False)}`",
            f"- Reactions: `{json.dumps(snapshot.get('reactions', []), ensure_ascii=False)}`",
            "- Pixel geometry/RGB: `not exposed by MTProto; do not fabricate`",
            "",
            "**Exact text**",
            "",
            "```text",
            state.text,
            "```",
            "",
            "**Button layout**",
            "",
            "| Row | Column | Label | Type | Style | Callback/URL |",
            "|---:|---:|---|---|---|---|",
        ]
        for button in buttons:
            lines.append(
                f"| {button.get('row', 0)} | {button.get('column', 0)} | "
                f"{_cell(button.get('text', ''))} | {button.get('type', '')} | "
                f"{button.get('style', 'default/unspecified')} | `{button.get('data_ref', '')}` |"
            )
        lines += ["", "**Visual row reconstruction (logical, not pixels)**", "", "```text"]
        for row_index, row in enumerate((snapshot.get("keyboard") or {}).get("rows", [])):
            labels = " │ ".join(str(button.get("text", "")) for button in row)
            lines.append(f"row {row_index}: [ {labels} ]")
        if not (snapshot.get("keyboard") or {}).get("rows", []):
            lines.append("(no keyboard)")
        lines += ["```", ""]

    lines += ["", f"## Button transition graph ({len(edges)} edges)", ""]
    for edge in edges:
        evidence = _load(edge.error_info, {})
        analysis = evidence.get("analysis", {})
        effect = analysis.get("effect", {})
        presentation = analysis.get("presentation", {})
        verification = analysis.get("feature_verification", {})
        source = states.get(edge.from_state_id)
        destination = states.get(edge.to_state_id) if edge.to_state_id else None
        lines += [
            f"### Edge {edge.id}: {source.title if source else edge.from_state_id} → "
            f"{destination.title if destination else edge.status}",
            "",
            f"- Button: **{edge.label}**",
            f"- Position: row `{edge.row_index}`, column `{edge.column_index}`",
            f"- Type/status: `{edge.button_type}` / `{edge.status}`",
            f"- Semantic style: `{presentation.get('button_style', 'default/unspecified')}`",
            f"- Activation: click callback `{edge.data_ref}`",
            f"- Effect: `{effect.get('kind', 'not executed')}`",
            f"- Text changed: `{effect.get('text_changed', False)}`",
            f"- Keyboard changed: `{effect.get('keyboard_changed', False)}`",
            f"- Restore/navigation: `{effect.get('restore_method', '')}`",
            f"- Feature test status: `{verification.get('status', 'NOT_RUN')}`",
            f"- Feature test input: `{verification.get('test_input', '')}`",
            f"- Feature probe ID: `{verification.get('probe_id', '')}`",
            f"- Feature observed response: `{_cell(verification.get('response_text', ''))}`",
            f"- Feature intelligence: `{json.dumps(verification.get('intelligence', {}), ensure_ascii=False)}`",
            f"- Error/policy: `{evidence.get('error', '')}`",
            "",
        ]

    path.write_text("\n".join(lines), encoding="utf-8")
    return path
