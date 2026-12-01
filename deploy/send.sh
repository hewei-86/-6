#!/usr/bin/env bash
set -euo pipefail

release_tag=${1:?Expected commit SHA}
[[ "$release_tag" =~ ^[a-f0-9]{40}$ ]]
for name in DEPLOY_HOST DEPLOY_USER DEPLOY_SSH_KEY DEPLOY_KNOWN_HOSTS; do
  [[ -n "${!name:-}" ]] || { printf 'Missing GitHub Actions secret %s\n' "$name" >&2; exit 1; }
done
[[ "$DEPLOY_HOST" =~ ^[A-Za-z0-9][A-Za-z0-9.-]*$ ]]
[[ "$DEPLOY_USER" =~ ^[A-Za-z0-9_][A-Za-z0-9_-]*$ ]]
port=${DEPLOY_PORT:-22}
[[ "$port" =~ ^[0-9]{1,5}$ ]] && (( 10#$port >= 1 && 10#$port <= 65535 ))

umask 077
scratch=$(mktemp -d)
trap 'rm -f -- "$scratch/key" "$scratch/known_hosts"; rmdir -- "$scratch"' EXIT
printf '%s\n' "$DEPLOY_SSH_KEY" > "$scratch/key"
printf '%s\n' "$DEPLOY_KNOWN_HOSTS" > "$scratch/known_hosts"

receive=$(git show "$release_tag:deploy/receive.sh")
git archive --format=tar.gz "$release_tag" docker-compose.yml backend frontend admin deploy |
  ssh -p "$port" -i "$scratch/key" -o BatchMode=yes -o IdentitiesOnly=yes \
    -o StrictHostKeyChecking=yes -o UserKnownHostsFile="$scratch/known_hosts" -o ConnectTimeout=15 \
    "$DEPLOY_USER@$DEPLOY_HOST" "RELEASE_TAG=$release_tag bash -c $(printf '%q' "$receive")"
