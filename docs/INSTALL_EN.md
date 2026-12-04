# MLTB Dashboard — English installation guide

> Development release. It has not yet been installed or validated on a live VPS. Do not treat the dashboard as production-ready until the bridge, live task data, cancellation and torrent selection have been tested.

## Requirements
- Ubuntu VPS with Docker Engine and Docker Compose plugin.
- Existing MLTB deployment.
- SSH access and a verified backup.
- MLTB source matching baseline commit `7cd30a4d8a4ea0661e3d26753d162cce7a38f97d`.

## 1. Clone the dashboard
```bash
cd /opt
git clone https://github.com/Mpmsat/MLTB-Dashboard.git
cd MLTB-Dashboard
```

## 2. Back up the current bot
Adjust paths and container/image names to your actual deployment:
```bash
tar -czf /root/mirrorbot-backup-$(date +%F-%H%M).tar.gz /root/mirrorbot
docker inspect <MLTB_CONTAINER_NAME> > /root/mltb-container-inspect.json
docker image inspect <MLTB_IMAGE_NAME> > /root/mltb-image-inspect.json
```
Do not remove or recreate the current bot container until its exact environment, mounts, network and start command have been recorded.

## 3. Apply the in-process bridge patch
Task objects live in the MLTB Python process, so the separate dashboard container needs a small authenticated router inside that process.

```bash
python3 bridge/apply_mltb_patch.py --mltb-dir /root/mirrorbot
```
The installer creates backups and only patches the recognized target layout. Review the diff. It does not restart MLTB.

## 4. Configure the shared API token
Generate a secret:
```bash
openssl rand -hex 32
```
Set it as `DASHBOARD_API_TOKEN` in the MLTB process environment and as `MLTB_API_TOKEN` in the dashboard `.env`. The values must match. Never commit or share the token.

Preserve the existing MLTB container environment when rebuilding it. The exact rebuild/recreate command depends on the current deployment and must be prepared from its inspected configuration; do not blindly replace the running container.

## 5. Configure the dashboard
```bash
cp .env.example .env
nano .env
```
Set a unique username, a long password, the shared token, and the correct bridge URL. The example bridge URL is `http://host.docker.internal:80`; confirm that the MLTB web server actually listens on port 80 and is reachable from the dashboard container.

For SSH-tunnel access, set `DASHBOARD_PUBLIC_ORIGIN=http://localhost:8088`. For a public deployment, use the exact HTTPS origin of your reverse proxy.

## 6. Start the dashboard
```bash
docker compose config
docker compose up -d --build
docker compose ps
docker compose logs --tail=100 dashboard
```
The compose file binds port 8088 to loopback by default; it is not exposed directly to the public internet.

## 7. Open it securely
From your local device:
```bash
ssh -L 8088:127.0.0.1:8088 root@SERVER_IP
```
While the SSH session is active, open `http://localhost:8088` and sign in.

For permanent remote access, configure a domain, HTTPS certificate and reverse proxy. Do not expose plain HTTP Basic authentication to the public internet.

## 8. Verify integration
After the bridge is installed and the matching token is configured, refresh the dashboard. Verify live task names, statuses, progress and host metrics. Test cancellation only with a disposable test task. Test torrent file selection against a test torrent and confirm the selected file set in MLTB.

If integration fails:
```bash
docker compose logs --tail=200 dashboard
docker logs --tail=200 <MLTB_CONTAINER_NAME>
```

## Updating and rollback
Back up `.env` and the persistent Docker volume first.

Update:
```bash
git pull --ff-only
docker compose up -d --build
```

Record the current revision before updates:
```bash
git rev-parse HEAD
```

Rollback:
```bash
git checkout <PREVIOUS_COMMIT_SHA>
docker compose up -d --build
```
Return to the main branch after the rollback:
```bash
git switch main
```

## Security notes
- Keep the bridge API on a private interface/network and protect it with a strong bearer token.
- Use HTTPS for browser access.
- Do not expose the MLTB web server/API unnecessarily.
- Never commit `.env`, tokens, bot config or backups.
- Torrent UI is limited to file selection; it is not a torrent-management console.
- Completion history and error history are not implemented yet.

## Official documentation
- [MLTB upstream](https://github.com/anasty17/mirror-leech-telegram-bot)
- [Install Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [Install Docker Compose plugin](https://docs.docker.com/compose/install/linux/)
- [Docker Compose](https://docs.docker.com/compose/)
- [FastAPI deployment](https://fastapi.tiangolo.com/deployment/)
- [GitHub cloning guide](https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository)
