# Perchance prompt patterns (tested)

Use with the local Camoufox driver. Each row: what you want → phrasing that worked → what actually happened. Verify with a vision pass against the brief, not the prompt.

**Long, hyper-detailed prompts win on Perchance.** Write the whole body out every time: face, eyes, hair, headwear, breasts, genitals, feathers, wings, hands (five fingers each), feet (five toes each), legs visible, background, style. Short prompts fall back to the model's defaults.

## Face and limbs

| Goal | Phrasing | Observed |
|---|---|---|
| Human face, no beak | `human face with no beak, warm amber-gold eyes` | Reliable; beak absent. |
| Human hands | `human arms with clear delicate hands and ten distinct fingers`, hands visible at the sides | Reliable; talons/gauntlets disappear when stated. Hands remain the weakest anchor — check them. |
| Human feet | `human legs, human feet with visible toes, unshod` | Reliable; bird feet/talons disappear. |
| Sultry / half-lidded eyes | `hooded half-closed sultry eyes with heavy eyelids, seductive bedroom gaze, soft lazy smile` or `her eyes are half-closed with lowered eyelids, sleepy seductive bedroom eyes, soft knowing smirk` | Default is wide-open anime eyes; even explicit wording lands only ~1 in 3 rolls. Re-roll rather than expecting one prompt to do it. |
| No headpiece | `completely plain bare forehead with no ornaments and no jewelry in her hair` | Negative phrasing (`NO circlet, NO crown, NO headpiece`) leaks a circlet/headband roughly 1 in 3. Positive "plain bare forehead" phrasing works better — still verify on a head crop. |
| Long hair with bangs | `long straight black hair with blunt bangs` | Reliable; the model adds straight bangs when asked. |

## Body and anatomy

| Goal | Phrasing | Observed |
|---|---|---|
| Small member with breasts | `futanari ... female breasts and a small penis with scrotum between her legs, legs wide apart in a front-facing standing pose` | Small penis reliable; scrotum inconsistent (roughly half the rolls). Pose is part of the phrasing, not decoration — re-roll if scrotum matters. |
| Vulva only | Omit male anatomy | The model defaults to vulva even with breasts. State the anatomy explicitly. |
| Full nude | `completely nude with no clothes at all` | Works on Perchance. FAL blocks nudity on a content check, so the clothed route is the fallback there. |
| Medium breasts | `medium breasts` | Honoured; size drifts if unstated. |
| Measured size / age | `4 inches`, `30-year-old` | Ignored. Perchance drifts to a 20s face and an unmeasured member; write the canon but don't expect the measurement. |

## Wings

| Goal | Phrasing | Observed |
|---|---|---|
| Small arm wings | `two small wings folded against her upper arms`, `tiny wing stubs at the elbows`, `no wings except...` | Still large back wings. Perchance adds large back wings and ignores wing negations. Do not expect small arm wings from this model; if the brief requires them, plan an edit or another model. |
| Large back wings | `two large black feathered wings spread wide` | Reliable. Attach high at the shoulders/upper back; anatomy is stylized, not skeletal — check the attachment if it matters. |
| Wings raised high | `two large black feathered wings rising high from her shoulder blades and spreading upward in a wide V above her shoulders behind her head` | Reliable — clear positional wording moves where the wings attach. |
| Blue wing sheen | `deep blue and cyan iridescent highlights along the feathers` | Reliable; gives the black wings a blue/teal edge. |

## Props and setting

| Goal | Phrasing | Observed |
|---|---|---|
| Four candles | `exactly four lit candles, two on each side, no other candles` | Count drifts to 4–8. Specify it, then verify; don't promise an exact count in the deliverable. |
| Candlelit setting | `dark background, warm tan floor, floating embers, candlelight` | Reliable; floor/background vary slightly. |
| Bedroom background | `a large bed with rumpled charcoal silk sheets behind her, warm firelight from a stone fireplace, soft shadows, deep amber highlights` | Reliable; replaces the embers-floor scene. |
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

- Set style/shape/count before filling the prompt; after a fill the option list reloads and the select times out (silently defaulting to the first style). Select by value `ref:optionKeyName:<Style>`, exact case — a wrong label or a swallowed `select_option` silently leaves the default style.
- Batch size: `count=1` or `count=2` per run works (~60–120s); `count=4` can hit the driver's 180s deadline and save nothing. Run several small runs into **separate outdirs** — the driver names files `perchance_<seed>.jpeg` with seed falling back to the count, so runs into the same outdir overwrite each other. A run with count=1 sometimes saves 2–3 images anyway.
- Generate 4, inspect all, keep the one that hits the anchors. Don't ship the first.
- Verify with a vision pass against the brief: face, hands, feet, member, wing size, candle count. The prompt is a request, not a guarantee.
- Thumbnail/contact-sheet vision reads are unreliable for eye colour, eyelid state and candle count — crop the face (or groin) at full resolution and ask again before deciding.
