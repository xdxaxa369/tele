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


def check(source, config, pin):
    cmake = (source / "Telegram" / "CMakeLists.txt").read_text(encoding="utf-8")
    declared = set(re.findall(r"^include\(cmake/(test_\w+)\.cmake\)$", cmake, re.MULTILINE))
    targets = [target for target in TARGETS if target in declared]
    if pin == "v7.5.2" and len(targets) != len(TARGETS):
        raise ValueError("Missing 7.5.2 native test targets: " + ", ".join(sorted(set(TARGETS) - declared)))
    if not targets:
        print(f"No supported native test targets declared by {pin}.")
        return

    build = source / "out"
    print(f"Building {len(targets)} native tests ({config}).", flush=True)
    log_path = Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()) / "qt-compile.log"
    with log_path.open("ab") as log:
        subprocess.run(["cmake", "--build", str(build), "--config", config, "--parallel", "--target", *targets],
                       check=True, stdout=log, stderr=subprocess.STDOUT)

    with tempfile.TemporaryDirectory() as directory:
        for target in targets:
            name = target + ".exe"
            paths = [path for path in (build / target / config / name, build / config / name) if path.is_file()]
            if len(paths) != 1:
                raise ValueError(f"Expected one {config} executable for {target}, found {len(paths)}")
            print(f"Running {target}.", flush=True)
            subprocess.run([paths[0]], check=True, cwd=directory, timeout=300,
                           env={**os.environ, "QT_QPA_PLATFORM": "offscreen"},
                           stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    print(f"Passed {len(targets)} native tests ({config}).")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    try:
        check(Path(sys.argv[1]).resolve(), sys.argv[2], (root / "UPSTREAM").read_text().strip())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
