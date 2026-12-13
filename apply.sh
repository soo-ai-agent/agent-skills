#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
project="$(pwd)"
target=".claude/skills"

case "$here" in
  "$project"/*) from_project="${here#"$project"/}" ;;
  *)
    echo "프로젝트 최상위에서 실행합니다. 이 저장소는 프로젝트 안에 있어야 합니다." >&2
    exit 1
    ;;
esac

if [ "$#" -eq 0 ]; then
  echo "사용: $0 <그룹>..." >&2
  echo "그룹: $(ls "$here/skills" | tr '\n' ' ')" >&2
  exit 1
fi

mkdir -p "$target"
for group in "$@"; do
  if [ ! -d "$here/skills/$group" ]; then
    echo "그룹이 없습니다: $group" >&2
    exit 1
  fi
  for skill in "$here/skills/$group"/*/; do
    name="$(basename "$skill")"
    link="$target/$name"
    if [ -e "$link" ] && [ ! -L "$link" ]; then
      echo "건너뜀: $name (프로젝트에 같은 이름의 폴더가 있습니다)" >&2
      continue
    fi
    ln -sfn "../../$from_project/skills/$group/$name" "$link"
    echo "연결: $name ($group)"
  done
done
