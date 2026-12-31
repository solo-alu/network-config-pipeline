import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

from sanitize import sanitize  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIGS = sorted((ROOT / "configs").glob("*.cfg"))


def test_committed_configs_are_sanitized():
    assert CONFIGS, "expected sanitized configs in configs/"
    for cfg in CONFIGS:
        text = cfg.read_text()
        assert sanitize(text) == text, f"{cfg.name} is not fully sanitized"
