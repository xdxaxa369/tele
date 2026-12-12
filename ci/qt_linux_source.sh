#!/usr/bin/env bash
set -euo pipefail
upstream=$(tr -d '[:space:]' < tele/UPSTREAM)
[[ "$upstream" == v7.5.2 && "$TAG" =~ ^qt-v7\.5\.2\.([1-9][0-9]{0,9})$ ]]
(( BASH_REMATCH[1] <= 4294967295 ))
git -C tele merge-base --is-ancestor "refs/tags/$TAG" HEAD
git -c advice.detachedHead=false clone --quiet --depth 1 --branch "$upstream" --recurse-submodules --shallow-submodules \
  https://github.com/telegramdesktop/tdesktop.git tdesktop
[[ "$(git -C tdesktop rev-parse HEAD)" == 1044202c31df95c49a2773fddca6ddb8797b0048 ]]
export GIT_COMMITTER_NAME='github-actions[bot]'
export GIT_COMMITTER_EMAIL='41898282+github-actions[bot]@users.noreply.github.com'
python3 tele/tele.py --tdesktop "$PWD/tdesktop" apply
