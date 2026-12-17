"""Integration check with real inputs and an ephemeral output directory only."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect
from app import create_app, password_hash
import secrets


def verify():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        batch = collect.process(
            collect.export("p21", 8780),
            collect.export("p22", 8781),
            collect.read_json(Path("/inbox/dashboard.json")),
        )
        collect.commit(folder, batch)
        path = folder / "current.json"
        original = path.read_bytes()
        bad = dict(batch, dashboard=dict(batch["dashboard"], sha256="0" * 64))
        try:
            collect.commit(folder, bad)
        except ValueError:
            pass
        else:
            raise AssertionError("accepted corrupt input")
        assert original == path.read_bytes()
        salt, pw = secrets.token_bytes(16), secrets.token_urlsafe(24)
        host = "private.example"
        origin = "https://" + host
        client = create_app((salt + password_hash(pw, salt)).hex(), host).test_client()

        def result():
            return client.get("/p24/results", base_url=origin)

        with patch.dict(collect.os.environ, P23_REPORT_DIR=tmp):
            assert result().status_code == 303
            client.post("/login", base_url=origin, headers={"Origin": origin},
                        data={"password": pw})
            assert result().json == dict(batch["summary"], stale=False, failed=False)
            (folder / "failed").touch()
            assert result().json["failed"]
            with patch("time.time", return_value=collect.time.time() + 2800):
                assert result().json["stale"]
            path.write_bytes(original[:10])
            assert result().status_code == 503
        print("Verified both archives, report integrity, login and stale states")


if __name__ == "__main__":
    verify()
