---
name: fps-sensitivity-conversion
description: "Use when converting mouse sensitivity between FPS games."
version: 1.0.0
author: Vesper
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [gaming, fps, sensitivity, aim, settings]
    category: gaming
---

# Converting sensitivity between FPS games

## When to use
"Take my <game A> sensitivity and get me the <game B> one." Tyler plays Siege/CS2/Payday and will ask again; the same method works for any pair.

## The only invariant: degrees per mouse count
Slider numbers are meaningless across engines. Convert through **deg per count**, then back into the target's slider.

```
deg_per_count = yaw_constant × slider × (yaw_multiplier / default_multiplier)
target_slider = source_deg_per_count / target_yaw_constant
```

Known constants (deg per count at slider = 1, default multipliers):

| Game | yaw constant | Notes |
|---|---|---|
| CS2 / CS:GO | 0.022 | `zoom_sensitivity_ratio` is a separate ADS multiplier |
| Rainbow Six Siege | 0.00572 | hipfire = MouseSensitivity × (MouseYawSensitivity / 50); `XFactorAiming` is ADS-only (Ubisoft's Y5S3 doc) |
| Payday 3 | 0.0066 | Unreal; single sensitivity slider + ADS multiplier |
| Valorant | 0.07 | separate ADS multiplier per zoom |

Mark any constant not in this table as "verify" rather than guessing — a wrong constant is a wrong answer with confident formatting.

## Procedure
1. **Get the source settings, not a memory of them.** Siege lives in `GameSettings.ini` (`MouseSensitivity`, `MouseYawSensitivity`, `MousePitchSensitivity`, `XFactorAiming`); CS2 in `cfg/config.cfg` (`sensitivity`, `sensitivity_y_scale`); check the scratchpad first — Tyler's current values are recorded there.
2. **Compute the source deg/count** including any yaw multiplier. Siege example: `0.00572 × 15 × (44.80/50) = 0.0769`.
3. **Divide by the target constant** and give a slider value: `0.0769 / 0.0066 ≈ 11.7`. Round to the nearest step the slider allows.
4. **Give the ranges, not a single false precision.** State the value, the assumption behind it, and what would change it.
5. **Offer the verification:** a 360° drag on the mousepad in the source game, repeated in the target, is the ground truth when a converter disagrees with the feel.

## Pitfalls
- **Ultrawide stretch is a second variable.** Siege does not support 32:9, so Tyler plays 21:9 stretched and lowers horizontal sensitivity by the stretch ratio (0.896) to keep screen-space speed. If the target game renders native 32:9, convert the **un-stretched** value (his case: 13.0, not 11.7). Ask whether the target is native or stretched before answering.
- **ADS is a separate multiplier.** Hipfire conversion says nothing about ADS; report the ADS multiplier separately (usually 1.00 / 50 / neutral) instead of silently applying it.
- **Converters on the web disagree by 10–40%** because they mix slider scales, DPI and FOV. Use them only to sanity-check your arithmetic, never as the source of truth.
- **Sliders have caps and steps.** If the computed value exceeds the max, say so and offer the DPI change that preserves cm/360 instead of a number the game will not accept.
- **DPI cancels out** in a game-to-game conversion — never ask for it unless you are also computing cm/360 for a physical check.

## Output shape
Two or three lines: the number, the caveat that changes it, and the ADS setting. Tyler asked a settings question, not for a lecture on engines — show the arithmetic only if he asks how.
