"""Local integration checks. Never start a worker or mount study data."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
UI = ROOT / "gateway/ui"
LOCK = json.loads((UI / "protocols.json").read_text())
SHARED = (
    "regime*",
    "selection*",
    "trail*",
    "risklab*",
    "mirror*",
    "history*",
    "smart_rules",
)


def run(*args, cwd=ROOT, capture=False, env=None):
    print("+", *args[:3], flush=True)
    return subprocess.run(
        args,
        cwd=cwd,
        env=env,
        check=True,
        text=True,
        stdout=subprocess.PIPE if capture else None,
    ).stdout


def fingerprint(code):
    return hashlib.sha256(
        json.dumps(code, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def stage(folder):
    # Reproduce the original file bytes only inside an isolated build context.
    src = ROOT / "code"
    shared = {file for pattern in SHARED for file in src.glob(pattern + ".py")}
    code = {}
    for worker in ("p21", "p22"):
        for suffix in (".Dockerfile", ".Dockerfile.dockerignore"):
            file = src / (worker.upper() + suffix)
            shutil.copyfile(file, folder / file.name)
        for file in shared | {
            src / (worker + suffix) for suffix in (".py", "_engine.py")
        }:
            data = file.read_bytes().replace(b"\r\n", b"\n")
            if file in shared:
                data = data.replace(b"\n", b"\r\n")
            (folder / file.name).write_bytes(data)
            code[file.name] = hashlib.sha256(data).hexdigest()
        if fingerprint(code) != LOCK[worker]["code"]:
            raise ValueError(f"{worker} source mismatch, build blocked")
        print(worker, len(code), "source fingerprints verified")


def build(folder, dockerfile):
    return (
        run(
            "docker",
            "build",
            "--quiet",
            "-f",
            folder / dockerfile,
            folder,
            capture=True,
        )
        .strip()
        .splitlines()[-1]
    )


def verify_images(folder):
    endpoint = (
        os.environ.get("DOCKER_HOST")
        or run(
            "docker",
            "context",
            "inspect",
            "--format",
            "{{.Endpoints.docker.Host}}",
            capture=True,
        ).strip()
    )
    if not endpoint.startswith(("npipe:////./pipe/", "unix:///")):
        raise ValueError("Local Docker engine required")
    for worker, expected in LOCK.items():
        image = build(folder, worker.upper() + ".Dockerfile")
        raw = run(
            "docker",
            "run",
            "--rm",
            "--network=none",
            "--read-only",
            "--entrypoint",
            "python",
            image,
            "-B",
            "-c",
            f"import json,{worker}; print(json.dumps({worker}.protocol()))",
            capture=True,
        )
        actual = json.loads(raw)
        if (
            actual["sha"] != expected["sha"]
            or fingerprint(actual["code"]) != expected["code"]
        ):
            raise ValueError(f"{worker} image protocol mismatch")
        print(worker, actual["sha"])
    print("Gateway", build(ROOT / "gateway", "Dockerfile"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--images", action="store_true", help="Also build local untagged images"
    )
    parser.add_argument(
        "--exports",
        nargs=2,
        type=Path,
        metavar=("P21", "P22"),
        help="Audit two private exports outside the working tree",
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        stage(folder)
        run(
            "docker",
            "compose",
            "--env-file",
            os.devnull,
            "-f",
            "compose.paper.yaml",
            "-f",
            "compose.private.yaml",
            "config",
            "-q",
            env=dict(
                os.environ, PRIVATE_HOST="private.invalid", INGRESS_NETWORK="offline"
            ),
        )
        run(sys.executable, "-B", "-m", "unittest", "gateway.test_gateway")
        run("node", "--experimental-strip-types", "test_platform.mjs")
        npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
        run(npm, "ci", "--no-audit", "--no-fund", cwd=UI)
        run(npm, "run", "build", cwd=UI)
        if args.exports:
            for worker, file in zip(("p21", "p22"), args.exports, strict=True):
                run(sys.executable, "-B", f"code/{worker}_audit.py", file.resolve())
            run(
                "node",
                "--experimental-strip-types",
                "test_comparison.mjs",
                *(file.resolve() for file in args.exports),
            )
        if args.images:
            verify_images(folder)


if __name__ == "__main__":
    main()
