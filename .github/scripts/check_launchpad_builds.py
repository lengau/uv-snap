#!/usr/bin/env python3
"""Check that all target architectures are built on Launchpad and in latest/candidate."""

import http.client
import json
import os
import sys
import urllib.parse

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


def _is_same_batch(build: object, target_rev: object, target_req: object) -> bool:
    """Return True if build belongs to the same Launchpad build batch."""
    if target_rev is not None:
        return build.revision_id == target_rev
    return target_req is not None and build.build_request_link == target_req


def _is_uploaded_build(build: object, required_archs: set[str]) -> bool:
    """Return True if build is for a required architecture and uploaded."""
    return (
        build.arch_tag in required_archs
        and build.buildstate == "Successfully built"
        and build.store_upload_status == "Uploaded"
    )


def _collect_uploaded_archs(completed_builds: object, required_archs: set[str]) -> set[str]:
    """Collect architectures from the latest build batch that built and uploaded."""
    target_rev = None
    target_req = None
    uploaded_archs: set[str] = set()

    for build in completed_builds:
        if target_rev is None and target_req is None:
            target_rev = build.revision_id
            target_req = build.build_request_link

        if not _is_same_batch(build, target_rev, target_req):
            break

        print(
            f"Completed build {build.arch_tag}: "
            f"buildstate={build.buildstate}, store_upload_status={build.store_upload_status}"
        )
        if _is_uploaded_build(build, required_archs):
            uploaded_archs.add(build.arch_tag)

        if required_archs.issubset(uploaded_archs):
            break

    return uploaded_archs


def check_launchpad_builds(snap_path: str, required_archs: set[str]) -> bool:
    """Return True if no builds are pending and the latest batch is built and uploaded."""
    lp = Launchpad.login_anonymously("uv-snap-ci", "production", version="devel")
    snap = lp.load(snap_path)

    pending = list(snap.pending_builds)
    if pending:
        for build in pending:
            print(f"Pending build: {build.arch_tag} ({build.buildstate})")
        return False

    uploaded_archs = _collect_uploaded_archs(snap.completed_builds, required_archs)
    missing = sorted(required_archs - uploaded_archs)
    if missing:
        print(f"Missing built & uploaded architectures for latest batch: {missing}")
        return False

    print(f"All required architectures ({sorted(required_archs)}) are built and uploaded.")
    return True


def _fetch_channel_map(snap_name: str) -> list[dict]:
    """Fetch the Snap Store channel-map for a snap over HTTPS."""
    encoded_name = urllib.parse.quote(snap_name, safe="")
    conn = http.client.HTTPSConnection("api.snapcraft.io", timeout=30)
    try:
        conn.request(
            "GET",
            f"/v2/snaps/info/{encoded_name}?fields=channel-map,revision",
            headers={
                "Accept": "application/json",
                "Snap-Device-Series": "16",
                "User-Agent": "uv-snap-ci",
            },
        )
        resp = conn.getresponse()
        if resp.status != 200:
            raise RuntimeError(f"Snap Store API returned HTTP {resp.status}")
        store_data = json.loads(resp.read().decode("utf-8"))
    finally:
        conn.close()
    return store_data.get("channel-map", [])


def _extract_risk_revisions(
    channel_map: list[dict], required_archs: set[str]
) -> tuple[dict[str, int], dict[str, int]]:
    """Extract latest/candidate and latest/stable revisions per architecture."""
    revs: dict[str, dict[str, int]] = {"candidate": {}, "stable": {}}
    for entry in channel_map:
        ch = entry.get("channel", {})
        risk = ch.get("risk")
        arch = ch.get("architecture")
        if ch.get("track") == "latest" and arch in required_archs and risk in revs:
            revs[risk][arch] = entry.get("revision")
    return revs["candidate"], revs["stable"]


def check_snap_store(snap_name: str, required_archs: set[str]) -> bool:
    """Return True if all archs are in latest/candidate and differ from latest/stable."""
    channel_map = _fetch_channel_map(snap_name)
    candidate_revs, stable_revs = _extract_risk_revisions(channel_map, required_archs)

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
