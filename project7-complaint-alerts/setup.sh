#!/bin/sh
# One-time setup: makes passwords, starts the services, loads the workflows.
# Safe to run again; it keeps your passwords, data and workflow changes.
set -e
cd "$(dirname "$0")"

if ! docker info >/dev/null 2>&1; then
  echo "Docker isn't running. Open Docker Desktop, wait for it to start, then run this again."
  exit 1
fi

if [ ! -f .env ]; then
  umask 077
  {
    echo "POSTGRES_PASSWORD=$(openssl rand -hex 16)"
    echo "N8N_ENCRYPTION_KEY=$(openssl rand -hex 32)"
    echo "TIMEZONE=America/Chicago"
  } > .env
  echo "Created .env with new random passwords."
fi
. ./.env

docker compose up -d --wait postgres
docker compose up -d

wait_for_n8n() {
  echo "Waiting for n8n to start..."
  tries=0
  until docker compose exec -T n8n wget -qO- http://127.0.0.1:5678/healthz/readiness >/dev/null 2>&1; do
    tries=$((tries + 1))
    if [ "$tries" -gt 90 ]; then
      echo "n8n did not start. See what happened with: docker compose logs n8n"
      exit 1
    fi
    sleep 2
  done
}
wait_for_n8n

# n8n encrypts these logins before storing them. They are never written to a file in this folder.
docker compose exec -T n8n sh -c 'cat > /tmp/c.json && n8n import:credentials --input=/tmp/c.json; rc=$?; rm -f /tmp/c.json; exit $rc' <<JSON
[
  {"id": "complaintsDb", "name": "Complaints database", "type": "postgres",
   "data": {"host": "postgres", "port": 5432, "database": "complaints", "user": "complaints",
            "password": "$POSTGRES_PASSWORD", "ssl": "disable"}},
  {"id": "localOllama", "name": "Ollama on this computer", "type": "ollamaApi",
   "data": {"baseUrl": "http://host.docker.internal:11434"}},
  {"id": "localMailpit", "name": "Mailpit test inbox", "type": "smtp",
   "data": {"host": "mailpit", "port": 1025, "secure": false, "disableStartTls": true}}
]
JSON

if docker compose exec -T n8n n8n list:workflow 2>/dev/null | grep -q complaintAlerts01; then
  echo "The workflows are already in n8n, so they were left as they are."
else
  for f in workflows/*.json; do
    docker compose exec -T n8n sh -c 'cat > /tmp/w.json && n8n import:workflow --input=/tmp/w.json; rc=$?; rm -f /tmp/w.json; exit $rc' < "$f"
  done
  # n8n only uses the failure email once it is published.
  docker compose exec -T n8n n8n publish:workflow --id=complaintErrors1
fi

echo
echo "Ready."
echo "  n8n:         http://localhost:5678   (the first visit asks you to create a local login)"
echo "  Alert inbox: http://localhost:8025"
