#!/usr/bin/env bash
# Download one or all session bags from Zenodo into ~/bags/<session>/.
#
# Usage:
#   bash scripts/download_bags.sh                # all 4 sessions
#   bash scripts/download_bags.sh session_02     # one session
#
# After upload, set ZENODO_RECORD_ID below (or export it before running).

set -euo pipefail

# ---- EDIT AFTER UPLOAD ------------------------------------------------------
ZENODO_RECORD_ID="${ZENODO_RECORD_ID:-REPLACE_WITH_NUMERIC_ID}"
# -----------------------------------------------------------------------------

ALL_SESSIONS=(session_01 session_02 session_03 session_04)

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
    sed -n '2,12p' "$0"
    exit 0
fi

if [[ "$ZENODO_RECORD_ID" == "REPLACE_WITH_NUMERIC_ID" ]]; then
    echo "ERROR: edit ZENODO_RECORD_ID in this script (or export it) before running." >&2
    echo "The record id is the numeric suffix of the Zenodo URL:" >&2
    echo "   https://zenodo.org/records/<RECORD_ID>" >&2
    exit 1
fi

if [[ $# -ge 1 ]]; then
    SESSIONS=("$@")
else
    SESSIONS=("${ALL_SESSIONS[@]}")
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST_ROOT="${BAGS_DIR:-$HOME/bags}"
mkdir -p "$DEST_ROOT"

for session in "${SESSIONS[@]}"; do
    case "$session" in
        session_01|session_02|session_03|session_04) ;;
        *) echo "Unknown session: $session" >&2; exit 1 ;;
    esac

    session_dir="$DEST_ROOT/$session"
    mkdir -p "$session_dir"

    cp "$REPO_ROOT/$session/metadata.yaml" "$session_dir/metadata.yaml"

    db3_url="https://zenodo.org/records/${ZENODO_RECORD_ID}/files/${session}_0.db3"
    db3_dest="$session_dir/${session}_0.db3"
    echo "==> $session"
    echo "    -> $db3_dest"
    if command -v curl >/dev/null 2>&1; then
        curl -L --fail --retry 3 --continue-at - --output "$db3_dest" "$db3_url"
    else
        wget --continue -O "$db3_dest" "$db3_url"
    fi
done

echo "Done. Replay with:"
for session in "${SESSIONS[@]}"; do
    echo "    ros2 bag play $DEST_ROOT/$session --clock"
done
