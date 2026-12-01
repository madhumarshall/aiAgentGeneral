from forgeai.agent.context import build_context, project_instructions
from forgeai.config import Settings
from forgeai.memory import MemoryStore
from forgeai.tools.undo import UndoStore


def test_memory_add_dedupe_forget(tmp_path):
    m = MemoryStore()
    m.add("prefer pytest", str(tmp_path), "workspace")
    m.add("prefer pytest", str(tmp_path), "workspace")
    items = m.list(str(tmp_path))
    assert len(items) == 1
    assert "prefer pytest" in m.block(str(tmp_path))
    m.forget(items[0]["id"] if isinstance(items[0], dict) else items[0].id)
    assert not m.list(str(tmp_path))


def test_project_instructions_in_context(tmp_path):
    (tmp_path / "AGENTS.md").write_text("Use tabs.")
    assert "Use tabs" in project_instructions(tmp_path)
    assert "Use tabs" in build_context(tmp_path, Settings(), MemoryStore())


def test_undo_restores_and_removes(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("old")
    u = UndoStore(tmp_path, root=tmp_path / "_undo")
    u.record("edit_file", [f])
    f.write_text("new")
    new = tmp_path / "b.txt"
    u.record("write_file", [new])
    new.write_text("x")
    u.undo_last()
    assert not new.exists()
    u.undo_last()
    assert f.read_text() == "old"
    assert u.undo_last() is None
