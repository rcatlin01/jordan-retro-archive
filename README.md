# Retro Archive

A clean, searchable archive of Air Jordan retro releases.

No framework and no build step: plain HTML, CSS and JavaScript reading from a single JSON file.

## Run locally

```sh
npx serve .          # or: python3 -m http.server 8000
```

Then open the printed URL. (Opening `index.html` directly from disk won't work, because the browser blocks `fetch` on `file://`.)

## Deploy

The site is served by a Cloudflare Worker (static assets only) at **https://retros.catlin.io**.

Every push to `main` deploys automatically through [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml), using the settings in [`wrangler.jsonc`](wrangler.jsonc). Files listed in [`.assetsignore`](.assetsignore) are not served.

The workflow needs one repository secret, `CLOUDFLARE_API_TOKEN`: a Cloudflare API token made from the **Edit Cloudflare Workers** template, with zone access to `catlin.io`.

To deploy by hand: `npx wrangler deploy`

## Features

- Search by nickname, colorway or style code (every word must match)
- Filter by model (side list) and year
- Sort by clicking any column header
- Click a row to expand its details and source
- Filter state kept in the URL, so filtered views can be shared
- Light and dark mode, following the system setting

## Data

All releases live in [`data/releases.json`](data/releases.json):

```json
{
  "model": 11,
  "name": "Air Jordan 11 Retro",
  "nickname": "Concord",
  "year": 2018,
  "month": 12,
  "styleCode": "378037-100",
  "colors": ["#ffffff", "#111111", "#4b2e83"]
}
```

| Field       | Notes                                               |
|-------------|-----------------------------------------------------|
| `model`     | Air Jordan number (1–23+)                           |
| `name`      | Full product name                                   |
| `nickname`  | Common colorway name                                |
| `year`      | Release year                                        |
| `month`     | 1–12, or `null` if unknown                          |
| `styleCode` | Nike style code, or `null` if not yet confirmed     |
| `colors`    | 2–4 hex colors used for the card swatch             |
| `colorway`  | Manufacturer colorway text (optional)               |
| `notes`     | Qualifiers such as `W` or `OVO` (optional)          |
| `source`    | URL the entry was taken from; absent = unverified   |

> **Status:** 904 releases, each with a `source` unless marked unverified.
>
> | Models | Source | Coverage |
> |---|---|---|
> | AJ3, 4, 5, 6 | [House of Heat guides](https://houseofheat.co/jordan/complete-guide-every-air-jordan-3-colorway) | 1988 to early 2026 |
> | AJ11 | [Sole Collector guide](https://www.complex.com/sneakers/a/sole-collector/air-jordan-11-the-definitive-guide-to-colorways) | 1995 to Dec 2025 |
> | AJ1, 2, 7, 8, 12, 13, 14 | Sole Collector guides | 1985 to about 2016 only; guides are out of date |
> | AJ9, 10, 15–23 | none found | missing |
>
> Seed entries the guides don't cover (AJ1 2016–2022, AJ13, AJ14) are kept and shown as unverified.
> Many AJ1 entries use the colorway text as the name, because the guide gives no nickname; `data/nicknames.json` fills in the ones we know by style code.
> Swatch colors are approximated from the colorway text, not sampled from photos.
>
> Rebuild with `python3 scripts/build_from_houseofheat.py` then `python3 scripts/build_from_complex.py`, in that order.

## Roadmap

- [ ] Complete the dataset: AJ3–6 and AJ11 done; 2017 onward for AJ1, 2, 7, 8, 12–14 and all of AJ9, 10, 15–23 still need a source
- [ ] Cross-check dates and style codes against a second source; source the remaining 20 seed entries
- [ ] Product images
- [ ] Retail price, and low/mid/high cut
- [x] Deploy as a static site (Cloudflare, retros.catlin.io)

---

Fan-made project. Not affiliated with Nike, Inc. or Jordan Brand.
