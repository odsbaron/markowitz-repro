"""Install only hash-matched inputs. Never execute downloaded setup scripts."""

import argparse
import hashlib
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "db09a5c9e36c5002e616517f1884a22756c2db20"
PAPER = "https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf"
ARCHIVE = "https://codeload.github.com/cvxgrp/markowitz-reference/zip/" + COMMIT
DEST = ROOT / "inputs"


def download(url, path):
    subprocess.run(
        [
            "curl",
            "--proto",
            "=https",
            "-fsSL",
            "--retry",
            "3",
            "--max-time",
            "600",
            "-o",
            str(path),
            url,
        ],
        check=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--paper", action="store_true", help="Also fetch the paper for the full study"
    )
    parser.add_argument(
        "--local",
        type=Path,
        help="Use an existing inputs directory instead of downloading",
    )
    args = parser.parse_args()
    files = json.loads((ROOT / "reference/sources.json").read_text())
    if not args.paper:
        files.pop("paper.pdf")
    DEST.mkdir(exist_ok=True)
    missing = {}
    for name, expected in files.items():
        path = DEST / name
        if not path.exists():
            missing[name] = expected
        elif hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise SystemExit(
                f"Unexpected checksum for {path}. Move the file aside and retry."
            )
    with tempfile.TemporaryDirectory(dir=DEST) as tmp:
        tmp = Path(tmp)
        if not args.local and set(missing) - {"paper.pdf"}:
            download(ARCHIVE, tmp / "reference.zip")
            with zipfile.ZipFile(tmp / "reference.zip") as z:
                for name in missing:
                    if name == "paper.pdf":
                        continue
                    origin = f"markowitz-reference-{COMMIT}/" + name.split("/", 1)[1]
                    (tmp / name).parent.mkdir(parents=True, exist_ok=True)
                    (tmp / name).write_bytes(z.read(origin))
        if not args.local and "paper.pdf" in missing:
            download(PAPER, tmp / "paper.pdf")
        for name, expected in missing.items():
            target = DEST / name
            source = tmp / name
            if args.local:
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_bytes((args.local / name).read_bytes())
            if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
                raise SystemExit(
                    f"Checksum mismatch for {name}. Supply the pinned version via --local."
                )
            target.parent.mkdir(parents=True, exist_ok=True)
            source.replace(target)
    print(f"Verified {len(files)} inputs, {len(missing)} newly installed.")


if __name__ == "__main__":
    main()
