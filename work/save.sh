#!/bin/bash
# Sauvegarde du travail sur GitHub (branche hs-work de quiz-nexity)
set -e
rm -rf /home/claude/hs-save/work && mkdir -p /home/claude/hs-save/work && (cd /home/claude/hs-work && tar --exclude="orig-*.json" -cf - .) | tar -xf - -C /home/claude/hs-save/work
cd /home/claude/hs-save
git add -A
git -c user.name="dancskapro-jpg" -c user.email="dan.cska.pro@gmail.com" commit -q -m "Sauvegarde travail HORS SUJET $(date -u +%FT%TZ)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01UHTq1vGD3q9pwXYzcpvLiU" || true
git push -q origin hs-work 2>&1 | tail -2
echo saved
