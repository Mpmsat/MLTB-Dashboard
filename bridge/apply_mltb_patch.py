#!/usr/bin/env python3
"""Safely install the dashboard bridge into the pinned MLTB source checkout."""
import argparse
import shutil
from datetime import datetime
from pathlib import Path

BASELINE = "7cd30a4d8a4ea0661e3d26753d162cce7a38f97d"
MARKER = "install_dashboard_bridge(app)"
IMPORT = "from web.dashboard_bridge import install_dashboard_bridge"
CALL = "install_dashboard_bridge(app)"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mltb-dir", required=True, help="Path to MLTB source checkout")
    args = parser.parse_args()
    root = Path(args.mltb_dir).expanduser().resolve()
    server = root / "web" / "wserver.py"
    source_bridge = Path(__file__).with_name("dashboard_bridge.py")
    if not server.is_file() or not source_bridge.is_file():
        raise SystemExit("ERROR: expected web/wserver.py or dashboard_bridge.py is missing")

    git_dir = root / ".git"
    if git_dir.exists():
        import subprocess
        commit = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True
        ).stdout.strip()
        if commit != BASELINE:
            raise SystemExit(
                f"ERROR: MLTB commit {commit} does not match pinned baseline {BASELINE}. "
                "No files were changed."
            )

    text = server.read_text(encoding="utf-8")
    if MARKER in text:
        raise SystemExit("Bridge already appears to be installed; no changes made.")
    expected = "app = FastAPI(lifespan=lifespan)"
    if text.count(expected) != 1:
        raise SystemExit(
            "ERROR: expected FastAPI app declaration not found exactly once. "
            "No files were changed."
        )

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = server.with_name(f"wserver.py.backup-{stamp}")
    shutil.copy2(server, backup)
    destination = root / "web" / "dashboard_bridge.py"
    if destination.exists():
        raise SystemExit(f"ERROR: {destination} already exists; inspect it manually.")

    shutil.copy2(source_bridge, destination)
    patched = text.replace(
        expected,
        expected + "\n\n" + IMPORT + "\n" + CALL,
        1,
    )
    server.write_text(patched, encoding="utf-8")
    print("Bridge files installed.")
    print(f"Backup: {backup}")
    print(f"Adapter: {destination}")
    print("No container was restarted. Review the diff before rebuilding MLTB.")


if __name__ == "__main__":
    main()
