import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


TARGETS = (
    "test_calls_broadcast", "test_core_settings", "test_export_formats",
    "test_iv_editor_state", "test_iv_editor_table_grid", "test_mtproto_aes",
    "test_speech_model_rules", "test_text_contracts", "test_wallet_card_tint",
    "test_wallet_phrase_shares",
)


def available_targets(source, build, pin):
    platform_targets = set(TARGETS)
    if os.name != "nt":
        platform_targets.difference_update(("test_core_settings", "test_text_contracts", "test_iv_editor_state"))
        if sys.platform == "darwin":
            indices = [build / "CMakeFiles" / "TargetDirectories.txt", *build.glob("*.xcodeproj/project.pbxproj")]
            if any(p.is_file() and re.search(r"(?:/test_iv_editor_state\.dir|name = test_iv_editor_state;)",
                                             p.read_text(encoding="utf-8")) for p in indices):
                platform_targets.add("test_iv_editor_state")
    cmake = (source / "Telegram" / "CMakeLists.txt").read_text(encoding="utf-8")
    declared = set(re.findall(r"^include\(cmake/(test_\w+)\.cmake\)$", cmake, re.MULTILINE))
    targets = [target for target in TARGETS if target in declared and target in platform_targets]
    if pin == "v7.5.2" and set(targets) != platform_targets:
        raise ValueError("Missing 7.5.2 native test targets: " + ", ".join(sorted(platform_targets - declared)))
    if pin == "v7.5.2" and os.name != "nt":
        targets.append("test_update_verify")
    return targets


def check(source, config, pin, build=None, build_only=False):
    build = build or source / "out"
    targets = available_targets(source, build, pin)
    if not targets:
        print(f"No supported native test targets declared by {pin}.")
        return

    print(f"Building {len(targets)} native tests ({config}).", flush=True)
    log_path = Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()) / "qt-compile.log"
    with log_path.open("ab") as log:
        subprocess.run(["cmake", "--build", str(build), "--config", config, "--parallel", "--target", *targets],
                       check=True, stdout=log, stderr=subprocess.STDOUT)

    with tempfile.TemporaryDirectory() as directory:
        for target in targets:
            name = target + (".exe" if os.name == "nt" else "")
            parents = (build / target / config, build / config, build / target, build)
            paths = [parent / name for parent in parents if (parent / name).is_file()]
            if len(paths) != 1:
                raise ValueError(f"Expected one {config} executable for {target}, found {len(paths)}")
            if build_only:
                continue
            print(f"Running {target}.", flush=True)
            subprocess.run([paths[0]], check=True, cwd=directory, timeout=300,
                           env={**os.environ, "QT_QPA_PLATFORM": "offscreen"},
                           stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    if build_only:
        print(f"Built {len(targets)} test executables ({config}). Execution skipped for cross-compilation.")
    else:
        print(f"Passed {len(targets)} native tests ({config}).")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("config")
    parser.add_argument("--build-dir", type=Path)
    parser.add_argument("--build-only", action="store_true", help="verify cross-compiled test executables without launching them")
    args = parser.parse_args()
    try:
        check(args.source.resolve(), args.config, (root / "UPSTREAM").read_text().strip(), args.build_dir, args.build_only)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
