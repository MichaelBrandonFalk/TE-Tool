#!/usr/bin/env python3
"""Generate the TE Tool manifest after the tested release assets are public."""

import argparse
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
REPO = "MichaelBrandonFalk/TE-Tool"
PACKAGES = (
    ("macos", "arm64", "zip", "macOS-Apple-Silicon.zip"),
    ("windows", "x64", "exe", "Windows-x64-Setup.exe"),
    ("linux", "x64", "deb", "Linux-Mint-amd64.deb"),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checksums", type=Path, help="SHA-256 output for the three verified files")
    args = parser.parse_args()
    version = (ROOT / "VERSION").read_text().strip()
    if not re.fullmatch(r"(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}", version) or version == "0.0.0":
        parser.error("VERSION must contain a nonzero MAJOR.MINOR.PATCH release version")

    checksums = {}
    for line in args.checksums.read_text().splitlines():
        digest, file = line.split(maxsplit=1)
        checksums[Path(file.strip()).name] = digest

    tag = f"v{version}"
    release = json.loads(subprocess.check_output(
        ["gh", "api", f"repos/{REPO}/releases/tags/{tag}"], text=True
    ))
    if release["draft"] or release["prerelease"]:
        parser.error("release must be public and stable")
    assets = {asset["name"]: asset for asset in release["assets"]}
    downloads = []
    for os, arch, format, suffix in PACKAGES:
        name = f"TE-Tool-Version-{version}-{suffix}"
        asset = assets.get(name, {})
        digest = checksums.get(name, "")
        url = f"https://github.com/{REPO}/releases/download/{tag}/{name}"
        if (not re.fullmatch(r"[0-9a-f]{64}", digest)
                or asset.get("digest") != f"sha256:{digest}"
                or asset.get("browser_download_url") != url
                or asset.get("state") != "uploaded"):
            parser.error(f"published asset does not match the verified file: {name}")
        subprocess.run(
            ["curl", "--fail", "--silent", "--show-error", "--location", "--head",
             "--retry", "2", "--max-time", "30", "--proto", "=https", url],
            check=True, stdout=subprocess.DEVNULL,
        )
        downloads.append(dict(version=version, os=os, arch=arch, format=format, url=url, sha256=digest))

    manifest = dict(schemaVersion=1, appId="te-tool", name="TE Tool", downloads=downloads)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
