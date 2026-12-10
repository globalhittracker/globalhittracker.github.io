# Global Hit Tracker

A static site that tracks which top hits (debut patch autos, 1/1s, low-numbered autos) have been pulled from new card releases, with links to the eBay listing or post for each find.

## How it's put together

- `data/site.json`: site name, address, eBay Partner Network campaign ID (blank until you have one), the list of products shown, and an optional email for pull reports.
- `data/products/<slug>.json`: one file per product. It holds the chase list (`hits`), other notable pulls (`pulls`), `lastScan` and a short `summary`.
- `build.py`: turns the data into `index.html`, one page per product, `sitemap.xml` and `robots.txt`. Run `python3 build.py` after any data change.
- `assets/`: shared styles and a small filter script.

## A card in `hits`

| Field | Meaning |
|---|---|
| `id` | Unique id, e.g. `rdpa-murakami` |
| `player`, `team` | Who |
| `tier` | `rdpa`, `rookie`, `star` or `hof` (labels set per product in `tiers`) |
| `sub` | Patch sets only (debut patches in baseball, Prem1ere Patches in football): `chase` (shown as a full card) or `other` (shown in the all-debut-patches table) |
| `group` | The player the card belongs to (for grouping) |
| `card`, `code` | Card name and number |
| `run` | Print run: 1 for a 1/1, 4 for a set of printing plates, 5 for /5, 8 for /8, 10 for /10 |

Only serial-numbered cards go on a chase list. Unnumbered short prints and image variations are left out because there's no way to tell how many remain.
| `q` | Search phrase used for the one-tap search buttons |
| `copiesSeen` | Copies surfaced so far, never above `run` |
| `sightings` | List of `{date, kind, url, note, by}`; `kind` is `ebay-listed`, `ebay-sold`, `social` or `news` |

## Adding a product

Copy an existing product file, change its details and chase list, add its slug to `products` in `data/site.json`, and rebuild.

## Rules for logging a find

Only log a card when there is a link to a listing, a post with a photo, or a named tracker or news report, and only for the exact product. Link to the source; don't copy anyone's photos. Never use logos.
