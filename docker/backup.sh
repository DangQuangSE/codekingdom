#!/bin/sh
# Mỗi ngày một bản, giữ 14 bản gần nhất.
set -eu
while true; do
  name="codekingdom-$(date +%Y%m%d-%H%M%S).dump"
  # Ghi ra file tạm trước, để bản sao lưu dở dang không bị nhầm là bản tốt.
  if pg_dump --format=custom --file="/backups/$name.tmp"; then
    mv "/backups/$name.tmp" "/backups/$name"
    ls -1t /backups/*.dump | tail -n +15 | xargs -r rm --
    echo "Đã sao lưu $name"
  else
    rm -f "/backups/$name.tmp"
    echo "Sao lưu thất bại" >&2
  fi
  sleep 86400
done
