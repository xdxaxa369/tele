#!/usr/bin/env bash
set -euo pipefail

parts="$RUNNER_TEMP/parts"
release="$RUNNER_TEMP/qt-universal"
for arch in x86_64 arm64; do
  mkdir "$parts/$arch"
  tar -xf "$parts/qt-macos-slice-$arch/QT-$arch.tar" -C "$parts/$arch"
done
bash tele/ci/macos-merge.sh "$parts/x86_64" "$parts/arm64" "$release"
app="$release/QT.app"
executable="$app/Contents/MacOS/QT"
plist="$app/Contents/Info.plist"
test -x "$executable"
lipo -verify_arch x86_64 arm64 "$executable"
[[ "$(plutil -extract CFBundleExecutable raw "$plist")" == QT ]]
[[ "$(plutil -extract CFBundleIdentifier raw "$plist")" == io.github.xdxaxa369.QuantumTele ]]
[[ "$(plutil -extract CFBundleShortVersionString raw "$plist")" == "$(tr -d '\r\n' < tele/UPSTREAM | cut -c2-)" ]]
python3 - "$plist" <<'PY'
import plistlib
import sys

with open(sys.argv[1], "rb") as source:
    info = plistlib.load(source)
schemes = [s for item in info["CFBundleURLTypes"] for s in item["CFBundleURLSchemes"]]
if schemes != ["quantum-tele"]:
    raise SystemExit(f"Unexpected QT URL schemes: {schemes}")
PY

strip "$executable"
helper="$app/Contents/Helpers/TelegramWidgetHelper"
codesign --verify --strict --all-architectures "$helper"
while IFS= read -r -d '' other; do
  codesign --force --sign - --timestamp=none "$other"
done < <(find "$app/Contents/Helpers" -type f -perm -u+x ! -name TelegramWidgetHelper -print0)
codesign --force --sign - --timestamp=none --entitlements "$release/Telegram.entitlements" "$app"
codesign --verify --strict --deep --all-architectures "$app"

dist="$GITHUB_WORKSPACE/dist"
mkdir -p "$dist" "$RUNNER_TEMP/qt-dmg" "$RUNNER_TEMP/qt-mounted" "$RUNNER_TEMP/qt-unzipped"
zipfile="$dist/$TAG-macos.zip"
(cd "$release" && zip -qry -X "$zipfile" QT.app)
unzip -q "$zipfile" -d "$RUNNER_TEMP/qt-unzipped"
codesign --verify --strict --deep --all-architectures "$RUNNER_TEMP/qt-unzipped/QT.app"

ditto "$app" "$RUNNER_TEMP/qt-dmg/QT.app"
ln -s /Applications "$RUNNER_TEMP/qt-dmg/Applications"
dmg="$dist/$TAG-macos.dmg"
mount="$RUNNER_TEMP/qt-mounted"
hdiutil create -quiet -volname "Quantum-Tele" -srcfolder "$RUNNER_TEMP/qt-dmg" -fs HFS+ -format UDZO "$dmg"
hdiutil attach -quiet -nobrowse -readonly -mountpoint "$mount" "$dmg"
trap 'hdiutil detach -quiet "$mount"' EXIT
codesign --verify --strict --deep --all-architectures "$mount/QT.app"
[[ "$(readlink "$mount/Applications")" == /Applications ]]

(
  cd tele/tests/sealed/apple
  xcrun swift AppleInterop.swift PublicFixture.json
)

profile=$(mktemp -d "$RUNNER_TEMP/qt-profile.XXXXXX")
"$mount/QT.app/Contents/MacOS/QT" -many -workdir "$profile" -debug -noupdate -teleoffline -noteleserver -noteleupdate &
pid=$!
finish() {
  kill "$pid" 2>/dev/null || true
  wait "$pid" 2>/dev/null || true
  hdiutil detach -quiet "$mount"
}
trap finish EXIT
xcrun swift - "$pid" <<'SWIFT'
import CoreGraphics
import Darwin
import Foundation

let pid = Int32(CommandLine.arguments[1])!
func hasWindow() -> Bool {
    let windows = CGWindowListCopyWindowInfo(.optionOnScreenOnly, kCGNullWindowID) as? [[String: Any]] ?? []
    return windows.contains {
        ($0[kCGWindowOwnerPID as String] as? Int32) == pid && ($0[kCGWindowLayer as String] as? Int) == 0
    }
}
for _ in 0..<90 {
    if kill(pid, 0) != 0 { exit(1) }
    if hasWindow() {
        sleep(3)
        if hasWindow() { exit(0) }
    }
    sleep(1)
}
print("QT did not keep a window open.")
exit(1)
SWIFT
kill -0 "$pid"
python3 tele/ci/qt_native_tests.py "$profile" --check-profile
(cd "$dist" && shasum -a 256 "$TAG-macos.zip" "$TAG-macos.dmg" > SHA256SUMS && shasum -a 256 -c SHA256SUMS)
