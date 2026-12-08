# TE Tool Releases

1. Set `VERSION` to the next three-part TE Tool version. Set `SOURCE_VERSION`
   to the previous Apple Silicon ZIP's version slug and run
   `scripts/repair_macos_release_zips.sh`. Extract the resulting ZIP and check
   its bundle identifier, version, arm64 launcher and code signature.
2. Run **Build Windows and Linux Mint packages** with the same version. This
   installs and checks the Windows and Linux packages on native runners.
3. Tag the tested source as `v<version>`. Create a draft GitHub release and
   attach the Apple Silicon ZIP. Run **Publish cross-platform release assets**
   with the version and the successful build run ID. Keep the SHA-256 output
   from that job and the checksum of the verified macOS ZIP.
4. Publish the draft with all three assets attached. Run
   `python3 scripts/generate_sweet_suite_manifest.py checksums.txt` with the
   three SHA-256 output lines. The script verifies the public URLs and checks
   the release asset digests against the verified files. Save its JSON as
   `docs/sweet-suite-release.json`, update the links in `docs/index.html`, and
   verify both files on the public site after GitHub Pages deploys.

For a platform-only release, generate and check the released platform's
record against its tested file and keep the other platform records on their
own verified versions. Publish package changes under a new tag.

## Installed Identities

- macOS bundle ID `org.brandon.falk.TEToolVersion3`. Match this ID across
  `TE Tool Version 3`, `TE Tool A11.x`, and `TE Tool Version <version>`
  bundle names. Read `CFBundleShortVersionString`. The oldest ZIPs can
  report `1.0` even when the archive was branded A11. The current ZIP contains
  a drag-and-drop app with `Contents/Resources/app-version.json`.
- Windows Inno Setup AppId `{E0BA829A-7E57-4E6D-8982-9378F4A5C138}`.
  The uninstall key uses the same GUID plus `_is1`. Detect per-user or
  per-machine installs through the corresponding uninstall registry hive.
  Match legacy display names such as `TE Tool version 11.12` by the same
  key. Current installs expose `DisplayVersion`, the `te-tool.exe`
  `ProductVersion`, and a sibling `app-version.json`.
- Linux DEB package `te-tool`, desktop entry `te-tool.desktop`, and menu
  name `TE Tool Version <version>`. Read the installed version from
  `dpkg-query`. The launcher runs `/usr/lib/te-tool/te_tool_app.py` with
  `app-version.json` in the same directory.

The current Windows EXE and Linux DEB are installers. Archived Intel Mac ZIPs
remain available in GitHub Releases. Sweet Suite app ID `te-tool` is for the
full TE Tool edition.
