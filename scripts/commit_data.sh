#!/usr/bin/env bash
# Otomasyonun TEK commit yolu. Yalnız research/ ve reports/ altını commit'ler ve iter.
# Bu klasörlerin dışında değişiklik varsa (kod, ayar, workflow) hiçbir şey commit'lemeden durur.
# Kullanım: scripts/commit_data.sh "<commit mesajı>"
set -euo pipefail

msg="${1:-lab: veri güncellemesi}"
branch="${LAB_PUSH_BRANCH:-${GITHUB_REF_NAME:-$(git rev-parse --abbrev-ref HEAD)}}"

mkdir -p research reports
git add -A -- research reports

other="$(git status --porcelain --untracked-files=all | grep -vE '^.. "?(research|reports)/' || true)"
if [ -n "$other" ]; then
  echo "REDDEDİLDİ: research/ ve reports/ dışında değişiklik var; commit yapılmadı:" >&2
  echo "$other" >&2
  exit 1
fi
python scripts/security_check.py --bot-diff

if git diff --cached --quiet; then
  echo "Değişiklik yok; commit atlanıyor."
  exit 0
fi

git -c user.name="savran-lab-bot" \
    -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
    commit -q -m "$msg"

for i in 1 2 3; do
  if git push origin "HEAD:refs/heads/${branch}"; then
    echo "İtildi: ${branch}"
    exit 0
  fi
  echo "Push başarısız (deneme $i); uzak dal çekilip yeniden deneniyor." >&2
  git pull --rebase --no-edit origin "$branch" || { git rebase --abort || true; }
  sleep $((i * 5))
done
echo "Push 3 denemede başarısız." >&2
exit 1
