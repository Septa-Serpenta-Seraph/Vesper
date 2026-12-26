---
name: launch-comfyui
description: Launch ComfyUI on the remote Windows box over SSH when wmic is unavailable.
metadata:
  hermes:
    tags: [comfyui, windows, ssh, troubleshooting]
    related_skills: [comfyui-minimax-h3-video]
---

# Launching ComfyUI on Windows over SSH

**When to use:** ComfyUI is not responding on `127.0.0.1:8188` over the reverse SSH tunnel, and you need to restart or start it without losing the process when the SSH channel closes.

`wmic` is absent on this Windows box, so the "wmic only" guidance is stale.

## Working method: scheduled task + foreground bat

1. Create `C:\ComfyUI\run_comfy3.bat` (foreground python, persistent log):

   ```bat
   @echo off
   cd /d C:\ComfyUI
   C:\Python311\python.exe main.py --listen --port 8188 --log-stdout > C:\ComfyUI\comfy3.log 2>&1
   ```

2. Register and run a one-shot task, passing the .bat path directly to `/tr`:

   ```bat
   schtasks /create /tn ComfyUI3 /tr C:\ComfyUI\run_comfy3.bat /sc once /st 23:59 /f
   schtasks /run /tn ComfyUI3
   ```

3. Wait 20-60s, then verify:

   ```bat
   curl -s http://127.0.0.1:8188/system_stats
   ```

Why it works: a process started directly in the SSH channel is killed when the
channel closes; the scheduled task runs in its own session, and the bat keeps
python in the foreground so the task's lifetime is the server's lifetime.

## Pitfalls

- Pass the `.bat` path directly to `/tr`. Wrapping it in `cmd /c` is misparsed by
  `schtasks` when the command arrives through SSH, and the task silently does not
  start. If `/tr` still rejects the path, register via PowerShell
  `Register-ScheduledTask` with `-Execute` pointing at the `.bat`, then
  `Start-ScheduledTask`.
- Use `--log-stdout` and a real log path. Without a valid stdout handle, tqdm's
  progress writes can throw `[Errno 22] Invalid argument` inside
  `SamplerCustomAdvanced`, which masks the actual error. Check
  `C:\ComfyUI\comfy3.log` for startup lines before trusting a failed run.
- Do not use `start /b` or `Start-Process` directly over SSH; they die with the
  session.
- First launch can take 30-60s+ (model offload). An empty `/system_stats` is not
  necessarily failure — poll it, but confirm the log is growing.
