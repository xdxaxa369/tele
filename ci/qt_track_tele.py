import json
import os
import re
import subprocess
from collections import Counter
from pathlib import Path, PurePosixPath
from urllib.parse import quote


REPO = "gettele/desktop"
ROOT = Path(__file__).resolve().parents[1]


def api(path):
    return json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/{path}"]))


def patch_tree(ref):
    response = api(f"git/trees/{quote(ref, safe='')}")
    if not response.get("truncated"):
        for entry in response["tree"]:
            if entry["path"] == "patches" and entry["type"] == "tree":
                if re.fullmatch(r"[0-9a-f]{40}", entry["sha"]):
                    return entry["sha"]
    raise ValueError(f"Could not identify Tele's patch tree at {ref!r}")


def patch_names(paths):
    result = Counter()
    for name in paths:
        path = PurePosixPath(name)
        if path.suffix == ".patch":
            subject = re.sub(r"^\d+-", "", path.name)
            result[(path.parent.as_posix(), subject)] += 1
    return result


def check_missing_patches(pinned_tree):
    inventory = api(f"git/trees/{pinned_tree}?recursive=1")
    if inventory["truncated"]:
        raise ValueError("GitHub returned an incomplete Tele patch inventory")
    expected = patch_names(row["path"] for row in inventory["tree"] if row["type"] == "blob")
    directory = ROOT / "patches"
    actual = patch_names(path.relative_to(directory).as_posix() for path in directory.rglob("*.patch"))
    if not expected:
        raise ValueError("The recorded Tele patch inventory is empty")
    if missing := expected - actual:
        raise ValueError("QT is missing tracked Tele patches: " + ", ".join(f"{p}/{s}" for p, s in sorted(missing)))
    return expected.total()


def report(pin, pinned_tree, latest, stable_tree, main_tree):
    messages = []
    if latest != pin or stable_tree != pinned_tree:
        messages.append("Review the stable Tele release against QT's recorded baseline.")
    if main_tree not in (pinned_tree, stable_tree):
        messages.append("Tele's main branch contains a different patch queue. Review it before the next QT release.")
    link = f"https://github.com/{REPO}/releases/tag/{quote(latest, safe='')}"
    summary = [f"QT tracks `{pin}`. The latest stable Tele release is [{latest}]({link})."]
    summary.extend(messages or ["The stable release and main branch match the recorded patch queue."])
    return messages, "\n\n".join(summary)


def main():
    pin, pinned_tree = (ROOT / "TELE_UPSTREAM").read_text(encoding="utf-8").split()
    if not re.fullmatch(r"[0-9a-f]{40}", pinned_tree):
        raise ValueError("TELE_UPSTREAM needs the release tag and its full patches tree ID")
    count = check_missing_patches(pinned_tree)
    latest = api("releases/latest")["tag_name"]
    messages, summary = report(pin, pinned_tree, latest, patch_tree(latest), patch_tree("main"))
    summary += f"\n\nQT carries all {count} recorded Tele patch subjects."
    for message in messages:
        print(f"::warning::{message}")
    print(summary)
    if destination := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(destination, "a", encoding="utf-8") as output:
            print(summary, file=output)


if __name__ == "__main__":
    main()
