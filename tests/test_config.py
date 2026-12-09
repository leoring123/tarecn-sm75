from tarecn.config import load_config


def test_loads_config_outside_d_drive(tmp_path):
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "tarecn.toml").write_text(
        "[general]\nbackend = \"http\"\nvram_budget = \"12gb\"\n"
        "[server]\nhost = \"0.0.0.0\"\nport = 9000\n",
        encoding="utf-8",
    )
    config = load_config(tmp_path)
    assert config.backend == "http"
    assert config.vram_budget == "12gb"
    assert config.server_host == "0.0.0.0"
    assert config.server_port == 9000


def test_defaults_without_config_file(tmp_path):
    config = load_config(tmp_path)
    assert config.backend == "cli"
    assert config.server_port == 8765
