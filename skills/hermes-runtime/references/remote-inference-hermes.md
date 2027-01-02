# Remote inference box → Hermes

Use when a model runs on another machine (usually Windows with a GPU) and Hermes
runs on a Linux VM/desktop. The server only needs to speak OpenAI-compatible
Chat Completions; Hermes chooses the model and context.

## Which server

| Server | Typical port | Auth | Offload control | Notes |
|---|---|---|---|---|
| Unsloth Studio | 8888 (sometimes 8000; `unsloth run` prints URL) | API key `sk-unsloth-...`, Bearer | Auto; app/CLI settings | Best for GGUF/Unsloth quants, MTP, auto engram/SSD offload; GUI can be fragile |
| LM Studio | 1234 | Usually none | GPU layer slider, MoE expert-to-CPU, KV quant | Good UI/API; verify actual GPU/CPU layer counts |
| llama.cpp / vLLM / SGLang | 8080/8000/etc. | Often none or token | Flags/config | Most control; more setup |

Don't hardcode a port: read the URL the server prints or query `/v1/models`.

## Wire-up

1. Load the model in the server; "downloaded" is not "loaded."
2. Create/obtain the API key if required. Unsloth: avatar → Settings → API →
   Create; copy once. LM Studio: usually no key.
3. Check the bind address. `127.0.0.1` only → SSH local forward from Hermes:
   `ssh -N -L 8888:127.0.0.1:8888 tyler@<windows-tailscale-ip>` then use
   `http://127.0.0.1:8888/v1`. `0.0.0.0` → use the Windows Tailscale IP
   directly. Direct Tailscale SSH is preferable to a reverse tunnel; a dead
   reverse tunnel looks like "Connection refused" even when the box is up.
4. Add the provider with `hermes config set`, preserving existing entries.
5. Get the model ID from `/v1/models` with the key; add an alias:
   `model.aliases.<name>: custom:<provider>/<model-id>`.
6. Test a plain completion and a tool call; check reasoning/thinking tokens.

## Config example (YAML; pass the full list to `hermes config set`)

```yaml
custom_providers:
  - name: desktop
    base_url: http://100.105.111.50:1234/v1
    api_key: ""
    discover_models: true
    models:
      huihui-qwen3-coder-30b-a3b-instruct-abliterated:
        context_length: 64000
  - name: unsloth
    base_url: http://127.0.0.1:8888/v1
    api_key: "sk-unsloth-..."
    discover_models: true
    models:
      qwen4-35b-a3b:
        context_length: 65536
```

`hermes config set custom_providers '<yaml list>'` replaces the whole list; keep
existing providers or they disappear. Profile config files are
security-sensitive: the file-write tool refuses direct edits; use
`hermes config set/edit`.

## Failure modes

| Symptom | Likely cause | Fix |
|---|---|---|
| 401 | Missing/wrong API key | Send `Authorization: Bearer <key>`; create a new key if lost |
| Connection refused | Server down, wrong port, or localhost-only bind | Check process/netstat; open SSH forward; use Tailscale IP if `0.0.0.0` |
| Model listed but `"loaded": false` | Downloaded, not loaded | Load/select it in the server |
| 404 on completions | Model key/alias doesn't match `/v1/models` id | Use the exact `id`; don't guess a filename |
| Very slow / low tok/s | Too little GPU offload, KV too large, context too high | Check GPU/CPU layers; lower context; q8 KV; force MoE experts to CPU if supported |
| API drops / DLL error | Host app/venv instability (e.g. Unsloth Studio torchcodec) | Use `unsloth run` CLI or repair the env; keep the server alive |
| Reasoning text in answer | Thinking mode not parsed by Hermes | Disable thinking/low effort or configure reasoning extraction |

## Verification

```bash
curl -s http://127.0.0.1:8888/v1/models \
  -H "Authorization: Bearer $KEY" \
  | python3 -c "import json,sys; [print(m['id'], m.get('loaded'), m.get('status')) for m in json.load(sys.stdin)['data']]"
```

Then a minimal chat completion; then a tool call if Hermes uses tools.