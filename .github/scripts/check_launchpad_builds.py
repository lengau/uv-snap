#!/usr/bin/env python3
"""Check that all target architectures are built on Launchpad and in latest/candidate."""

import json
import os
import sys
import urllib.request

from launchpadlib.launchpad import Launchpad


def set_ready(value: bool) -> None:
    """Write the ready output for GitHub Actions."""
    output_path = os.environ.get("GITHUB_OUTPUT")
    val = "true" if value else "false"
    if output_path:
        with open(output_path, "a", encoding="utf-8") as f:
            f.write(f"ready={val}\n")
    else:
        print(f"ready={val}")


def check_launchpad_builds(snap_path: str, required_archs: set[str]) -> bool:
    """Return True if no builds are pending and the latest batch is built and uploaded."""
    lp = Launchpad.login_anonymously("uv-snap-ci", "production", version="devel")
    snap = lp.load(snap_path)

    pending = list(snap.pending_builds)
    if pending:
        for b in pending:
            print(f"Pending build: {b.arch_tag} ({b.buildstate})")
        return False

    target_rev = None
    target_req = None
    uploaded_archs: set[str] = set()

    for b in snap.completed_builds:
        if target_rev is None and target_req is None:
            target_rev = b.revision_id
            target_req = b.build_request_link

        same_batch = (
            (target_rev is not None and b.revision_id == target_rev)
            or (target_rev is None and target_req is not None and b.build_request_link == target_req)
        )
        if not same_batch:
            break

        print(f"Completed build {b.arch_tag}: buildstate={b.buildstate}, store_upload_status={b.store_upload_status}")
        if (
            b.arch_tag in required_archs
            and b.buildstate == "Successfully built"
            and b.store_upload_status == "Uploaded"
        ):
            uploaded_archs.add(b.arch_tag)

        if required_archs.issubset(uploaded_archs):
            break

    missing = sorted(required_archs - uploaded_archs)
    if missing:
        print(f"Missing built & uploaded architectures for latest batch: {missing}")
        return False

    print(f"All required architectures ({sorted(required_archs)}) are built and uploaded.")
    return True


def check_snap_store(snap_name: str, required_archs: set[str]) -> bool:
    """Return True if all archs are in latest/candidate and differ from latest/stable."""
    req = urllib.request.Request(
        f"https://api.snapcraft.io/v2/snaps/info/{snap_name}?fields=channel-map,revision",
        headers={
            "Accept": "application/json",
            "Snap-Device-Series": "16",
            "User-Agent": "uv-snap-ci",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        store_data = json.loads(resp.read().decode("utf-8"))

    candidate_revs: dict[str, int] = {}
    stable_revs: dict[str, int] = {}
    for entry in store_data.get("channel-map", []):
        ch = entry.get("channel", {})
        if ch.get("track") != "latest" or ch.get("architecture") not in required_archs:
            continue
        if ch.get("risk") == "candidate":
            candidate_revs[ch["architecture"]] = entry.get("revision")
        elif ch.get("risk") == "stable":
            stable_revs[ch["architecture"]] = entry.get("revision")

    print(f"Store latest/candidate revisions: {candidate_revs}")
    print(f"Store latest/stable revisions: {stable_revs}")

    if not required_archs.issubset(candidate_revs.keys()):
        missing_store = sorted(required_archs - candidate_revs.keys())
        print(f"Missing latest/candidate revisions in Snap Store: {missing_store}")
        return False

    if all(candidate_revs[a] == stable_revs.get(a) for a in required_archs):
        print("All latest/candidate revisions are already in latest/stable; skipping call for testing.")
        return False

    return True


def main() -> int:
    snap_path = os.environ["SNAP_PATH"]
    snap_name = os.environ["SNAP_NAME"]
    required_archs = set(os.environ["ARCHITECTURES"].split())

    ready = check_launchpad_builds(snap_path, required_archs) and check_snap_store(
        snap_name, required_archs
    )
    set_ready(ready)
    return 0


if __name__ == "__main__":
    sys.exit(main())
