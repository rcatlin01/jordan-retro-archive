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

- Search by nickname, model or style code
- Filter by model and year, with quick model chips
- Sort newest, oldest or by model
- Detail view for each release, listing other releases of the same colorway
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

> **Status:** the current file is a seed set of well-known retros (mostly 2015 onward), written to exercise the UI.
> Dates and style codes should be checked against a reliable source before they're treated as authoritative.
> Filling in the full catalogue is the next step.

## Roadmap

- [ ] Complete the dataset (every model, every retro, 1994 to present)
- [ ] Verify dates and style codes; add a source per entry
- [ ] Product images
- [ ] Retail price, and low/mid/high cut
- [x] Deploy as a static site (Cloudflare, retros.catlin.io)

---

Fan-made project. Not affiliated with Nike, Inc. or Jordan Brand.
