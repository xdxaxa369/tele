#!/usr/bin/env bash
set -euo pipefail

action=$1
label=$2

case "$action" in
  open)
    export TITLE=$3
    body=$4
    ;;
  close)
    comment=$3
    ;;
  *)
    echo "usage: $0 open LABEL TITLE BODY_FILE | close LABEL COMMENT" >&2
    exit 2
    ;;
esac

issues_enabled=$(gh repo view --json hasIssuesEnabled --jq .hasIssuesEnabled)
if [ "$issues_enabled" = false ]; then
  {
    if [ "$action" = open ]; then
      printf '### %s\n\n' "$TITLE"
      cat -- "$body"
    else
      printf '%s\n' "$comment"
    fi
    printf '\n'
  } >> "${GITHUB_STEP_SUMMARY:-/dev/stdout}"
  exit 0
fi

case "$action" in
  open)
    gh label create "$label" --color d73a4a --force > /dev/null
    number=$(gh issue list --state open --label "$label" --json number,title \
      --jq '.[] | select(.title == env.TITLE) | .number' | head -n1)
    if [ -z "$number" ]; then
      gh issue create --title "$TITLE" --label "$label" --body-file "$body"
      exit 0
    fi
    latest=$(gh issue view "$number" --json body,comments --jq '[.body] + [.comments[].body] | last')
    if [ "$latest" = "$(cat "$body")" ]; then
      echo "issue #$number already says this"
    else
      gh issue comment "$number" --body-file "$body"
    fi
    ;;
  close)
    numbers=$(gh issue list --state open --label "$label" --json number --jq '.[].number')
    for number in $numbers; do
      gh issue close "$number" --comment "$comment"
    done
    ;;
esac
