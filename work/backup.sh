#!/bin/bash
# backup.sh "<what was done>" [zip]: brings the backup folder up to date, commits it, pushes it if a place on GitHub is known; with "zip" also writes /home/user/ntraholic-backup.zip
S=/tmp/claude-0/s/686048721286/scratchpad; python3 -I $S/v2/72/sync.py || exit 1
save() { cd $1 || return 1; [ -d .git ] || git init -q -b main .; [ -f .gitignore ] || printf '__pycache__/\n*.pyc\nbuild/\n' > .gitignore
if grep -rIlE 'proton\.me|ghp_[A-Za-z0-9]{20}|github_pat_|BEGIN [A-Z ]*PRIVATE KEY' --exclude-dir=.git --exclude=backup.sh . | head -3 | grep .; then echo "private data in these files, nothing committed"; return 1; fi
git add -A; git diff --cached --quiet && echo "nothing new" || { git commit -q -F - <<M
$2

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_018hsSzBLPWX5jwfr53hJ7Pn
M
git log --oneline -1; }; }
save /home/user/ntraholic-backup "$1"; R=/home/user/ntraholic-ps-vita
if [ -d $R/.git ] && save $R "$1"; then for w in 0 2 4 8 16; do sleep $w; git push -q -u origin main 2>&1 | tail -3 | cut -c1-300; [ ${PIPESTATUS[0]} = 0 ] && break; done; [ "$(git ls-remote origin refs/heads/main | cut -f1)" = "$(git rev-parse HEAD)" ] && echo "pushed: GitHub has $(git rev-parse --short HEAD)" || echo "NOT PUSHED"; fi
[ "$2" = zip ] && { cd /home/user/ntraholic-backup && git archive --format=zip --prefix=ntraholic-backup/ -o /home/user/ntraholic-backup.zip HEAD; ls -la /home/user/ntraholic-backup.zip | awk '{print $5,$9}'; }; exit 0
