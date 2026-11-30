#!/usr/bin/env bash
# lab-data dalını ./lab-data klasörüne hazırlar (prepare) ya da değişiklikleri iter (publish).
# Kod main dalında, üretilen veri (araştırma, deney sonuçları, raporlar) lab-data dalında tutulur.
# Kullanım: scripts/data_branch.sh prepare|publish "<commit mesajı>"
set -euo pipefail

BRANCH="${LAB_DATA_BRANCH:-lab-data}"
DIR="${LAB_DATA_DIR:-lab-data}"
REMOTE="${LAB_DATA_REMOTE:-origin}"

case "${1:-}" in
  prepare)
    if git ls-remote --exit-code --heads "$REMOTE" "$BRANCH" >/dev/null 2>&1; then
      git fetch --depth=50 "$REMOTE" "$BRANCH"
      git worktree add -B "$BRANCH" "$DIR" FETCH_HEAD
    else
      echo "'$BRANCH' dalı yok; boş (orphan) dal oluşturuluyor."
      git worktree add --detach "$DIR"
      git -C "$DIR" checkout --orphan "$BRANCH"
      git -C "$DIR" rm -rfq . >/dev/null 2>&1 || true
      git -C "$DIR" clean -fdxq
    fi
    ;;
  publish)
    msg="${2:-lab: veri güncellemesi}"
    git -C "$DIR" add -A
    if git -C "$DIR" diff --cached --quiet; then
      echo "Değişiklik yok; push atlanıyor."
      exit 0
    fi
    git -C "$DIR" -c user.name="savran-lab-bot" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
      commit -q -m "$msg"
    for i in 1 2 3; do
      if git -C "$DIR" push "$REMOTE" "HEAD:refs/heads/$BRANCH"; then exit 0; fi
      echo "Push başarısız (deneme $i); uzak dal çekilip yeniden deneniyor."
      git -C "$DIR" pull --rebase "$REMOTE" "$BRANCH" || true
      sleep $((i * 5))
    done
    echo "Push 3 denemede başarısız." >&2
    exit 1
    ;;
  *)
    echo "Kullanım: $0 prepare|publish [mesaj]" >&2
    exit 2
    ;;
esac
