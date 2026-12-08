"""Fetch the versioned orchard and robot meshes into the student's data directory."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

SOURCES = {
    "clearpath": ("https://github.com/clearpathrobotics/clearpath_simulator.git",
                  "cabc660415ce610de11da702bcb8cf508e3f60bb", "clearpath_gz/meshes", "world"),
    "husky": ("https://github.com/husky/husky.git", "729f8aa45ccd86fa33a05e07ef698c52c451cd9c",
              "husky_description/meshes", "husky_description/meshes"),
    "velodyne": ("https://bitbucket.org/DataspeedInc/velodyne_simulator.git",
                 "3d0a21fa87c5bbfe3a6692e6fbe1176220989319", "velodyne_description/meshes",
                 "velodyne_description/meshes"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=Path.home() / ".local/share/husky_orchard")
    args = parser.parse_args()
    dest = args.dest.expanduser().resolve()
    revisions = {name: info[1] for name, info in SOURCES.items()}
    if dest.exists():
        marker = dest / "revisions.json"
        if marker.is_file() and json.loads(marker.read_text()) == revisions and all(
            (dest / info[3]).is_dir() for info in SOURCES.values()
        ):
            print(f"Assets ready in {dest}")
            return
        parser.error(f"Choose an empty destination. Existing files in {dest} were preserved.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        tmp = Path(tmp)
        stage = tmp / "assets"
        stage.mkdir()
        for key, (url, rev, folder, target) in SOURCES.items():
            checkout = tmp / key
            subprocess.run(["git", "clone", "--filter=blob:none", "--sparse", "--no-checkout",
                            url, str(checkout)], check=True)
            subprocess.run(["git", "-C", str(checkout), "sparse-checkout", "set", folder], check=True)
            subprocess.run(["git", "-C", str(checkout), "checkout", "--detach", rev], check=True)
            shutil.copytree(checkout / folder, stage / target)
            for item in checkout.glob("LICENSE*"):
                if item.is_file():
                    shutil.copy2(item, stage / f"{key}-{item.name}")
        (stage / "revisions.json").write_text(json.dumps(revisions, indent=2) + "\n")
        stage.rename(dest)
    print(f"Assets ready in {dest}")


if __name__ == "__main__":
    main()
