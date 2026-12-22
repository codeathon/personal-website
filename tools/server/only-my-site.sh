#!/bin/bash
# Stops other websites from showing the photos and streams straight from this server. Run once on the server:  sudo bash only-my-site.sh
# It adds a check inside the nginx "location" blocks for /photos/ and /media/: a request sent by a page on another site gets
# 403. Opening a file directly, search engines and link previews still work. It keeps a backup, and puts it back if nginx objects.
set -eu
DIR=${NGINX_DIR:-/etc/nginx}; STAMP=$(date +%Y%m%d-%H%M%S); BACKUP=${BACKUP_DIR:-/root}/nginx-before-$STAMP
FILES=$(grep -RlE 'location[^{#]*/(photos|media)/' "$DIR" --include='*.conf' --include='*' 2>/dev/null | xargs -r -n1 readlink -f | sort -u)
[ -n "$FILES" ] || { echo "No location for /photos/ or /media/ found under $DIR. Nothing changed."; exit 1; }
cp -a "$DIR" "$BACKUP"; echo "Backup: $BACKUP"
for f in $FILES; do
  grep -q valid_referers "$f" && { echo "Already done: $f"; continue; }
  sed -E -i '/^[[:space:]]*#/! s@(location[^{#]*/(photos|media)/[^{]*\{)@\1 valid_referers none blocked rohitainapure.com *.rohitainapure.com; if ($invalid_referer) { return 403; }@' "$f"
  echo "Changed: $f"
done
if nginx -t ${NGINX_ARGS:-}; then ${RELOAD:-systemctl reload nginx}; echo "Done."; else
  for f in $FILES; do cp -a "$BACKUP/${f#$(readlink -f "$DIR")/}" "$f"; done; echo "nginx refused the change; everything was put back."; exit 1; fi
