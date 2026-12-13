#!/usr/bin/env bash
set -euo pipefail
upstream=$(tr -d '[:space:]' < tele/UPSTREAM)
[[ "$upstream" == v7.5.3 && "$TAG" =~ ^qt-v7\.5\.3\.([1-9][0-9]{0,9})$ ]]
(( BASH_REMATCH[1] <= 4294967295 ))
[[ "$(git -C tele rev-parse "refs/tags/$TAG^{commit}")" == "$(git -C tele rev-parse HEAD)" ]]
git -c advice.detachedHead=false clone --quiet --depth 1 --branch "$upstream" --recurse-submodules --shallow-submodules \
  https://github.com/telegramdesktop/tdesktop.git tdesktop
[[ "$(git -C tdesktop rev-parse HEAD)" == 2ace1e894515be4cf8c9e9c69347346404effe42 ]]
export GIT_COMMITTER_NAME='github-actions[bot]'
export GIT_COMMITTER_EMAIL='41898282+github-actions[bot]@users.noreply.github.com'
python3 tele/tele.py --tdesktop "$PWD/tdesktop" apply
