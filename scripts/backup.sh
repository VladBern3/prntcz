#!/usr/bin/env sh
# Back up the Docker Compose deployment: Postgres (custom-format dump) + uploaded files.
#   scripts/backup.sh [dir]        -> dir/prnt-<timestamp>.dump, dir/prnt-<timestamp>-uploads.tar.gz
# Qdrant is not backed up: it is rebuilt from knowledge/ on start (KNOWLEDGE_SYNC_ON_START).
# Backups contain customer data: keep them out of Git (backups/ is ignored) and encrypted at rest.
set -eu
export MSYS_NO_PATHCONV=1  # Git Bash on Windows: keep container paths as they are
cd "$(dirname "$0")/.."
dir=${1:-backups}
mkdir -p "$dir"
ts=$(date +%Y%m%d-%H%M%S)

docker compose exec -T postgres sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' \
  > "$dir/prnt-$ts.dump"
docker compose exec -T backend tar -C /app/var -czf - uploads > "$dir/prnt-$ts-uploads.tar.gz"

ls -l "$dir/prnt-$ts.dump" "$dir/prnt-$ts-uploads.tar.gz"
echo "backup ok: $dir/prnt-$ts"
