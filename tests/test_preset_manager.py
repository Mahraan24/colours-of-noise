import pytest
from utils.preset_manager import save, load, delete


def test_save_and_load_roundtrip(presets_file):
    data = {
        "white": 0.2,
        "pink": 0.3,
        "brown": 0.5,
        "volume": 0.6,
        "timer": 5,
    }
    ok, msg = save("my preset", data)
    assert ok is True
    assert "saved" in msg.lower()

    loaded = load()
    assert "my preset" in loaded
    assert loaded["my preset"] == data


def test_duplicate_preset_is_rejected(presets_file):
    data = {"white": 1, "pink": 0, "brown": 0, "volume": 0.5, "timer": 0}
    assert save("dup", data)[0] is True

    ok, msg = save("dup", data)
    assert ok is False
    assert "already exists" in msg.lower()


def test_delete_preset(presets_file):
    data = {"white": 1, "pink": 0, "brown": 0, "volume": 0.5, "timer": 0}
    save("todelete", data)
    assert "todelete" in load()

    ok, msg = delete("todelete")
    assert ok is True
    assert "deleted" in msg.lower()
    assert "todelete" not in load()


def test_delete_missing_preset(presets_file):
    ok, msg = delete("nonexistent")
    assert ok is False


def test_load_missing_file_returns_empty(tmp_path, monkeypatch):
    import utils.preset_manager as pm
    f = tmp_path / "nope.json"
    monkeypatch.setattr(pm, "PRESETS_FILE", str(f))
    assert load() == {}


def test_load_corrupt_json_returns_empty(tmp_path, monkeypatch):
    import utils.preset_manager as pm
    f = tmp_path / "bad.json"
    f.write_text("{ not valid json ")
    monkeypatch.setattr(pm, "PRESETS_FILE", str(f))
    assert load() == {}


def test_max_presets_limit_enforced(presets_file, temp_max_presets):
    base = {"white": 1, "pink": 0, "brown": 0, "volume": 0.5, "timer": 0}
    for i in range(3):
        assert save(f"preset {i}", base)[0] is True

    ok, msg = save("preset 4", base)
    assert ok is False
    assert "maximum" in msg.lower()

    assert len(load()) == 3
