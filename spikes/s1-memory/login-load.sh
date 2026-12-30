#!/bin/sh
# Logs the test user in LOGINS times, PARALLEL at a time, and counts the HTTP status codes.
# Uses the password grant: it exercises password hashing and token issuing, not the login page.
set -eu
url="http://keycloak:8080/realms/spike/protocol/openid-connect/token"
export url
start=$(date +%s)
seq "$LOGINS" | xargs -P "$PARALLEL" -I{} sh -c \
  'curl -s -o /dev/null -w "%{http_code}\n" --max-time 30 -d grant_type=password -d client_id=spike-load -d username=spike-user -d password=spike-only-dummy "$url" || true' \
  | sort | uniq -c
echo "seconds: $(( $(date +%s) - start ))"
