"""Render a paper-only rollout beside the current gateway, without touching studies."""

import json
import sys
from pathlib import Path


def manifests(gateway, release, data):
    name = "paper-engine"
    meta = {"namespace": "quant", "name": name}
    labels = {"app": name}
    selector = {"matchLabels": labels}
    template = gateway["spec"]["template"]["spec"]
    base = template["containers"][0]
    assert gateway["metadata"]["name"] == "gateway" and "@sha256:" in base["image"]
    assert template["nodeSelector"]["kubernetes.io/hostname"]
    service = dict(
        apiVersion="v1",
        kind="Service",
        metadata=meta,
        spec=dict(selector=labels, ports=[dict(port=8790, targetPort=8790)]),
    )
    policy = dict(
        apiVersion="networking.k8s.io/v1",
        kind="NetworkPolicy",
        metadata=meta,
        spec=dict(
            podSelector=selector,
            policyTypes=["Ingress"],
            ingress=[
                {
                    "from": [{"podSelector": {"matchLabels": {"app": "gateway"}}}],
                    "ports": [dict(protocol="TCP", port=8790)],
                }
            ],
        ),
    )
    engine = dict(
        apiVersion="apps/v1",
        kind="Deployment",
        metadata=meta,
        spec=dict(
            replicas=1,
            strategy={"type": "Recreate"},
            selector=selector,
            template=dict(
                metadata=dict(labels=labels),
                spec=dict(
                    nodeSelector=template["nodeSelector"],
                    automountServiceAccountToken=False,
                    enableServiceLinks=False,
                    securityContext=template["securityContext"],
                    volumes=[
                        dict(
                            name="code",
                            hostPath=dict(path=str(release / "p27"), type="Directory"),
                        ),
                        dict(
                            name="data", hostPath=dict(path=str(data), type="Directory")
                        ),
                        dict(
                            name="accounts",
                            secret=dict(
                                secretName="paper-observers",
                                optional=True,
                                defaultMode=292,
                                items=[
                                    dict(key=k, path=k)
                                    for k in ("key", "secret", "address")
                                ],
                            ),
                        ),
                    ],
                    containers=[
                        dict(
                            name=name,
                            image=base["image"],
                            imagePullPolicy="Never",
                            command=["python", "-Bu", "-m", "p27.service"],
                            workingDir="/runtime",
                            securityContext=base["securityContext"],
                            resources=dict(
                                requests=dict(cpu="50m", memory="64Mi"),
                                limits=dict(cpu="500m", memory="256Mi"),
                            ),
                            ports=[dict(containerPort=8790)],
                            readinessProbe=dict(
                                httpGet=dict(path="/paper", port=8790),
                                periodSeconds=10,
                                timeoutSeconds=4,
                            ),
                            volumeMounts=[
                                dict(
                                    name="code", mountPath="/runtime/p27", readOnly=True
                                ),
                                dict(name="data", mountPath="/data"),
                                dict(
                                    name="accounts",
                                    mountPath="/run/accounts",
                                    readOnly=True,
                                ),
                            ],
                        )
                    ],
                ),
            ),
        ),
    )
    template["volumes"].append(
        dict(
            name="release",
            hostPath=dict(path=str(release / "gateway"), type="Directory"),
        )
    )
    base["volumeMounts"].append(dict(name="release", mountPath="/app", readOnly=True))
    return dict(apiVersion="v1", kind="List", items=[policy, service, engine]), gateway


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    data = Path(sys.argv[2]).resolve(strict=True)
    for path in ["gateway/ui/dist/index.html", "gateway/app.py", "p27/service.py"]:
        assert (root / path).is_file()
    engine, gateway = manifests(json.loads(Path(sys.argv[1]).read_text()), root, data)
    for name, obj in (("engine", engine), ("gateway", gateway)):
        (root / (name + ".json")).write_text(json.dumps(obj, indent=2))
