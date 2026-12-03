# MLTB Dashboard

Independent Docker dashboard for an existing mirror-leech-telegram-bot installation.

## Current status
- Responsive web app, HTTP Basic authentication, Docker isolation, and a frontend are included.
- No sample or fake task data is displayed.
- Live tasks, host metrics, and cancellation require the in-process MLTB bridge in bridge/.
- Torrent selection uses MLTB's existing /app/files/torrent endpoint and nested file-tree payload. No torrent management actions are added.
- Deploying this repository alone does not change the running bot.

## Deployment
- Dashboard port: 8088
- Authentication: HTTP Basic username/password
- Runtime: separate Docker container
- Persistent volume: dashboard_data

Copy .env.example to .env and replace all CHANGE_ values. Use a long random password and API token. Set DASHBOARD_PUBLIC_ORIGIN to the exact browser origin. The compose file maps host.docker.internal to the Docker host; MLTB_API_URL defaults to the existing MLTB web server on port 80. Confirm the actual listening port before deployment.

Do not expose the MLTB bridge API on an untrusted network. Use HTTPS for the dashboard and restrict the MLTB web/API port with firewall rules. Never publish .env or bot secrets.

After the bridge patch is installed and backed up, run docker compose up -d --build.

## Bridge API contract
GET /api/dashboard/v1/health
GET /api/dashboard/v1/tasks
GET /api/dashboard/v1/server
POST /api/dashboard/v1/tasks/{gid}/cancel

The adapter currently restricts cancellation to tasks owned by Config.OWNER_ID.

Compatibility baseline: MLTB commit 7cd30a4d8a4ea0661e3d26753d162cce7a38f97d.
