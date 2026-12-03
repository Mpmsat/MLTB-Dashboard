import hmac
import os
import re
from pathlib import Path
from typing import Any
import httpx
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import FileResponse, JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles

APP_DIR = Path(__file__).parent
security = HTTPBasic(auto_error=False)
USERNAME = os.getenv("DASHBOARD_USERNAME", "")
PASSWORD = os.getenv("DASHBOARD_PASSWORD", "")
PUBLIC_ORIGIN = os.getenv("DASHBOARD_PUBLIC_ORIGIN", "").rstrip("/")
MLTB_API_URL = os.getenv("MLTB_API_URL", "").rstrip("/")
MLTB_API_TOKEN = os.getenv("MLTB_API_TOKEN", "")
VERIFY_TLS = os.getenv("MLTB_VERIFY_TLS", "true").lower() == "true"
app = FastAPI(title="MLTB Dashboard", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")

def configured():
    if not all((USERNAME, PASSWORD, MLTB_API_URL, MLTB_API_TOKEN)):
        raise HTTPException(503, "Dashboard is not fully configured")
    if PASSWORD.startswith("CHANGE_") or MLTB_API_TOKEN.startswith("CHANGE_"):
        raise HTTPException(503, "Replace example secrets before use")

async def require_login(credentials: HTTPBasicCredentials | None = Depends(security)):
    configured()
    if credentials is None:
        raise HTTPException(401, "Authentication required", headers={"WWW-Authenticate":"Basic"})
    ok_user = hmac.compare_digest(credentials.username.encode(), USERNAME.encode())
    ok_pass = hmac.compare_digest(credentials.password.encode(), PASSWORD.encode())
    if not (ok_user and ok_pass):
        raise HTTPException(401, "Invalid credentials", headers={"WWW-Authenticate":"Basic"})
    return credentials.username

async def require_same_origin(request: Request):
    origin = request.headers.get("origin", "").rstrip("/")
    if not PUBLIC_ORIGIN or origin != PUBLIC_ORIGIN:
        raise HTTPException(403, "Invalid request origin")
    if request.headers.get("x-requested-with") != "XMLHttpRequest":
        raise HTTPException(403, "Missing request header")

async def bridge(method: str, path: str, payload: dict[str, Any] | None = None):
    headers = {"Authorization": "Bearer " + MLTB_API_TOKEN}
    try:
        async with httpx.AsyncClient(base_url=MLTB_API_URL, headers=headers,
                                     timeout=httpx.Timeout(15, connect=5),
                                     verify=VERIFY_TLS) as client:
            response = await client.request(method, path, json=payload)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(exc.response.status_code, "MLTB bridge rejected request")
    except (httpx.HTTPError, ValueError):
        raise HTTPException(502, "Cannot reach MLTB bridge")

@app.get("/")
async def home(_: str = Depends(require_login)):
    return FileResponse(APP_DIR / "static" / "index.html")

@app.get("/api/health")
async def health(_: str = Depends(require_login)):
    result = await bridge("GET", "/api/dashboard/v1/health")
    return {"dashboard":"online", "integration":result}

@app.get("/api/tasks")
async def tasks(_: str = Depends(require_login)):
    return await bridge("GET", "/api/dashboard/v1/tasks")

@app.get("/api/server")
async def server(_: str = Depends(require_login)):
    return await bridge("GET", "/api/dashboard/v1/server")

@app.post("/api/tasks/{gid}/cancel")
async def cancel_task(gid: str, _: str = Depends(require_login),
                      __: None = Depends(require_same_origin)):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", gid):
        raise HTTPException(400, "Invalid task identifier")
    return await bridge("POST", "/api/dashboard/v1/tasks/" + gid + "/cancel", {})

@app.get("/api/torrent/files")
async def torrent_files(gid: str, pin: str, _: str = Depends(require_login)):
    if not gid or len(gid) > 128 or not pin.isdigit() or len(pin) != 4:
        raise HTTPException(400, "Invalid selector parameters")
    headers = {"Authorization":"Bearer " + MLTB_API_TOKEN}
    try:
        async with httpx.AsyncClient(base_url=MLTB_API_URL, headers=headers,
                                     timeout=15, verify=VERIFY_TLS) as client:
            response = await client.get("/app/files/torrent", params={"gid":gid,"pin":pin})
            response.raise_for_status()
            return JSONResponse(response.json())
    except httpx.HTTPError:
        raise HTTPException(502, "Torrent selector unavailable")

@app.post("/api/torrent/files")
async def apply_torrent_files(request: Request, _: str = Depends(require_login),
                              __: None = Depends(require_same_origin)):
    body = await request.json()
    gid, pin, files = str(body.get("gid","")), str(body.get("pin","")), body.get("files")
    if not gid or len(gid) > 128 or not pin.isdigit() or len(pin) != 4:
        raise HTTPException(400, "Invalid selector parameters")
    if not isinstance(files, list) or len(files) > 5000:
        raise HTTPException(400, "Invalid file selection")
    headers = {"Authorization":"Bearer " + MLTB_API_TOKEN}
    try:
        async with httpx.AsyncClient(base_url=MLTB_API_URL, headers=headers,
                                     timeout=20, verify=VERIFY_TLS) as client:
            response = await client.post("/app/files/torrent",
                params={"gid":gid,"pin":pin,"mode":"select"}, json=files)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError:
        raise HTTPException(502, "Could not apply selection")
