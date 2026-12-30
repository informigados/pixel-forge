"""Build the Linux DEB or macOS DMG on its target platform."""
import hashlib
from importlib.metadata import distribution
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import sysconfig
from tempfile import TemporaryDirectory

from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
APP_ID = "com.informigados.pixelforge"


def copy_runtime_resources(staging, desktop):
    static = staging / "static"
    static.mkdir()
    for name in ("index.html", "manifest.webmanifest"):
        shutil.copy2(ROOT / "static" / name, static / name)
    for name in ("images", "styles", "vendor"):
        shutil.copytree(ROOT / "static" / name, static / name)

    notices = staging / "licenses"
    notices.mkdir()
    for name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
        shutil.copy2(ROOT / name, notices / name)
    for directory in (Path(sys.base_prefix), Path(sysconfig.get_path("stdlib"))):
        python_license = directory / "LICENSE.txt"
        if python_license.is_file():
            shutil.copy2(python_license, notices / "Python-LICENSE.txt")
            break

    pending = [Requirement(line) for line in (ROOT / "requirements.txt").read_text().splitlines() if line.strip()]
    if desktop:
        pending.append(Requirement("pywebview"))
    seen = set()
    while pending:
        requirement = pending.pop()
        if requirement.marker and not requirement.marker.evaluate({"extra": ""}):
            continue
        package = distribution(requirement.name)
        name = package.metadata["Name"]
        if name in seen:
            continue
        seen.add(name)
        pending.extend(Requirement(item) for item in package.requires or ())
        for file in package.files or ():
            if ".." in file.parts or not any(word in file.name.lower() for word in ("license", "copying", "notice")):
                continue
            abstract_path = Path(package.locate_file(file))
            if abstract_path.is_file():
                target = notices / name / file
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(abstract_path, target)
    return [(str(static), "static"), (str(notices), "licenses")]


def build_bundle(staging, version, macos):
    name = "Pixel Forge" if macos else "pixel-forge"
    command = [
        sys.executable, "-m", "PyInstaller.utils.cliutils.makespec", "--name", name,
        "--specpath", str(staging), "--paths", str(ROOT), "--noupx",
        "--hidden-import", "app.main",
    ]
    for source, destination in copy_runtime_resources(staging, macos):
        command += ["--add-data", f"{source}:{destination}"]
    for package in ("uvicorn", "websockets", "PIL"):
        command += ["--collect-all", package]
    for package in ("fastapi", "starlette", "opentelemetry-api"):
        command += ["--copy-metadata", package]
    if macos:
        command += [
            "--windowed", "--osx-bundle-identifier", APP_ID,
            "--icon", str(ROOT / "static/images/icon-512.png"),
            "--hidden-import", "webview.platforms.cocoa", "--collect-all", "webview",
        ]
    subprocess.run(command + [str(ROOT / "start.py")], cwd=ROOT, check=True)
    spec = staging / f"{name}.spec"
    if macos:
        source = spec.read_text(encoding="utf-8")
        needle = f"bundle_identifier={APP_ID!r},"
        if needle not in source:
            raise RuntimeError("PyInstaller did not create a macOS bundle")
        spec.write_text(source.replace(needle, f"{needle}\n    version={version!r},"), encoding="utf-8")
    bundles = staging / "bundles"
    subprocess.run([
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
        "--distpath", str(bundles), "--workpath", str(staging / "work"), str(spec),
    ], cwd=ROOT, check=True)
    return bundles / (f"{name}.app" if macos else name)


def package_linux(staging, bundle, version):
    architecture = subprocess.check_output(["dpkg", "--print-architecture"], text=True).strip()
    tree = staging / "deb"
    shutil.copytree(bundle, tree / "opt/pixel-forge", symlinks=True)
    binaries = tree / "usr/bin"
    binaries.mkdir(parents=True)
    (binaries / "pixel-forge").symlink_to("/opt/pixel-forge/pixel-forge")
    icons = tree / "usr/share/icons/hicolor/512x512/apps"
    icons.mkdir(parents=True)
    shutil.copy2(ROOT / "static/images/icon-512.png", icons / "pixel-forge.png")
    applications = tree / "usr/share/applications"
    applications.mkdir(parents=True)
    shutil.copy2(ROOT / "installer/pixel-forge.desktop", applications)
    control = tree / "DEBIAN"
    control.mkdir()
    (control / "control").write_text(
        f"Package: pixel-forge\nVersion: {version}\nArchitecture: {architecture}\n"
        "Maintainer: INformigados <contato@informigados.com.br>\n"
        "Section: graphics\nPriority: optional\n"
        "Depends: libc6 (>= 2.35), ffmpeg, xdg-utils, zenity\n"
        "Description: Local image and video conversion workspace\n", encoding="utf-8",
    )
    output = DIST / f"PixelForge-{version}-linux-{architecture}.deb"
    subprocess.run(["dpkg-deb", "--root-owner-group", "--build", str(tree), str(output)], check=True)
    return output


def package_macos(staging, bundle, version):
    volume = staging / "volume"
    volume.mkdir()
    subprocess.run(["ditto", str(bundle), str(volume / bundle.name)], check=True)
    (volume / "Applications").symlink_to("/Applications", target_is_directory=True)
    output = DIST / f"PixelForge-{version}-macos-{platform.machine()}.dmg"
    subprocess.run([
        "hdiutil", "create", "-ov", "-volname", "Pixel Forge", "-srcfolder", str(volume),
        "-format", "UDZO", str(output),
    ], check=True)
    return output


def main():
    macos = sys.platform == "darwin"
    if not (macos or sys.platform == "linux"):
        raise SystemExit("Build this package on Linux or macOS.")
    version = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
    DIST.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="pixel-forge-build-") as temporary:
        staging = Path(temporary)
        bundle = build_bundle(staging, version, macos)
        package = package_macos if macos else package_linux
        output = package(staging, bundle, version)
    with output.open("rb") as stream:
        checksum = hashlib.file_digest(stream, "sha256").hexdigest()
    output.with_suffix(output.suffix + ".sha256").write_text(f"{checksum}  {output.name}\n", encoding="ascii")


if __name__ == "__main__":
    main()
