from app import main


def test_database_path_honours_explicit_environment_override(monkeypatch, tmp_path):
    configured = tmp_path / "configured" / "proofpath.sqlite3"
    monkeypatch.setenv("PROOFPATH_DB_PATH", str(configured))
    assert main._default_db_path() == configured


def test_database_path_uses_writable_project_data_directory(monkeypatch, tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    monkeypatch.setattr(main, "ROOT", tmp_path)
    monkeypatch.delenv("PROOFPATH_DB_PATH", raising=False)
    monkeypatch.setattr(main.os, "access", lambda _path, _mode: True)
    assert main._default_db_path() == data_dir / "proofpath.sqlite3"


def test_database_path_uses_user_data_directory_when_project_is_read_only(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "ROOT", tmp_path / "site-packages")
    monkeypatch.delenv("PROOFPATH_DB_PATH", raising=False)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "user-data"))
    monkeypatch.setattr(main.os, "access", lambda _path, _mode: False)
    assert main._default_db_path() == tmp_path / "user-data" / "proofpath" / "proofpath.sqlite3"
