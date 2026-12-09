#!/usr/bin/env bash
set -euo pipefail

qt_version=$(PYTHONPATH=tdesktop/Telegram/build python3 -c 'import os, qt_version; qt_version.resolve(""); print(os.environ["QT"])')
qt="Libraries/local/Qt-$qt_version"

for tool in moc rcc qsb; do
  path="$qt/libexec/$tool"
  if [[ ! -x "$path" ]]; then
    path="$qt/bin/$tool"
  fi
  "$path" --version
done

for library in "$qt/lib/libQt6Core.a" Libraries/openssl3/libcrypto.a Libraries/local/lib/libtdesktop_rust.a; do
  lipo "$library" -verify_arch x86_64 arm64
done
