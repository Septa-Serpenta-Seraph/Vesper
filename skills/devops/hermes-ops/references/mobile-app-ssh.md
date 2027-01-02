# Hermes Mobile App — SSH Tunnel Setup & Timeout Diagnosis

The mobile app reaches the dashboard through an SSH tunnel: it authenticates to this machine over SSH and forwards the dashboard's `127.0.0.1:9119` to the phone.

## Key handling

- The app authenticates with a **private** key. Pasting a public key is rejected with: "This is a public key. Use the private key instead — the file without .pub, starting with -----BEGIN".
- Best path: generate the pair on the phone (or a device the user holds), paste the private half into the app, and send only the public half to the server; append it to `~/.ssh/authorized_keys` (chmod 600).
- If generating server-side: write the private key to a file and deliver it to the user as a file, never as chat/terminal text. Private keys are redacted from `terminal` and `read_file` output (`[REDACTED PRIVATE KEY]`) and the redaction applies to any container — a `.md` or `.txt` does not get around it. Do not attempt base64/splitting workarounds. Delivering the private-key document as a `MEDIA:` file attachment is the path that works in-app.
- Rotate/remove the key from `authorized_keys` when the tunnel is no longer needed.

## Connection values

- SSH host: the machine's Tailscale IP (e.g. `100.x.y.z`) or MagicDNS name, port 22, user = the profile user (`lumi`).
- Dashboard target: `127.0.0.1:9119` (plain HTTP) through the tunnel's remote forward.
- The app's SSH **host** must not be `127.0.0.1` — that is the dashboard address, not the SSH server; using it times out.

## Timeout diagnosis (in order)

1. `pgrep -a sshd` and `ss -tlnp | grep ':22 '` — is sshd alive and listening?
2. `curl -s -o /dev/null -w '%{http_code} %{time_total}\n' http://127.0.0.1:9119/` — is the dashboard healthy locally?
3. `tailscale status` — is the phone's tailnet node online? `tailscale ping <phone-ip>`; a phone shown "offline, last seen …" cannot reach the tunnel.
4. `journalctl -u ssh --since '3 hours ago'` — do new `Accepted publickey` lines arrive when the user retries? **No new entries means the phone is not reaching the server** (Tailscale off / wrong host / different tailnet / network), not an auth failure.
5. `ss -tnp state established '( sport = :22 )'` — no established connection means the tunnel never came up.

Common causes: Tailscale disconnected on the phone; app host set to `127.0.0.1`; phone on a different tailnet; server rebooted with sshd or tailscaled down.
