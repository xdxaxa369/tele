import json
import os
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path, PurePosixPath
from urllib.parse import quote


REPO = "gettele/desktop"
ROOT = Path(__file__).resolve().parents[1]
TABLE_PATCH = ("tdesktop", "fix-table-cells-grow-to-fit-their-wrapped-text.patch")
TABLE_PATCH_BLOB = "dc8d5b2be3138ffcf5f782e162792408c1e273c7"
TABLE_LAYOUT = "Telegram/SourceFiles/iv/markdown/iv_markdown_article_layout_blocks.cpp"


def github_api(*args):
    command = ["gh", "api", *args]
    result = subprocess.run(command, capture_output=True)
    if result.returncode and b"error connecting to " in result.stderr.lower():
        time.sleep(2)
        return subprocess.check_output(command)
    if result.returncode:
        print(result.stderr.decode(errors="replace").strip(), file=sys.stderr)
        result.check_returncode()
    return result.stdout


def api(path):
    return json.loads(github_api(f"repos/{REPO}/{path}"))


def patch_tree(ref):
    response = api(f"git/trees/{quote(ref, safe='')}")
    if not response.get("truncated"):
        for entry in response["tree"]:
            if entry["path"] == "patches" and entry["type"] == "tree":
                if re.fullmatch(r"[0-9a-f]{40}", entry["sha"]):
                    return entry["sha"]
    raise ValueError(f"Could not identify Tele's patch tree at {ref!r}")


def patch_name(name):
    path = PurePosixPath(name)
    return path.parent.as_posix(), re.sub(r"^\d+-", "", path.name)


def raw_file(repository, endpoint):
    return github_api(
        "-H", "Accept: application/vnd.github.raw+json",
        f"repos/{repository}/{endpoint}",
    )


def upstream_contains_table_fix():
    tag = (ROOT / "UPSTREAM").read_text(encoding="utf-8").strip()
    if not tag:
        raise ValueError("UPSTREAM needs a Telegram Desktop release tag")
    patch = raw_file(REPO, f"git/blobs/{TABLE_PATCH_BLOB}")
    source = raw_file("telegramdesktop/tdesktop", f"contents/{TABLE_LAYOUT}?ref={quote(tag, safe='')}")
    with tempfile.TemporaryDirectory() as directory:
        target = Path(directory) / TABLE_LAYOUT
        target.parent.mkdir(parents=True)
        target.write_bytes(source)
        result = subprocess.run(
            ["git", "apply", "--reverse", "--check", "-"], cwd=directory, input=patch, stderr=subprocess.PIPE,
            env={**os.environ, "GIT_CEILING_DIRECTORIES": str(Path(directory).parent)},
        )
        if result.returncode == 1:
            return False
        result.check_returncode()
        return True


def check_missing_patches(pinned_tree):
    inventory = api(f"git/trees/{pinned_tree}?recursive=1")
    if inventory["truncated"]:
        raise ValueError("GitHub returned an incomplete Tele patch inventory")
    patches = [row for row in inventory["tree"] if row["type"] == "blob" and row["path"].endswith(".patch")]
    expected = Counter(patch_name(row["path"]) for row in patches)
    directory = ROOT / "patches"
    actual = Counter(patch_name(path.relative_to(directory).as_posix()) for path in directory.rglob("*.patch"))
    if not expected:
        raise ValueError("The recorded Tele patch inventory is empty")
    missing = expected - actual
    absorbed = 0
    if missing[TABLE_PATCH] and expected[TABLE_PATCH] == 1:
        row = next(row for row in patches if patch_name(row["path"]) == TABLE_PATCH)
        if row.get("sha") == TABLE_PATCH_BLOB and upstream_contains_table_fix():
            del missing[TABLE_PATCH]
            absorbed = 1
    if missing:
        raise ValueError("QT is missing tracked Tele patches: " + ", ".join(f"{p}/{s}" for p, s in sorted(missing)))
    return expected.total() - absorbed, absorbed


def read_pin(text):
    fields = text.split()
    if len(fields) not in (2, 3) or not all(re.fullmatch(r"[0-9a-f]{40}", sha) for sha in fields[1:]):
        raise ValueError("TELE_UPSTREAM needs the Tele release tag, full patches tree ID and optional reviewed main commit")
    return fields[0], fields[1], fields[2] if len(fields) == 3 else None


def report(pin, pinned_tree, latest, stable_tree, main_tree, reviewed_main=None, head=None):
    messages = []
    main_changed = reviewed_main and head and reviewed_main != head
    if latest != pin or stable_tree != pinned_tree:
        messages.append("Review the stable Tele release against QT's recorded baseline.")
    if main_tree not in (pinned_tree, stable_tree):
        messages.append("Tele's main branch contains a different patch queue. Review it before the next QT release.")
    elif main_changed:
        messages.append("Tele's main branch has changed since QT's last review.")
    link = f"https://github.com/{REPO}/releases/tag/{quote(latest, safe='')}"
    summary = [f"QT tracks `{pin}`. The latest stable Tele release is [{latest}]({link})."]
    summary.extend(messages or ["The stable release and main branch match the recorded patch queue."])
    if main_changed:
        summary.append(f"[Review main changes from `{reviewed_main[:7]}` to `{head[:7]}`]"
                       f"(https://github.com/{REPO}/compare/{reviewed_main}...{head})")
    return messages, "\n\n".join(summary)


def main():
    pin, pinned_tree, reviewed_main = read_pin((ROOT / "TELE_UPSTREAM").read_text(encoding="utf-8"))
    carried, absorbed = check_missing_patches(pinned_tree)
    latest = api("releases/latest")["tag_name"]
    head = api("git/ref/heads/main")["object"]["sha"]
    if not re.fullmatch(r"[0-9a-f]{40}", head):
        raise ValueError("Could not identify Tele's main commit")
    messages, summary = report(pin, pinned_tree, latest, patch_tree(latest), patch_tree(head), reviewed_main, head)
    summary += f"\n\nQT carries {carried} of {carried + absorbed} recorded Tele patch subjects."
    if absorbed:
        summary += " The wrapped-table-text fix is verified in the pinned Telegram Desktop source."
    for message in messages:
        print(f"::warning::{message}")
    print(summary)
    if destination := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(destination, "a", encoding="utf-8") as output:
            print(summary, file=output)


if __name__ == "__main__":
    main()
