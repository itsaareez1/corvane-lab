import sync


def test_digest_is_stable(tmp_path):
    p = tmp_path / "a.csv"
    p.write_text("ref,status\nCV-1,delivered\n")
    assert sync.file_digest(p) == sync.file_digest(p)


def test_password_default(monkeypatch):
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    assert sync.db_password() == "wmssync-dev"
