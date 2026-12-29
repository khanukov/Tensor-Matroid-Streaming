#!/usr/bin/env bash
# Invoked only on an explicit draft request after the verification job.
set -euo pipefail
tag=v1.0.0
: "${GITHUB_SHA:?Missing verified commit}"
: "${GITHUB_REPOSITORY:?Missing repository}"
export GH_REPO="$GITHUB_REPOSITORY"
[[ "$GH_REPO" == khanukov/Tensor-Matroid-Streaming ]]
[[ "$(git rev-parse HEAD)" == "$GITHUB_SHA" ]]
[[ "$(gh api "repos/$GH_REPO/commits/main" --jq '.sha')" == "$GITHUB_SHA" ]]

files=(Connectivity-All-Fields.pdf Connectivity-arXiv.zip cite-this-work.bib)
stage() {
  local commit="$1" dir="$2" file
  mkdir -p "$dir"
  for file in "${files[@]}"; do
    git show "$commit:paper/$file" > "$dir/$file"
  done
  (cd "$dir" && sha256sum "${files[@]}" > SHA256SUMS)
}

snapshot() {
  gh release view "$tag" --json isDraft,assets,targetCommitish,url,databaseId,body > "$1"
  jq -e '.isDraft and (.assets | length == 4)' "$1" >/dev/null
}

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
stage "$GITHUB_SHA" "$work/new"
existing=$(gh release list --limit 100 --json tagName --jq '.[].tagName')
if grep -Fxq "$tag" <<< "$existing"; then
  snapshot "$work/old.json"
  previous=$(jq -r '.targetCommitish' "$work/old.json")
  [[ "$previous" =~ ^[0-9a-f]{40}$ ]]
  git merge-base --is-ancestor "$previous" "$GITHUB_SHA"
  stage "$previous" "$work/expected"
  # Refuse to overwrite manually changed files or release notes.
  gh release download "$tag" --dir "$work/old"
  diff -qr "$work/expected" "$work/old"
  git show "$previous:RELEASE_NOTES.md" > "$work/old.md"
  jq -e --rawfile notes "$work/old.md" '(.body | gsub("\\r";"") | sub("\\n+$";"")) == ($notes | sub("\\n+$";""))' "$work/old.json" >/dev/null
  snapshot "$work/again.json"
  jq -se 'map({databaseId,body,targetCommitish,ids:([.assets[].id] | sort)}) | .[0] == .[1]' \
    "$work/old.json" "$work/again.json" >/dev/null
  changes=()
  for file in "${files[@]}" SHA256SUMS; do
    if ! cmp -s "$work/new/$file" "$work/old/$file"; then
      changes+=("$work/new/$file")
    fi
  done
  if (( ${#changes[@]} )); then
    gh release upload "$tag" --clobber "${changes[@]}"
  fi
  gh release edit "$tag" --draft --target "$GITHUB_SHA" --notes-file RELEASE_NOTES.md
else
  gh release create "$tag" --draft --target "$GITHUB_SHA" \
    --title "Tensor Matroid Streaming $tag" --notes-file RELEASE_NOTES.md "$work/new"/*
fi

snapshot "$work/draft.json"
jq -e --arg sha "$GITHUB_SHA" --rawfile notes RELEASE_NOTES.md \
  '(.targetCommitish == $sha) and ((.body | gsub("\\r";"") | sub("\\n+$";"")) == ($notes | sub("\\n+$";"")))' "$work/draft.json"
if [[ -e "$work/old.json" ]]; then
  [[ "$(jq .databaseId "$work/old.json")" == "$(jq .databaseId "$work/draft.json")" ]]
fi
gh release download "$tag" --dir "$work/final"
diff -qr "$work/new" "$work/final"
(cd "$work/final" && sha256sum -c SHA256SUMS)
jq -r '.url' "$work/draft.json" | tee -a "$GITHUB_STEP_SUMMARY"
