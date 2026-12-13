# How a scan works

Followed by Claude for each scheduled scan (4 PM and midnight Eastern). The site is a static GitHub Pages site built from the JSON in `data/`.

## Setup
1. Work in an up-to-date clone of `globalhittracker/globalhittracker.github.io` (`git pull --rebase` first, or a fresh `--depth 20` clone).
2. Data lives in `data/products/<slug>.json`, one per product in `data/site.json` "products". See README.md for fields. Tier `rdpa` is each product's 1/1 patch-auto set: MLB Debut Patch Autographs (197) in baseball, 2023/2024 Prem1ere Patch Autographs (106) in football. `run` is the print run: 1 = 1/1, 4 = set of printing plates, 5/8/10 = serial-numbered. Only serial-numbered cards are tracked. Check each product's `lastScan` and focus on what has surfaced since then.

## Search (send independent searches together)
3. Aggregate sources first:
   - Baseball: Breaking Analytics "has it been pulled" / "still out there" pages, Baseball America debut patch tracker, numbered.tech, SI/Yahoo debut patch tracker, TP35's posts.
   - Football: binderiq.app Prem1ere Patch tracker, hausofsportscards.com Prem1ere Patch tracker, SI "PREM1ERE Patch Tracker", TP35 Cards.
   - Both: ripped.topps.com "biggest pulls", SI Collectibles, Cardlines, Heavy/Yahoo collectibles, and broad searches: "<product> superfractor", "<product> 1/1 pulled", "<product> red /5 auto", "<product> black /10", plus case-hit inserts (baseball: Helix, Alter Ego, Glass Canvas, Radiating Rookies, printing plates, Lava Lamp /8; football: Kaiju, Ultra Violet, Helix, Glass Canvas, Shadow Etch, Day 1, Madden 99 Club, Lombardi Trophy, Gold Shield). Include eBay, Instagram, Reddit, YouTube, Whatnot, Fanatics Live and eBay Live.
4. X pass: WebSearch with allowed_domains ["x.com","twitter.com"], mode "extended": "Topps Chrome Update pulled", "Chrome Update debut patch pulled", "Chrome Football superfractor pulled", "Prem1ere patch pulled", "<product> 1/1". Watch @Topps, @breakanalytics, @SportsCardInv, @gurucollects, @BaseballAmerica, @TP35Cards, breakers and shops.
5. Player-specific searches for the highest-value names still unseen; rotate through the rest across runs.
6. Only log a find with a specific link (listing, post or clip showing the card, or a named tracker/news report), for this exact product and year and the exact card type and parallel. Skip unverified claims.

## Record
7. Chase-list find: append a sighting {date, kind "ebay-listed"|"ebay-sold"|"social"|"news", url, note, by "scan"}; never duplicate a URL. Name the platform and serial in the note. Raise copiesSeen only for a different copy (compare serials; plates count each colour once, max 4; 1/1 becomes 1; never exceed run).
8. Notable serial-numbered find not on the chase list: add to `pulls` {id, card, source, url, date}, no duplicates. Never log unnumbered short prints or image variations.
9. Per product: set `lastScan` to now (UTC) and rewrite `summary` (2-3 plain sentences: patch autos known pulled out of the total, biggest finds, or that nothing new surfaced).
10. Keep JSON at 1-space indentation, `ensure_ascii=False`.

## Publish
11. `python3 build.py` (must print "Built"), commit "Scan YYYY-MM-DD HH:MM: <n> new finds" as "Global Hit Tracker" <noreply@globalhittracker.github.io>, push with `git -c push.negotiate=true push origin main`.

## Rules
No logos, no copied images; link to sources. Don't change the design, build.py or any chase list (no adding/removing hits) during a scan. Don't delete anything.
