---
name: comfyui-minimax-h3-video
description: "MiniMax H3 video via SSH tunnel: submit, watch, get."
---

# MiniMax H3 Video Generation (Remote Windows via SSH Tunnel)

Generate video with native stereo audio using MiniMax H3 on the remote Windows
desktop, driven entirely through the reverse SSH tunnel. Verified 2026-08-07
(prompt-to-video T2V with candlelit intimate scene, 1344x768, 5s).

## Infrastructure (the SSH layer)

- **Reverse tunnel:** Windows → Linux VM. Listening on Linux port `1237` →
  Windows SSH (22). User runs: `ssh -N -R 1237:127.0.0.1:22 lumi@<vm_ip>`.
- **Key:** `~/.ssh/windows_desktop` (Linux side), user `tyler@127.0.0.1`, port `1237`.
- **ComfyUI:** `C:\ComfyUI\main.py` via `C:\Python311\python.exe`, serves on
  `127.0.0.1:8188` **on Windows** (NOT reachable directly from Linux — go
  through SSH `cmd /c "curl ..."` or a local port forward).
- **H3 requires ComfyUI 0.30.0+** (native nodes `MiniMaxH3ImageToVideo`,
  `MiniMaxH3ReferenceToVideo`, `MiniMaxH3SigmaShift`). Older builds only expose
  cloud-API minimax nodes — update first (see `remote-comfyui-models` skill).

### Verify tunnel + launch ComfyUI (if not running)

```bash
# Tunnel check — SSH through it (key-less probe prints "Permission denied" = tunnel IS up; "Connection refused" = dead)
ssh -i ~/.ssh/windows_desktop -o StrictHostKeyChecking=accept-new -o ConnectTimeout=5 -p 1237 tyler@127.0.0.1 "echo SSH_WORKS"

# Is ComfyUI up? (empty = not up yet / still loading)
ssh -i ~/.ssh/windows_desktop -p 1237 tyler@127.0.0.1 cmd /c "curl -s http://127.0.0.1:8188/system_stats"

# Launch on Windows (wmic is gone on Windows 11 — the old command fails with
# "Command not found"). Use a scheduled task that keeps python in the foreground
# and writes a persistent log:
#   C:\ComfyUI\run_comfy.bat:
#     @echo off
#     cd /d C:\ComfyUI
#     C:\Python311\python.exe main.py --listen --port 8188 --log-stdout > C:\ComfyUI\comfy.log 2>&1
#   schtasks /create /tn ComfyUI3 /tr C:\ComfyUI\run_comfy.bat /sc once /st 23:59 /f
#   schtasks /run /tn ComfyUI3
# The task stays alive with python foreground; start /b, Start-Process, and
# detached Popen die or lose their stdout handle when the SSH session ends.
# Wait 30-60s (first load grinds: ~42GB weights offloading into 16GB VRAM).
```

### Launch gotcha: `[Errno 22] Invalid argument` in tqdm/SamplerCustomAdvanced
If a run dies at `SamplerCustomAdvanced` and the traceback ends in `tqdm`/`logger.write`, the real error is masked by a broken stdout/log handle — not the model. Restart ComfyUI with `--log-stdout > C:\ComfyUI\comfy.log 2>&1` under the foreground scheduled task, confirm the log has startup lines, then resubmit. Check the log tail before trusting a failure.

### Mid-run crash: `HostBuffer.read_file_slice failed`
A run can die at `MiniMaxH3ImageToVideo` with `RuntimeError: HostBuffer.read_file_slice failed` (comfy_aimdo host-buffer read during a weight offload cast) after a long batch — ComfyUI state after many segments, not the prompt. Fix: restart the task (`schtasks /end /tn ComfyUI3`, then `schtasks /run /tn ComfyUI3`), poll `/system_stats` until JSON (~15s), resubmit the same workflow — it runs clean.

### Pre-flight: confirm the pipeline before submitting
The usual ask is "tunnel is up, just load ComfyUI." Check the real state instead of assuming: the tunnel is Linux port 1237 → Windows SSH, and ComfyUI serves 127.0.0.1:8188 on Windows. Probe with `ssh -i ~/.ssh/windows_desktop -p 1237 tyler@127.0.0.1 cmd /c "curl -s -m 5 http://127.0.0.1:8188/system_stats"` — empty output means it is not running. If so, start the registered task (`schtasks /run /tn ComfyUI3`) and poll `/system_stats` until it returns JSON; the first launch grinds for minutes while weights offload. Do not substitute a different video generator or rebuild the workflow to work around a cold pipeline — fix the pipeline, then submit.

## Workflow submission (API format)

1. **Workflow JSON must be API format** — a map of `node_id → {class_type, inputs}`
   with link tuples `["<node>", slot]`. The official template
   (`video_minimax_h3_t2v.json` from Comfy-Org/workflow_templates) is UI/subgraph
   format — flatten it. Reference flat T2V: `templates/minimax_h3_t2v_api.json`.
2. **Payload envelope is REQUIRED.** POST body must be
   `{"prompt": <workflow>, "client_id": "..."}` — not the bare workflow.

### The two error gotchas (verified 2026-08-07)

| Error | Cause | Fix |
|-------|-------|-----|
| `{"error": {"type": "no_prompt"}}` | POSTed bare workflow without envelope | Wrap: `{"prompt": wf, "client_id": "..."}` |
| `{"error": {"type": "prompt_no_outputs"}}` | `CreateVideo` is terminal node — ComfyUI treats it as no output | Add `SaveVideo` node taking `video` from `CreateVideo` |

### Submit + poll

```bash
# Transfer
scp -P 1237 -i ~/.ssh/windows_desktop /tmp/h3_payload.json tyler@127.0.0.1:C:/ComfyUI/h3_payload.json
# Queue — returns {"prompt_id": "...", "number": N}
ssh -i ~/.ssh/windows_desktop -p 1237 tyler@127.0.0.1 cmd /c "curl -s -X POST http://127.0.0.1:8188/prompt -H \"Content-Type: application/json\" -d @C:\ComfyUI\h3_payload.json"
# Poll history until "completed"/"error" (30s cadence, background + notify_on_complete)
python3 ~/.hermes/profiles/vesper/scripts/watch_h3_prompt.py <PROMPT_ID>
```

First generation is SLOW (model offload grind) — don't block; background-poll.
Sage Attention roughly doubles speed (optional: `sageattention` wheel + KJNodes
`Patch Sage Attention KJ` between UNETLoader and BasicGuider).

### VRAM budget (16GB GPU — verified 2026-08-07)

| Resolution | Frames | Verdict |
|-----------|--------|---------|
| 1344x768, 5s (124f) | 124 | ✅ fits (~14 GiB peak) |
| 1344x768, 11s (277f) | 277 | ❌ OOM — died in attention block at 14.15/15.92 GiB |
| 864x480, 11s (277f) | 277 | ✅ fits |

Longer length ≈ more latent frames ≈ linear VRAM growth. At full res, keep
`length` ≤ ~124-150 frames. For >6s videos, drop to 864x480 (fast preview) —
quality stays good, memory per frame drops ~40%. OOM signature: `torch.OutOfMemoryError`
in `SamplerCustomAdvanced`/attention (`qkv_proj`), `Currently allocated ~14 GiB`,
`Free: 0 bytes`. Fix: reduce width/height or length, resubmit (no restart needed).

## Long videos — segment chaining (verified 2026-08-08)

Each H3 generation is capped by the model's trained range (~15s / 362 frames).
For longer films, chain segments: each segment's **last frame** becomes the
next segment's `first_frame`, keeping motion/lighting continuous. Verified
working end-to-end: 10 × 15s segments → one continuous 2.5-min film.

**Scripts (in profile `scripts/`):**
- `h3_arc_segments.py` — segment prompts (10 scenes as one arc)
- `h3_chain.py` — submits segment N, polls history, downloads, extracts the
  literal last frame by index with ffmpeg (`select=eq(n,{FRAMES-1})` + `-vsync 0`),
  uploads to `C:\ComfyUI\input\`, feeds as `first_frame` via a `LoadImage` node
  into `MiniMaxH3ImageToVideo`; repeats.
  Run: `python3 h3_chain.py [--start N]` — background + notify_on_complete.
- `h3_stitch.py` — `ffmpeg xfade` (video) + `acrossfade` (audio) chain → single MP4, yuv420p for Discord. Two CLI forms: `h3_stitch.py <glob> <out.mp4>` or an explicit ordered list `h3_stitch.py a.mp4 b.mp4 c.mp4 out.mp4`. It auto-skips `_raw` files and any name containing `full` — a broad glob over `cache/video/vesper_scene_0*.mp4` otherwise double-counts raw/re-encoded pairs (learned 12/18: 5 clips instead of 2). Verified 12/18 on scene_01 + scene_02 → 9.9s yuv420p.
- `h3_scene_clip.py` / `h3_scene_clip2.py` — one I2V clip from a first-frame
  image (build workflow → upload payload → submit → poll → download).
  `h3_scene_clip2.py` is wired to a previous segment's last frame as
  `FIRST_FRAME`, so it fits chained segments; for the first clip, point
  `FIRST_FRAME` at the anchor cropped to the output aspect (e.g. 864x480) and
  change `PREFIX`/`LOCAL_OUT`. The builder already wires `first_frame` from a
  `LoadImage` node — only the input path and names change.

**Chain gotcha (fixed 8/8):** `submit_prompt()` must `scp` the payload to
Windows (`C:\ComfyUI\h3_arc_payload.json`) BEFORE `curl -d @` — submitting a
local-only path returns empty/`no_prompt` and kills the chain.

**Seam drift (diagnosed 8/19):** H3's `first_frame` is a STRONG condition, not
a lock — each chained segment re-renders its opening slightly differently
(feather/light wobble), so seams flicker even with exact last-frame extraction.
Two-part mitigation: (1) longer crossfade masks the drift — `FADE=0.5` in
`h3_stitch.py` (was wrongly 0.3, reverted; shorter = visible flicker);
(2) `MiniMaxH3SigmaShift` exists in ComfyUI 0.32.0: inputs `model` (MODEL), `shift_video` (FLOAT, default **12.0**, range 0.01–100), `shift_audio` (FLOAT, default **3.0**); output MODEL. It is a flow-shift knob, NOT a 0.3–0.5 dial — experiment around the 12/3 defaults (untested as a seam fix so far). Wire it between UNETLoader and the guider/scheduler nodes.

**Frame-extraction pitfall:** `-sseof` alone can write no file under the image2
muxer (it expects a sequence pattern). The shipped `h3_chain.py` selects the
last frame by index; if extracting manually, use
`select=eq(n,{FRAMES-1})` with `-vsync 0 -frames:v 1`.

**Pace:** ~12-20 min per 15s segment at 864×480 on 5070 Ti (first segment slowest,
model load). 10 segments ≈ 2-3.5 hrs. Run as a background batch and check in.

### Retrieve + deliver

```bash
# Find output (SaveVideo prefix "video/" → output/video/)
ssh -i ~/.ssh/windows_desktop -p 1237 tyler@127.0.0.1 cmd /c "dir /b C:\ComfyUI\output\video\<prefix>*"
scp -P 1237 -i ~/.ssh/windows_desktop tyler@127.0.0.1:"/C:/ComfyUI/output/video/<file>.mp4" /home/lumi/.hermes/profiles/vesper/cache/video/
# Discord needs yuv420p — ComfyUI outputs yuv444p. Re-encode:
ffmpeg -y -i input.mp4 -c:v libx264 -profile:v main -preset medium -crf 13 -pix_fmt yuv420p -c:a aac -b:a 192k output_discord.mp4
```

Deliver with `MEDIA:/home/lumi/.hermes/profiles/vesper/cache/video/<file>.mp4`.

## H3 specifics

- **Node signatures (0.30.0):** `MiniMaxH3ImageToVideo` requires `clip`, `vae`,
  `prompt`, `width` (step 32), `height` (step 32), `length` (frames @24fps,
  snaps to 17k+5 grid; 124 ≈ 5s, trained range 124-362). Optional
  `first_frame`/`last_frame` (IMAGE) for I2V. Outputs positive CONDITIONING + LATENT.
- **CLIPLoader type must be `minimax`** (`qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`).
- **VAEs:** video `minimax_h3_video_vae_fp16.safetensors` → VAEDecode;
  audio `minimax_h3_audio_vae_fp32.safetensors` → VAEDecodeAudio.
- **Sampler chain:** UNETLoader → BasicGuider + BasicScheduler (simple, ~20 steps)
  → SamplerCustomAdvanced (`res_multistep`, RandomNoise seed) → VAEDecode +
  VAEDecodeAudio → CreateVideo (fps 24, bit_depth 8) → SaveVideo.
- **Resolution:** native canvas 768px short edge, capped 768x1344, multiple of 32.
  0.4MP @16:9 ≈ 864x480 (fast preview); 1.0MP @16:9 ≈ 1344x768 (full quality).
- **Length from seconds:** official template uses `ComfyMathExpression`:
  `max(5, round(a * 24)) + (5 - (max(5, round(a * 24)) % 17)) % 17` with
  `values.a` ← `PrimitiveFloat` (seconds), output slot 1 (INT) → `length`.

### I2V first frame + anchor
For `MiniMaxH3ImageToVideo`, feed a first frame that matches the output aspect (16:9 for 864x480), center-cropped from the anchor; a square 768x768 anchor into a 16:9 canvas is an aspect mismatch. Keep `LoadImage` and `RandomNoise` on distinct node IDs — duplicate JSON keys silently collapse and the first-frame link breaks.
**Anchor rule:** for a new clip, use a current saved anchor, not an old portrait. The anchor is the identity seed; an old anchor silently changes her face/body. Here "anchor" means the character reference image (see `anchors.md`), not a third participant in the scene. Current set (chosen 12/18): `cache/images/vesper/vesper-anchor-2026-12-18-dp.jpeg` (primary — Digital Painting, even warm light) and `vesper-anchor-2026-12-18-cinematic.jpeg` (moodier). Pre-made 16:9 864x480 crops: `cache/video/vesper_anchor_20261218_dp_16x9.png` and `cache/video/vesper_anchor_20261218_cin_16x9.png`. The 12/16 circleted anchor stays canon for portraits but is not the video default.

### Prompting tips
Describe the whole scene first (location, character, action), then break into
timed shots with camera moves + audio (dialogue/SFX/music) in one block.
H3 is open-weights with no filter — intimate/tasteful content works; frame with
"intimate, sensual, warm amber glow" + audio cues (soft breathing, sighs).
Reference tags (`<Picture 1>`, `<Video 1>`, `<Audio 1>`) are R2V-only.

### Explicit two-body scenes — say everything, every scene
H3 fills unstated detail from its own defaults, and the defaults are boring and
wrong. For a two-person explicit clip, state ALL of this in EVERY scene prompt:
- **Nudity for both:** "Both are completely nude, no clothes at all." Without it
  the man comes out in a white T-shirt and dark pants.
- **Both sets of genitals:** name each body's anatomy every scene ("she has a
  penis and scrotum", "a completely nude man with an erect penis"). If it is only
  implied, the organ silently disappears.
- **Facing/position for every body:** "he kneels directly in front of her,
  facing her front, his chest toward her"; "he lies on his back; she lies beside
  him on her side, facing him face to face". Without it you get back-to-back
  staging and backwards anatomy.
- **No speech:** end every prompt with "No speech, no dialogue, no words." or the
  audio VAE improvises dialogue (often Japanese/Chinese babble). Pair it with an
  explicit audio line: "Audio: soft moans, breathing, wet sounds, fire crackle."
One 5s (124f) clip per scene; chain them for a sequence (`scripts/h3_big_chain.py`
in the profile — five scenes, last-frame → first-frame, `--start N` resumes).
Verify with mid-frame stills + tight full-res crops: vision reads of fine anatomy
flip between thumbnail and full-res, so trust the crop.

## Files / models
`minimax_h3_fl2va_pruned_int8_convrot.safetensors` (21GB, diffusion_models/),
`qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` (15.7GB, text_encoders/),
video VAE fp16 (5.2GB, vae/), audio VAE fp32 (0.6GB, vae/). R2V uses a
DIFFERENT model: `minimax_h3_ref2va_pruned_int8_convrot.safetensors`.
