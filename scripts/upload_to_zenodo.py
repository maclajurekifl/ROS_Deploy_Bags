#!/usr/bin/env python3
"""Upload the four session bags to Zenodo via the REST API.

Prerequisites:
    1. Create an account at https://zenodo.org (free; GitHub / ORCID login OK).
    2. Generate a Personal Access Token:
           https://zenodo.org/account/settings/applications/
       Scopes needed: ``deposit:write``, ``deposit:actions``.
    3. ``export ZENODO_TOKEN=<your-token>``.
    4. ``pip install requests``.

Usage:
    python3 scripts/upload_to_zenodo.py            # uploads all 4 bags
    python3 scripts/upload_to_zenodo.py --sandbox  # uses sandbox.zenodo.org

The script creates a new draft deposition, uploads every ``.db3``
file plus its ``metadata.yaml`` and the README, sets the dataset
metadata, and prints the draft URL. **It does NOT publish** — you
review the draft on Zenodo and click "Publish" yourself, which gives
you the permanent DOI to paste into ``scripts/download_bags.sh``
and the top-level ``README.md``.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    print("Install requests first: pip install requests", file=sys.stderr)
    sys.exit(1)


BAGS_ROOT_DEFAULT = Path.home() / "bags"
SESSIONS = ["session_01", "session_02", "session_03", "session_04"]


def _api(sandbox: bool) -> str:
    return "https://sandbox.zenodo.org/api" if sandbox else "https://zenodo.org/api"


def _check_token() -> str:
    token = os.environ.get("ZENODO_TOKEN", "").strip()
    if not token:
        print("ZENODO_TOKEN env var not set. See script docstring.", file=sys.stderr)
        sys.exit(1)
    return token


def _upload_file(
    bucket_url: str, local_path: Path, token: str, remote_name: str | None = None
) -> None:
    remote = remote_name or local_path.name
    print(f"  uploading {remote} ({local_path.stat().st_size / 1e6:.1f} MB)")
    with local_path.open("rb") as f:
        r = requests.put(
            f"{bucket_url}/{remote}",
            data=f,
            params={"access_token": token},
            timeout=None,
        )
    r.raise_for_status()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--bags-root",
        type=Path,
        default=BAGS_ROOT_DEFAULT,
        help=f"Where session_XX/ directories live (default: {BAGS_ROOT_DEFAULT})",
    )
    parser.add_argument(
        "--sandbox",
        action="store_true",
        help="Upload to sandbox.zenodo.org instead of zenodo.org",
    )
    parser.add_argument(
        "--title",
        default="ROS_Deploy_Bags: Livox MID360 + Microstrain GX5 dataset",
    )
    parser.add_argument(
        "--creators-json",
        default='[{"name": "Macla Jureki", "affiliation": ""}]',
        help='JSON list of creators, e.g. [{"name": "Doe, Jane"}]',
    )
    args = parser.parse_args()

    token = _check_token()
    api = _api(args.sandbox)

    creators = json.loads(args.creators_json)

    print(f"API base: {api}")
    print(f"Bags root: {args.bags_root}")

    # 1. Create empty deposition.
    r = requests.post(
        f"{api}/deposit/depositions",
        json={},
        params={"access_token": token},
        timeout=60,
    )
    r.raise_for_status()
    dep = r.json()
    bucket_url = dep["links"]["bucket"]
    deposition_id = dep["id"]
    print(f"Created draft deposition id={deposition_id}")
    print(f"  draft URL: {dep['links']['html']}")

    # 2. Upload files.
    repo_root = Path(__file__).resolve().parent.parent
    _upload_file(bucket_url, repo_root / "README.md", token)
    _upload_file(bucket_url, repo_root / "LICENSE", token)
    for session in SESSIONS:
        db3 = args.bags_root / session / f"{session}_0.db3"
        meta = args.bags_root / session / "metadata.yaml"
        if not db3.is_file():
            print(f"ERROR: missing {db3}", file=sys.stderr)
            sys.exit(2)
        if not meta.is_file():
            print(f"ERROR: missing {meta}", file=sys.stderr)
            sys.exit(2)
        _upload_file(bucket_url, db3, token)
        _upload_file(bucket_url, meta, token, remote_name=f"{session}_metadata.yaml")

    # 3. Set metadata.
    metadata = {
        "title": args.title,
        "upload_type": "dataset",
        "description": (
            "ROS 2 bag recordings of a Livox MID360 LiDAR + built-in IMU, a Lord "
            "Microstrain 3DM-GX5-25 IMU + magnetometer, and TF, captured for the "
            "ROS_Deploy / ROS_Deploy_Foxy SLAM workspaces. Each session is a "
            "~3-minute traverse stored as a rosbag2 sqlite3 file."
        ),
        "creators": creators,
        "license": "cc-by-4.0",
        "keywords": ["SLAM", "LiDAR", "ROS 2", "rosbag2", "Livox MID360"],
        "related_identifiers": [
            {
                "relation": "isSupplementTo",
                "identifier": "https://github.com/maclajurekifl/ROS_Deploy_Bags",
                "scheme": "url",
            },
            {
                "relation": "isSupplementTo",
                "identifier": "https://github.com/maclajurekifl/ROS_Deploy",
                "scheme": "url",
            },
            {
                "relation": "isSupplementTo",
                "identifier": "https://github.com/maclajurekifl/ROS_Deploy_Foxy",
                "scheme": "url",
            },
        ],
    }
    r = requests.put(
        f"{api}/deposit/depositions/{deposition_id}",
        json={"metadata": metadata},
        params={"access_token": token},
        timeout=60,
    )
    r.raise_for_status()

    print()
    print("All files uploaded. Draft is NOT yet published.")
    print(f"Open the draft, review, then click 'Publish':")
    print(f"   {dep['links']['html']}")
    print("After publishing, copy the numeric record id from the URL into")
    print("scripts/download_bags.sh and into README.md.")


if __name__ == "__main__":
    main()
