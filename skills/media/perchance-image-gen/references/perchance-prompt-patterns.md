# Perchance prompt patterns (tested)

Use with the local Camoufox driver. Each row: what you want → phrasing that worked → what actually happened. Verify with a vision pass against the brief, not the prompt.

## Face and limbs

| Goal | Phrasing | Observed |
|---|---|---|
| Human face, no beak | `human face with no beak, warm amber-gold eyes` | Reliable; beak absent. |
| Human hands | `human arms with clear delicate hands and ten distinct fingers`, hands visible at the sides | Reliable; talons/gauntlets disappear when stated. Hands remain the weakest anchor — check them. |
| Human feet | `human legs, human feet with visible toes, unshod` | Reliable; bird feet/talons disappear. |

## Body and anatomy

| Goal | Phrasing | Observed |
|---|---|---|
| Small member with breasts | `futanari ... female breasts and a small penis with scrotum between her legs, legs wide apart in a front-facing standing pose` | Small penis reliable; scrotum inconsistent (roughly half the rolls). Pose is part of the phrasing, not decoration — re-roll if scrotum matters. |
| Vulva only | Omit male anatomy | The model defaults to vulva even with breasts. State the anatomy explicitly. |
| Full nude | `completely nude with no clothes at all` | Works on Perchance. FAL blocks nudity on a content check, so the clothed route is the fallback there. |

## Wings

| Goal | Phrasing | Observed |
|---|---|---|
| Small arm wings | `two small wings folded against her upper arms`, `tiny wing stubs at the elbows`, `no wings except...` | Still large back wings. Perchance adds large back wings and ignores wing negations. Do not expect small arm wings from this model; if the brief requires them, plan an edit or another model. |
| Large back wings | `two large black feathered wings spread wide` | Reliable. Attach high at the shoulders/upper back; anatomy is stylized, not skeletal — check the attachment if it matters. |

## Props and setting

| Goal | Phrasing | Observed |
|---|---|---|
| Four candles | `exactly four lit candles, two on each side, no other candles` | Count drifts to 4–8. Specify it, then verify; don't promise an exact count in the deliverable. |
| Candlelit setting | `dark background, warm tan floor, floating embers, candlelight` | Reliable; floor/background vary slightly. |
| Full body | `full body visible, head to toe` | Usually; check hands/feet aren't cropped. |

## Reusable skeleton (human-featured, nude, candlelit)

```
full body of a futanari raven woman standing facing the viewer, completely nude,
human face with no beak, warm amber-gold eyes, long black hair with a small circlet
of black feathers, glossy black feathers only at her shoulders,
[wing clause], human arms with clear delicate hands and ten distinct fingers,
hands visible at her sides, human legs, human feet with visible toes, unshod,
female breasts and a small penis with scrotum between her legs,
legs wide apart in a front-facing standing pose, exactly four lit candles,
two on each side, no other candles, dark background, warm tan floor,
floating embers, candlelight, fantasy anime illustration, full body visible, naked
```

## Workflow rules

- Set style/shape/count before filling the prompt; after a fill the option list reloads and the select times out (silently defaulting to the first style).
- Select style by value `ref:optionKeyName:<Style>`, exact case.
- Generate 4, inspect all, keep the one that hits the anchors. Don't ship the first.
- Verify with a vision pass against the brief: face, hands, feet, member, wing size, candle count. The prompt is a request, not a guarantee.
