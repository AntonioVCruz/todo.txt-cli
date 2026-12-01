"""Build an offline Windows desktop testing ZIP from HEAD and a pinned runtime."""
import hashlib
import io
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "artifacts/desktop-package"
NAME = "todo-cli-desktop-win64"
RUNTIME_NAME = "MinGit-2.56.1.2-64-bit.zip"
RUNTIME_SHA256 = "e9a9cad9be796c049d2bf709aadb728d85615011675b8e0c67548bda66f30d28"
RUNTIME_URL = "https://github.com/git-for-windows/git/releases/download/v2.56.1.windows.2/" + RUNTIME_NAME
SDK_REVISION = "f68b4e1609a0e7e6e3d086949870ee931ed53320"
BUILD_TOOLS = {
    "make.exe": "91b7e155590d59db22e5eb0a3ffeec6350149f70f9ed2c242d133e584eb72fee",
    "chmod.exe": "b3823b66a0fdaee5e23115807e11697e829fb633b2a859865823d8ca0c26861d",
}


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    runtime = OUT / "downloads" / RUNTIME_NAME
    if not runtime.exists() or sha256(runtime) != RUNTIME_SHA256:
        raise SystemExit(f"Download {RUNTIME_URL} to {runtime}; SHA256 must be {RUNTIME_SHA256}")
    for name, digest in BUILD_TOOLS.items():
        path = OUT / "downloads" / name
        if not path.exists() or sha256(path) != digest:
            raise SystemExit(f"Download https://raw.githubusercontent.com/git-for-windows/git-sdk-64/{SDK_REVISION}/usr/bin/{name} to {path}; SHA256 must be {digest}")
    package = Path(tempfile.mkdtemp(prefix="build-", dir=OUT)) / NAME
    # Never erase or reuse a potentially populated test installation.
    package.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(runtime) as archive:
        archive.extractall(package / "runtime")
    # MinGit ships GNU Bash as sh.exe. An identical copy named bash.exe selects
    # Bash's normal interactive behavior, rather than sh compatibility mode.
    shutil.copyfile(package / "runtime/usr/bin/sh.exe", package / "runtime/usr/bin/bash.exe")
    for name in BUILD_TOOLS:
        shutil.copyfile(OUT / "downloads" / name, package / "runtime/usr/bin" / name)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    version = subprocess.check_output(["git", "describe", "--tags", "--always"], cwd=ROOT, text=True).strip().removeprefix("v")
    origin = subprocess.check_output(["git", "remote", "get-url", "origin"], cwd=ROOT, text=True).strip()
    match = re.fullmatch(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?", origin)
    repository = match.group(1) if match else "todotxt/todo.txt-cli"
    source = subprocess.check_output(["git", "-c", "core.autocrlf=false", "archive", "--format=zip", "HEAD"], cwd=ROOT)
    with zipfile.ZipFile(io.BytesIO(source)) as archive:
        archive.extractall(package / "app")
    (package / "app/VERSION-FILE").write_text(f'VERSION="{version}"\n', encoding="utf-8", newline="\n")
    for template in (HERE / "files").iterdir():
        text = template.read_text(encoding="utf-8")
        (package / template.name).write_text(text, encoding="utf-8", newline="\r\n" if template.suffix == ".cmd" else "\n")
    shutil.copytree(ROOT / "e2e/windows", package / "e2e/windows")
    for folder in ("data", "tmp", "actions"):
        (package / folder).mkdir()
        (package / folder / ".keep").touch()
    for filename in ("todo.txt", "done.txt", "report.txt"):
        (package / "data" / filename).touch()
    metadata = {
        "name": NAME,
        "architecture": "Windows x86_64",
        "project_commit": commit,
        "project_version": version,
        "project_source": f"https://github.com/{repository}/tree/{commit}",
        "runtime_url": RUNTIME_URL,
        "runtime_sha256": RUNTIME_SHA256,
        "runtime_change": "Byte-identical copy of usr/bin/sh.exe as usr/bin/bash.exe; original retained.",
        "build_tools_sdk_revision": SDK_REVISION,
        "build_tools_sha256": BUILD_TOOLS,
        "harness_sha256": {p.relative_to(ROOT).as_posix(): sha256(p) for folder in (ROOT / "e2e/windows", HERE) for p in sorted(folder.rglob("*")) if p.is_file() and "__pycache__" not in p.parts},
    }
    (package / "BUILD-INFO.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    environment = os.environ.copy()
    environment["PATH"] = str(package / "runtime/usr/bin") + os.pathsep + environment.get("SystemRoot", "C:\\Windows") + "\\System32"
    environment.pop("BASH_ENV", None)
    environment.pop("ENV", None)
    subprocess.run([str(package / "runtime/usr/bin/bash.exe"), "--noprofile", "--norc", str(package / "e2e/windows/install-todo.sh"), "install"], cwd=package, env=environment, check=True)
    files = sorted(p for p in package.rglob("*") if p.is_file())
    (package / "FILES.sha256").write_text("".join(f"{sha256(p)}  {p.relative_to(package).as_posix()}\n" for p in files), encoding="utf-8")
    destination = OUT / (NAME + "-phase2.zip")
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(package.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(package.parent).as_posix())
    (OUT / (destination.name + ".sha256")).write_text(f"{sha256(destination)}  {destination.name}\n", encoding="utf-8")
    print(f"Built {destination} ({destination.stat().st_size:,} bytes)")
    print(f"SHA256 {sha256(destination)}")


if __name__ == "__main__":
    main()
