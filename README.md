# India + World News

India first, world news with the India angle. Auto-generated static site +
Instagram lane (founder pivot of @kids.stories.tales, 13 Dec 2026), mirroring
Patna Pulse (`~/workspace/patna-news-watch/`) and Bollywood Buzz
(`~/workspace/bollywood-buzz/`).

- Site: https://niteshlhsnda-droid.github.io/india-world-news/
- `generate.py` — Google News RSS + direct outlet RSS (The Hindu, Indian
  Express, NDTV, India Today, Hindustan Times, Times of India, PIB, BBC,
  Al Jazeera, AP; PTI/ANI via Google News queries) + `curated.json`.
  Clustering, genuineness badges (verified 3+ outlets / corroborated 2 /
  single 1 — corroboration heuristic, NOT proof of truth), categories
  india/world/economy/defence/science/sport/diaspora, world stories flagged
  `needs_india_angle`, thumbnails into `images/` via
  `tools/fetch_story_images.py`.
- `tools/publish_data_json.py` — hourly idempotent publish of `data.json` +
  new `images/*.jpg` to this repo via the legacy-github connector.
- `NEW-FORMAT.md` / `REEL-FORMAT-LOCKED.md` — reel + caption + QC rules.
- `BRAND.md` — logo/bio/handle pack. Poster stays disabled until the founder
  confirms handle + archive handling.

News, headlines and thumbnails belong to their publishers; every card links
to the original sources and credits the outlet. Nothing here is invented.
