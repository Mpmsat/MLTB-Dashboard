import hmac
import os
import re
from time import time
from inspect import iscoroutinefunction

import psutil
from fastapi import APIRouter, Header, HTTPException
from bot import task_dict, task_dict_lock, bot_start_time
from bot.core.config_manager import Config
from bot.helper.ext_utils.status_utils import get_task_by_gid

router = APIRouter()
TOKEN = os.getenv("DASHBOARD_API_TOKEN", "")

def _auth(authorization: str | None):
    supplied = authorization or ""
    expected = "Bearer " + TOKEN
    if not TOKEN or not hmac.compare_digest(supplied.encode(), expected.encode()):
        raise HTTPException(401, "Unauthorized")

async def _value(obj, name, default=""):
    try:
        value = getattr(obj, name)
        value = value() if callable(value) else value
        if iscoroutinefunction(getattr(obj, name, None)):
            value = await value
        return value if value is not None else default
    except Exception:
        return default

async def _status(task):
    try:
        value = task.status()
        if hasattr(value, "__await__"):
            value = await value
        return str(value)
    except Exception:
        return "Unknown"

def _service(task):
    try:
        message = getattr(task.listener, "message", None)
        raw = getattr(message, "text", "") or ""
        match = re.search(r"/(yl|ql|jl|l)(?:@\w+)?\b", raw)
        return match.group(1) if match else ""
    except Exception:
        return ""

@router.get("/health")
async def health(authorization: str | None = Header(default=None)):
    _auth(authorization)
    return {"ok": True, "version": "mltb-7cd30a4"}

@router.get("/tasks")
async def tasks(authorization: str | None = Header(default=None)):
    _auth(authorization)
    async with task_dict_lock:
        current = list(task_dict.values())
    result = []
    for task in current:
        state = await _status(task)
        result.append({
            "gid": str(await _value(task, "gid", "")),
            "name": str(await _value(task, "name", "Unnamed task")),
            "status": state,
            "stage": state,
            "progress": str(await _value(task, "progress", "0")).replace("%", ""),
            "processed": str(await _value(task, "processed_bytes", "")),
            "size": str(await _value(task, "size", "")),
            "speed": str(await _value(task, "speed", "")),
            "eta": str(await _value(task, "eta", "")),
            "service": _service(task),
        })
    return {"tasks": result}

@router.get("/server")
async def server(authorization: str | None = Header(default=None)):
    _auth(authorization)
    try:
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent
    except Exception:
        cpu, ram = None, None
    try:
        uptime_seconds = max(0, int(time() - float(bot_start_time)))
        days, rem = divmod(uptime_seconds, 86400)
        hours, rem = divmod(rem, 3600)
        minutes, _ = divmod(rem, 60)
        uptime = f"{days}d {hours}h {minutes}m"
    except Exception:
        uptime = "—"
    return {"cpu_percent": cpu, "ram_percent": ram, "uptime": uptime}

@router.post("/tasks/{gid}/cancel")
async def cancel(gid: str, authorization: str | None = Header(default=None)):
    _auth(authorization)
    task = await get_task_by_gid(gid)
    if task is None:
        raise HTTPException(404, "Task not found")
    owner_id = getattr(Config, "OWNER_ID", None)
    task_owner = getattr(task.listener, "user_id", None)
    if owner_id is None or task_owner != owner_id:
        raise HTTPException(403, "Dashboard cancellation is restricted to owner-owned tasks")
    try:
        await task.task().cancel_task()
    except Exception as exc:
        raise HTTPException(500, "MLTB could not cancel this task") from exc
    return {"ok": True, "message": "Cancellation requested"}

def install_dashboard_bridge(app):
    app.include_router(router, prefix="/api/dashboard/v1", tags=["dashboard-bridge"])
