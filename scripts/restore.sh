#!/usr/bin/env sh
# Restore a Postgres dump made by scripts/backup.sh.
#
#   scripts/restore.sh backups/prnt-<ts>.dump
#       Restore TEST (default): loads the dump into a scratch database "prnt_restore_check" and
#       compares row counts with the live database. Safe to run at any time.
#
#   CONFIRM=yes scripts/restore.sh backups/prnt-<ts>.dump --live [backups/prnt-<ts>-uploads.tar.gz]
#       Real restore: replaces the live database (and uploads, if given). Stop the API first:
#       docker compose stop backend; afterwards: docker compose start backend.
set -eu
export MSYS_NO_PATHCONV=1  # Git Bash on Windows: keep container paths as they are
cd "$(dirname "$0")/.."
dump=${1:?usage: scripts/restore.sh <file.dump> [--live [uploads.tar.gz]]}
mode=${2:-check}
tables="users auth_sessions designs assets quotes conversations chat_messages feedback audit_events"

psql_in() { # database, sql
  docker compose exec -T postgres sh -c "psql -U \"\$POSTGRES_USER\" -d $1 -At -c \"$2\""
}

if [ "$mode" = "--live" ]; then
  [ "${CONFIRM:-}" = "yes" ] || { echo "refusing: set CONFIRM=yes for a live restore" >&2; exit 2; }
  docker compose exec -T postgres sh -c \
    'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner' < "$dump"
  if [ -n "${3:-}" ]; then
    docker compose run --rm --no-deps -T --entrypoint sh backend \
      -c 'rm -rf /app/var/uploads/* && tar -C /app/var -xzf -' < "$3"
  fi
  echo "live restore done; start the API: docker compose start backend"
  exit 0
fi

target=prnt_restore_check
docker compose exec -T postgres sh -c \
  "dropdb -U \"\$POSTGRES_USER\" --if-exists $target && createdb -U \"\$POSTGRES_USER\" $target"
docker compose exec -T postgres sh -c \
  "pg_restore -U \"\$POSTGRES_USER\" -d $target --no-owner --exit-on-error" < "$dump"

live_db=$(docker compose exec -T postgres sh -c 'echo $POSTGRES_DB' | tr -d '\r')
status=0
printf "%-16s %8s %8s\n" table restored live
for t in $tables; do
  r=$(psql_in $target "SELECT count(*) FROM $t" | tr -d '\r')
  l=$(psql_in "$live_db" "SELECT count(*) FROM $t" | tr -d '\r')
  printf "%-16s %8s %8s\n" "$t" "$r" "$l"
  # Live may have grown since the dump; fewer restored rows than live is expected then.
  [ "$r" -le "$l" ] || status=1
done
ver=$(psql_in $target "SELECT version_num FROM alembic_version" | tr -d '\r')
echo "schema revision: $ver"
docker compose exec -T postgres sh -c "dropdb -U \"\$POSTGRES_USER\" $target"
[ $status -eq 0 ] && echo "restore check ok" || { echo "restore check FAILED" >&2; exit 1; }
