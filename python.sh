
#!/usr/bin/env bash
# Run python inside the docker-compose `web` service so it behaves like local `python`.
# Use `pipefail` when running under Bash; some shells (dash/sh) don't support it.
set -eu
if [ -n "${BASH_VERSION:-}" ]; then
	set -o pipefail
fi

SERVICE=web

# If there is a running container for the service, use exec to reuse it, otherwise run a one-off container.
#is_running() {
#	docker compose ps --services --filter "status=running" | grep -q "^${SERVICE}$" 2>/dev/null
#}
$is_running = true

if is_running; then
	# If stdin is a TTY, pass -it to docker compose exec
	if [ -t 0 ]; then
		docker compose exec ${SERVICE} python "$@"
	else
		docker compose exec ${SERVICE} python "$@" <&0
	fi
else
	# Start a one-off container with the service configuration
	docker compose run --rm ${SERVICE} python "$@"
fi

