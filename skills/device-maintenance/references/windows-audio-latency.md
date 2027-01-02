# Windows Audio-Chain Latency

Stock Windows shared-mode audio lands around 50–60 ms end-to-end. The cost is
the shared mixer: every app is resampled to one engine format, pushed through
Audio Processing Objects, then buffered to the device. Resolution and game engine
do not set this floor — the mixer does.

## Levers, in order of payoff

1. **Audio enhancements Off** — Settings → System → Sound → output device →
   Audio enhancements: Off. Also set Spatial sound / Spatial audio: Off. Both
   inject DSP into the path.
2. **Exclusive mode** — same device → Additional device properties → Advanced →
   Exclusive Mode: tick both boxes. The game talks straight to the driver and
   bypasses the mixer. Tradeoff: only one app can own the device, so Discord and
   music cannot share it during a session.
3. **Match sample rate** — in that Advanced tab set Default format to the
   device's native rate, usually 24-bit / 48000 Hz. A 44.1 kHz game into a 48 kHz
   engine forces the resampler and adds delay.
4. **High-performance power plan**, plugged in.
5. **Remove virtual devices** — VoiceMeeter, VB-Cable, SteelSeries Sonar and
   Equalizer APO each add a buffer stage. If one sits between game and cans,
   that is the 60 ms.
6. **Wired, not Bluetooth**, for competitive play.

## Hard ceiling

- Most games use XAudio2 or shared WASAPI and expose no buffer-size control;
  ASIO cannot be forced onto them.
- An external interface's ASIO driver (e.g. Scarlett Solo) only helps ASIO-aware
  apps such as DAWs. It does not lower game latency by itself — do not send a
  gamer to their interface's buffer setting for a game problem.
- Bluetooth earbuds are the wrong tool for competitive latency: LC3 / LE Audio
  low-latency and the GMAP gaming profile both require a compatible source
  device, and Windows LE Audio support is uneven. Flagship ANC earbuds are a
  phone and travel buy, not a desktop-gaming one. Confirm the intended device
  before applying a latency argument to a purchase at all.
