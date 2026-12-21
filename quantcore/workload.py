"""Generate the private K3s deployment from a pinned runtime and release directory."""

import json
import re
import sys


def deployment(name, module, revision, image, mounts):
    if not re.fullmatch("[0-9a-f]{40}", revision) or not re.fullmatch(
            r"[a-z0-9./-]+@sha256:[a-f0-9]{64}", image):
        raise ValueError("unverified release")
    labels = {"app": name}
    volumes, paths = [], []
    for key, path, dest, readonly in [
        ("code", "/srv/quant/releases/" + revision, "/release", True), *mounts
    ]:
        volumes.append(dict(name=key, hostPath=dict(path=path, type="Directory")))
        paths.append(dict(name=key, mountPath=dest, readOnly=readonly))
    volumes.append(dict(name="temp", emptyDir=dict(sizeLimit="32Mi")))
    paths.append(dict(name="temp", mountPath="/tmp"))
    probe = dict(command=["python", "-c",
                          "import os,time; assert time.time()-os.stat('/tmp/heartbeat').st_mtime<45"])
    worker = dict(name=name, image=image, imagePullPolicy="Never", workingDir="/release",
                  command=["python", "-B", "-m", module], volumeMounts=paths,
                  readinessProbe={"exec": probe, "periodSeconds": 10},
                  securityContext=dict(readOnlyRootFilesystem=True, allowPrivilegeEscalation=False,
                                       capabilities=dict(drop=["ALL"])),
                  resources=dict(requests=dict(cpu="50m", memory="64Mi"),
                                 limits=dict(cpu="750m", memory="512Mi")))
    pod = dict(automountServiceAccountToken=False, enableServiceLinks=False,
               securityContext=dict(runAsNonRoot=True, runAsUser=10001, runAsGroup=10001,
                                    seccompProfile=dict(type="RuntimeDefault")),
               containers=[worker], volumes=volumes)
    return dict(apiVersion="apps/v1", kind="Deployment", metadata=dict(namespace="quant", name=name),
                spec=dict(replicas=1, strategy=dict(type="Recreate"), selector=dict(matchLabels=labels),
                          template=dict(metadata=dict(labels=labels), spec=pod)))


if __name__ == "__main__":
    print(json.dumps(deployment("paper-history", "quantcore.collector", *sys.argv[1:], [
        ("source", "/srv/quant/live/p36", "/legacy", True),
        ("history", "/srv/quant/live/paper-history", "/data", False),
    ])))
