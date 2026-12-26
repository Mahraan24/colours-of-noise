import os
import tempfile
import pytest
import utils.preset_manager as pm


@pytest.fixture
def presets_file(tmp_path, monkeypatch):
    """Point PRESETS_FILE at a temporary file so tests don't touch the real presets.json."""
    f = tmp_path / "presets.json"
    monkeypatch.setattr(pm, "PRESETS_FILE", str(f))
    return str(f)


@pytest.fixture
def temp_max_presets(monkeypatch):
    """Lower max_presets to 3 for limit tests."""
    import config as cg
    monkeypatch.setattr(cg, "max_presets", 3)
