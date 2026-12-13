# India + World News — Instagram Format Spec

**Status:** NEW (13 Dec 2026 founder pivot of @kids.stories.tales to India News +
World News focused on India). Mirrors Patna Pulse NEW-FORMAT-45S.md and Bollywood Buzz
NEW-FORMAT.md — same rules, new lane. **Poster stays DISABLED until the founder
confirms the new handle and archive handling (see BRAND.md). Post NOTHING before that.**

**Brand:** India + World News. India first (~80%), world second (~20%) and every world
story MUST state the India impact/angle — no India angle, no post.
**Site:** https://niteshlhsnda-droid.github.io/india-world-news/ (full stories with
sources — link in bio)
**Account:** @kids.stories.tales until the founder changes the handle in-app.

## What posts (convertible-story gate)
A story posts ONLY if verified/corroborated in `data.json` (2+ independent outlets)
AND carries ONE concrete forwardable fact an Indian viewer would send on WhatsApp:
1. **Breaking India** — major national development, disaster, policy, court, election.
2. **Economy/money** — Sensex/rupee/RBI/budget/tariff/trade with the number.
3. **Defence/border** — verified official/wire reporting only.
4. **Science/space/weather** — ISRO, cyclone/monsoon/earthquake with place + impact.
5. **Sport** — India result/record/selection with score or number.
6. **World-with-India-angle** — war/trade/visa/diaspora/oil/AI story where the India
   impact line is concrete (price, jobs, Indians affected, policy response).
7. **Diaspora** — Indians abroad: visa, safety, achievement, deportation — verified.

Routine political statements, PR fluff, horoscopes, single-source rumours and
world stories with no India angle NEVER fill a slot. Silence beats filler.
Keep ~4 of every 5 posts India; check recent posts before picking a world story.

**Verification (ship time, non-negotiable):**
- Second-wire date check: event date from a second wire/outlet dateline, never an
  aggregator crawl date. Old video/photo recirculating as new = kill.
- Denial check: search the headline; if a principal/official/outlet has denied or
  corrected it, kill or post the denial as the story — never the denied claim as fact.
- **PM/CM/person photo accuracy:** never a wrong-person photo. PM is Narendra Modi;
  verify the current CM/office-holder for the state in the story before using any
  leader photo (Bihar CM is Samrat Choudhary since 15 Apr 2026 — never Nitish Kumar
  for a CM story; same check for every state/ministry).
- **Communal sensitivity:** verified facts only, neutral framing, no rumour
  amplification, no community blame/identification beyond verified official sourcing,
  no graphic imagery. If facts are contested, say what is verified and what is not.
- **Self-harm guard:** never lead with suicide/poisoning when another strong story
  exists, no method detail ever, add Tele-MANAS 14416 line when the topic appears.
- Death/health of public figures: two-wire dateline check, no speculation.

## Format: reel ≤45s (default; Patna Pulse structure)
Hook (first 2s, biggest face/fact + question) → Lock-in (≤5s, why India cares) →
Body 1 → Rehook → Body 2 → (Rehook → Body 3) → End card (~8s, FOLLOW pill +
WhatsApp send line + reason-to-follow, spoken too).
- One story per reel, 1080×1920, ~22–38s (45s hard ceiling).
- **Hindi narration (MAI_01), never music-only**; original music bed low under voice.
  World story narration must include the India-impact line explicitly.
- Deep navy `#0a193c` + saffron `#f08a1d` overlay, thin tricolour accent on end card
  only; segment chips: `BREAKING`, `INDIA FIRST`, `ECONOMY`, `DEFENCE`, `SCIENCE`,
  `SPORT`, `WORLD · INDIA ANGLE`, `DIASPORA`.
- Cover = biggest face/fact + headline, full-bleed, 9:16 (1080×1920).
- Verify ffprobe: H.264, 1080×1920, AAC present, ≥2.5 Mbps, >1 MB.

## Related HD pic + video rule (founder 13 Dec 2026, hard gate)
Every reel carries related HD pictures AND a related HD video clip of the actual
content (official/event/wire footage of the actual subject), not slides alone.
- Pictures ≥1080px long edge; video ≥720p source (prefer 1080p); both sharp by eye
  at full size; no watermark, outlet logo, baked-in banner/headline, composite
  graphic, or cropped faces. File size/dimensions alone never prove sharpness.
- Never AI-generated imagery presented as real, never unrelated/old stock presented
  as the event. Celebrity/leader route: viral/official video via yt-dlp HD frames
  where applicable (see AGENTS.md celebrity-sourcing lessons).
- Clip counts inside segment narration time; narration continues over it, clip audio
  dropped/ducked. Credit in caption final line only, never on frames.
- **No HD media after a genuine search = HOLD or DROP the story.** Never post
  low-res, unrelated, or filler media instead.

## Pre-post visual QC gate (founder 13 Dec 2026 — "no mistake"; hard gate)
File checks alone NEVER clear a reel. Before ANY post, complete and log:
1. EVERY frame inspected at FULL SIZE by eye: cover, every slide/clip frame, end
   card (extract from the final reel file; contact sheets alone don't count).
2. Source dimensions recorded per slide/clip (pic ≥1080px, video ≥720p) AND
   sharpness judged by eye — soft/blurry/compressed/upscaled = REJECT.
3. No blurred-fill landscape-inset covers/slides; full-bleed, face/fact-first.
4. No watermark/logo/baked-in banner/composite on any frame.
5. No cropped faces; correct person in every photo (PM/CM check above).
6. On-screen text readable, correct spelling, no tofu (Latin in Latin font,
   Devanagari only in Devanagari font).
7. Hindi narration present/intelligible; volumedetect mean volume checked.
8. ffprobe: 1080×1920 H.264, AAC, ≥2.5 Mbps.
9. Caption: facts sourced (2+ outlets, dates verified, rumours labelled),
   India-impact line on world stories, max 5 hashtags, credit final line only.
10. Related HD pic + video present and truly related (rule above).
ANY failure = HOLD, fix or drop, never post as-is. Log per-slide dimensions +
sharpness verdict + ffprobe/volumedetect in run notes. QC-held id stays eligible.

## Caption template (Hinglish, hook-first, searchable)
```
🇮🇳 <hook question, searchable names/place/number> 👇
<1–2 fact lines with the concrete number/date>
<world only: India par asar: <one concrete line>>
पूरी ख़बर sources के साथ — link in bio 📰
<ONE prompt: debate/vote question — rotate>
⚠️ Ghar walon ko WhatsApp par ye zaroor bhejo 📤
<reason-to-follow — rotate, never same as previous post:
 (1) 'Follow India + World News — badi khabar sabse pehle, sources ke saath 🇮🇳'
 (2) 'Kal ka update miss na ho — Follow India + World News ✅'
 (3) 'World ki khabar, India angle ke saath — Follow India + World News 🌍'
 Name the next concrete thing when known.>
<MAX 5 hashtags, rotate sets, never same set as previous post:
 Set 1: #IndiaNews #BreakingNews #India #WorldNews #NewsUpdate
 Set 2: #Bharat #IndiaFirst #CurrentAffairs #News #Trending
 Set 3 (economy/sport swap): #Sensex #IndianEconomy #IndiaNews #MarketUpdate #News>
📸 Photo: <outlet> · 🎬 Video: <outlet>   ← final line only, never on frames; omit unknown, never guess
```

## Cadence & caps
- Poster cron every 3 hours, **max 4 non-breaking posts/day** (target ~3–4/day),
  hero reel in 19:30–21:30 IST prime window.
- **Breaking must-post:** major India story, or world story with major India impact,
  posts the same day promptly, exempt from the non-breaking cap.
- Dead hours 00:00–06:30 IST: non-breaking holds to morning (ids stay eligible);
  genuinely major breaking may post.
- Publish budget is a budget, not a target. India:world ≈ 80:20 across the week.

## Dedupe & verification (non-negotiable, from Patna Pulse)
- State in `~/workspace/goals/india-world-news-channel-pivot-kids-stories-tales/hidden_files/`:
  `posted_story_ids.json`, `recent_posts.json`.
- Before posting: read back the account's recent posts (`posts --limit 10`), read FULL
  captions; same incident already live (even different wording) = mark seen, drop.
  Count today's posts from the live read-back, not state files alone.
- Post ONCE per run, no retries. Verify read-back (caption match; new reels can rank
  below older posts — never judge by rank 1). Only then mark ids seen
  (temp file + mv, never in place).
- Clean read-back showing nothing live = ids stay eligible. Ambiguous outcome =
  mark seen, fail closed, report. Rate-limit/write-lock = stop, report, no retry.
- rc=0 / media id alone is NEVER proof of posting.

## Hard rules
- Real sourced media only; never AI-as-real; never unrelated photos; credit caption-only.
- Never copy another page's photos, captions or edits.
- No copyrighted music/video re-uploads beyond short credited news clips under narration.
- Old kids-stories posts: do not delete/archive without founder decision.
