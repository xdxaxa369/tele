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
    if sys.platform == "darwin" and "test_tor_mac" in declared:
        platform_targets.add("test_tor_mac")
        targets.append("test_tor_mac")
    strict = pin in ("v7.5.2", "v7.5.3", "v7.5.4")
    if strict and set(targets) != platform_targets:
        raise ValueError(f"Missing {pin} native test targets: " + ", ".join(sorted(platform_targets - declared)))
    if strict and os.name != "nt":
        targets.append("test_update_verify")
    return targets


def check_profile(profile):
    data = profile / "tdata"
    if not all((data / item).is_file() for item in ("settingss", "key_datas")):
        raise ValueError("QT did not initialize the supplied profile")
    forbidden = {"log.txt", "test_log.txt", "debuglogs", "last_openal_log.txt", "tdata/working", "tdata/freeze",
                 "tdata/dumps", "tdata/withdebug"}
    for entry in profile.rglob("*"):
        name = entry.relative_to(profile).as_posix().lower()
        if name in forbidden or name.startswith("log_start") or name.endswith((".log", ".dmp", ".mdmp")):
            raise ValueError("QT created a diagnostic file or directory in the fresh profile")
    print("Fresh profile initialized without diagnostic logs or dumps.")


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
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("config", nargs="?")
    mode.add_argument("--check-profile", action="store_true", help="check a freshly launched QT profile")
    parser.add_argument("--build-dir", type=Path)
    parser.add_argument("--build-only", action="store_true", help="verify cross-compiled test executables without launching them")
    args = parser.parse_args()
    try:
        if args.check_profile:
            check_profile(args.source.resolve())
        else:
            check(args.source.resolve(), args.config, (root / "UPSTREAM").read_text().strip(), args.build_dir, args.build_only)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
