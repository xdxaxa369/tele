#!/usr/bin/env bash
set -euo pipefail

export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_UPGRADE=1
export HOMEBREW_NO_INSTALLED_DEPENDENTS_CHECK=1 HOMEBREW_NO_INSTALL_CLEANUP=1

active_developer_dir=${DEVELOPER_DIR:-/Applications/Xcode.app/Contents/Developer}
sudo xcode-select -s "$active_developer_dir"
xcodebuild -version

tools=$(mktemp -d "$RUNNER_TEMP/qt-tools.XXXXXX")
mkdir "$tools/bin"
export PATH="$tools/bin:$PATH"

require_tool() {
  if ! command -v "$1" >/dev/null; then
    brew install "$2"
  fi
  command -v "$1"
}

require_tool autoreconf autoconf
require_tool automake automake
require_tool glibtoolize libtool
require_tool ninja ninja
require_tool cmake cmake
require_tool wget wget
require_tool zstd zstd
if ! command -v pkg-config >/dev/null && command -v pkgconf >/dev/null; then
  ln -s "$(command -v pkgconf)" "$tools/bin/pkg-config"
fi
require_tool pkg-config pkgconf
if ! nasm -v 2>/dev/null | grep -Eq 'NASM version ([2-9]|[1-9][0-9]+)\.'; then
  brew install nasm
  ln -s "$(brew --prefix nasm)/bin/nasm" "$tools/bin/nasm"
fi

download_tool() {
  curl -fsSL --proto '=https' --proto-redir '=https' --retry 3 --connect-timeout 20 --max-time 120 -o "$tools/$1" "$2"
  (cd "$tools" && printf '%s  %s\n' "$3" "$1" | shasum -a 256 -c -)
}

case "$(uname -m)" in
  x86_64) arch=amd64; digest=17d5c1b435023fe86c3a36bfbf048ac352c61484350c5250ce31131f104a2802 ;;
  arm64) arch=arm64; digest=0a7f499bb28793a97bd0939de8654607e753ff6082fd72697a700868b9cdab53 ;;
  *) echo "Unsupported macOS host architecture" >&2; exit 1 ;;
esac
archive="oras_1.4.0_darwin_${arch}.tar.gz"
download_tool "$archive" "https://github.com/oras-project/oras/releases/download/v1.4.0/$archive" "$digest"
tar -xzf "$tools/$archive" -C "$tools/bin" oras

wheel=meson-1.12.0-py3-none-any.whl
download_tool "$wheel" "https://files.pythonhosted.org/packages/07/68/b0117422eb0a46d9d8d9e328f0c5b5c835179bfc058688bca35c90c89eba/$wheel" \
  71f133147fa0fcfe8f4df49fa1045771064947834538409e5d97b3613aac8b4e
python3 -m venv "$tools/venv"
"$tools/venv/bin/python" -m pip --isolated install --no-index --no-deps "$tools/$wheel"
ln -s "$tools/venv/bin/meson" "$tools/bin/meson"

hash -r
nasm -v
pkg-config --version
zstd --version
meson --version
oras version
printf '%s\n' "$tools/bin" >> "$GITHUB_PATH"
sudo mdutil -a -i off > /dev/null

# upstream ci: no -g in the libraries' debug builds, keeps them small
gnu="$(brew --prefix)/share/cmake/Modules/Compiler/GNU.cmake"
if [ -f "$gnu" ]; then
  sudo sed -i '' '/CMAKE_${lang}_FLAGS_DEBUG_INIT/s/ -g//' "$gnu"
fi

# a universal debug + release prepare takes tens of gigabytes, the other xcodes are the biggest thing to drop
free=$(df -g / | awk 'NR == 2 { print $4 }')
if [ "$free" -lt 60 ]; then
  realpath() { python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$1"; }
  keep=$(realpath "$active_developer_dir/../..")
  for xcode in /Applications/Xcode_*.app; do
    if [ "$(realpath "$xcode")" != "$keep" ]; then
      sudo rm -rf "$xcode"
    fi
  done
fi
df -h / | tail -n1
