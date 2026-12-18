"""Exercise restart and kill handling on an isolated copy of real paper state."""

import json
import sys
import tempfile
from pathlib import Path
from .portfolio import Engine, position, apply_quote
from .replay import reader


def rehearse(source):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "tracking.sqlite"
        src = reader(source)
        first = Engine(path)
        src.backup(first.db)
        src.close()
        assert first.db.execute("pragma integrity_check").fetchone() == ("ok",)
        original = first.load("state")
        assert original["paper"] and original["stamp"]
        first.db.close()
        engine = Engine(path)
        assert original == engine.s
        count = 0
        for p in engine.s["items"]:
            for a in p["legs"] + p["bench"] + p.get("lab", []):
                if position(a):
                    count += 1
                # A duplicate timestamp must be ignored before decoding its payload.
                apply_quote(
                    a,
                    {a["market"]: (a["stamp"], None)} if a.get("market") else {},
                    {},
                    {},
                    False,
                )
        assert engine.s == original
        engine.change(dict(id="all", halt=True, revision=original["revision"]))
        engine.db.close()
        restored = Engine(path)
        assert restored.s["halt"]
        for p in restored.s["items"]:
            for a in p["legs"] + p["bench"] + p.get("lab", []):
                if position(a):
                    assert (
                        a["pending"] == "sell" if a["spot"] else a["position"]["exit"]
                    )
                    assert a["cash"] and a["equity"]
                else:
                    assert not a["pending"]
        assert restored.db.execute("select count(*) from journal").fetchone()[0] >= 1
        restored.db.close()
        return dict(
            open=count, portfolios=len(original["items"]), stamp=original["stamp"]
        )


if __name__ == "__main__":
    print(json.dumps(rehearse(Path(sys.argv[1]))))
