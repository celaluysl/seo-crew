#!/usr/bin/env bash
# seo-crew kurulumu: skills/ ve agents/ altındaki her şeyi ~/.claude altına kopyalar,
# ölçüm araçlarını kurar (yalıtılmış Python ortamı + Chromium).
set -euo pipefail

src="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
claude_dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
araclar="$claude_dir/seo-crew-tools"

[[ -f "$src/tools/seo-crew" ]] || { echo "Eksik dosya: tools/seo-crew" >&2; exit 1; }

echo "seo-crew kuruluyor → $claude_dir"
mkdir -p "$claude_dir/skills" "$claude_dir/agents" "$araclar"

for skill in "$src"/skills/*/; do
    [[ -f "$skill/SKILL.md" ]] || continue
    ad="$(basename "$skill")"
    hedef="$claude_dir/skills/$ad"
    mkdir -p "$hedef"
    cp -R "${skill%/}/." "$hedef/"
    echo "  Skill: $ad"
done

for ajan in "$src"/agents/*.md; do
    [[ -f "$ajan" ]] || continue
    cp "$ajan" "$claude_dir/agents/"
    echo "  Ajan:  $(basename "${ajan%.md}")"
done

# Araç kodunu güncelle; var olan Python ortamına ve Chromium'a dokunma
mkdir -p "$araclar/seocrew"
cp "$src"/tools/seocrew/*.py "$araclar/seocrew/"
cp "$src/tools/seo-crew" "$src/tools/requirements.txt" "$araclar/"
chmod +x "$araclar/seo-crew"
echo "  Araçlar: $araclar"

"$araclar/seo-crew" kur
"$araclar/seo-crew" durum || true

echo
echo "Kurulum tamam. Claude Code'da yeni bir oturum açıp şunu yazın:"
echo "  /seo https://siteniz.com          (genel analiz)"
echo "  /seo-teknik https://siteniz.com   (yalnızca teknik denetim)"
