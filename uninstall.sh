#!/usr/bin/env bash
# seo-crew kaldırma: bu deponun kurduğu skill'leri, ajanları ve ölçüm araçlarını
# (Python ortamı ve Chromium dahil) siler. Raporlarınıza (seo-raporlari/) dokunmaz.
set -euo pipefail

src="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
claude_dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
hedefler=("$claude_dir/seo-crew-tools")

for skill in "$src"/skills/*/; do
    hedefler+=("$claude_dir/skills/$(basename "$skill")")
done
for ajan in "$src"/agents/*.md; do
    hedefler+=("$claude_dir/agents/$(basename "$ajan")")
done

echo "Şunlar silinecek:"
for h in "${hedefler[@]}"; do [[ -e "$h" ]] && echo "  $h"; done
read -r -p "Devam edilsin mi? (e/h) " cevap
[[ "$cevap" == "e" || "$cevap" == "E" ]] || { echo "İptal edildi."; exit 0; }

for h in "${hedefler[@]}"; do [[ -e "$h" ]] && rm -rf "$h"; done
echo "seo-crew kaldırıldı."
