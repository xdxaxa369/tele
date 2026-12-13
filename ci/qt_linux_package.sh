#!/usr/bin/env bash
set -euo pipefail
dist="$PWD/dist"
stage=$(mktemp -d)
mkdir -p "$dist" "$stage/QT/TelegramHelpers"
out=tdesktop/out/Release
install -m 755 "$out/QT" "$stage/QT/QT"
strip --strip-all "$stage/QT/QT"
install -m 755 "$out/TelegramHelpers/TelegramWidgetHelper" "$stage/QT/TelegramHelpers/"
archive="$dist/$TAG-linux64.zip"
(cd "$stage" && zip -9 -X -q "$archive" QT/QT QT/TelegramHelpers/TelegramWidgetHelper)
[[ "$(unzip -Z1 "$archive")" == $'QT/QT\nQT/TelegramHelpers/TelegramWidgetHelper' ]]
[[ "$(stat -c %s "$archive")" -lt $((512 * 1024 * 1024)) ]]
unzip -q "$archive" -d "$stage/extracted"
app="$stage/extracted/QT/QT"
test -x "$app"
test -x "$stage/extracted/QT/TelegramHelpers/TelegramWidgetHelper"
cmp "$out/TelegramHelpers/TelegramWidgetHelper" "$stage/extracted/QT/TelegramHelpers/TelegramWidgetHelper"
home=$(mktemp -d)
mkdir "$home/profile"
HOME="$home" XDG_CONFIG_HOME="$home/config" XDG_DATA_HOME="$home/data" XDG_CACHE_HOME="$home/cache" \
  QT_QPA_PLATFORM=xcb xvfb-run -a dbus-run-session -- bash -eu -o pipefail -c '
    "$1" -many -workdir "$HOME/profile" -debug -noupdate -teleoffline -noteleserver -noteleupdate &
    pid=$!
    trap "kill \"$pid\" 2>/dev/null || true; wait \"$pid\" 2>/dev/null || true" EXIT
    for ((i=0; i<60; ++i)); do
      kill -0 "$pid" || exit 1
      if [[ -f "$HOME/profile/tdata/settingss" && -f "$HOME/profile/tdata/key_datas" ]] &&
          xdotool search --onlyvisible --pid "$pid" >/dev/null; then
        sleep 3
        kill -0 "$pid"
        xdotool search --onlyvisible --pid "$pid" >/dev/null
        exit 0
      fi
      sleep 1
    done
    echo "QT did not open a visible window." >&2
    exit 1
  ' qt-startup "$app"
python3 tele/ci/qt_native_tests.py "$home/profile" --check-profile
(cd "$dist" && sha256sum "$TAG-linux64.zip" > "$TAG-linux64.zip.sha256" && sha256sum --check --strict "$TAG-linux64.zip.sha256")
