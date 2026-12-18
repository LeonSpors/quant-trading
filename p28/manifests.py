"""Stage the watchlist worker separately so existing paper accounts never restart."""

import json
from pathlib import Path
import sys
from p27.manifests import manifests


def render(base, release, data, watch):
    bundle, gateway = manifests(base, release, data)
    policy, service, deploy = bundle["items"]
    for item in bundle["items"]:
        item["metadata"]["name"] = "wallet-paper"
    labels = {"app": "wallet-paper"}
    policy["spec"]["podSelector"] = {"matchLabels": labels}
    service["spec"]["selector"] = labels
    deploy["spec"]["selector"] = {"matchLabels": labels}
    template = deploy["spec"]["template"]
    template["metadata"]["labels"] = labels
    pod = template["spec"]
    c = pod["containers"][0]
    c.update(name="wallet-paper", command=["python", "-Bu", "-m", "p28.service"])
    c["volumeMounts"] = [m for m in c["volumeMounts"] if m["name"] != "accounts"]
    pod["volumes"] = [v for v in pod["volumes"] if v["name"] != "accounts"]
    for name, path, dest in [
        ("worker", release / "p28", "/runtime/p28"),
        ("watch", watch, "/watch"),
    ]:
        pod["volumes"].append(
            dict(name=name, hostPath=dict(path=str(path), type="Directory"))
        )
        c["volumeMounts"].append(dict(name=name, mountPath=dest, readOnly=True))
    return bundle, gateway


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    base, data, watch = [Path(p).resolve(strict=True) for p in sys.argv[1:]]
    if (
        not (watch / "watch.json").is_file()
        or not (root / "gateway/ui/dist/index.html").is_file()
    ):
        raise ValueError("Incomplete staging")
    bundle, gateway = render(json.loads(base.read_text()), root, data, watch)
    for name, obj in (("wallet", bundle), ("gateway", gateway)):
        (root / (name + ".json")).write_text(json.dumps(obj, indent=2))
