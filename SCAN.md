# How a scan works

Followed by Claude for each scheduled scan (9 AM and 4 PM Eastern). The site is a static GitHub Pages site built from the JSON in `data/`.

## Setup
1. Work in an up-to-date clone of `globalhittracker/globalhittracker.github.io` (`git pull --rebase` first, or a fresh `--depth 20` clone).
2. Data lives in `data/products/<slug>.json`, one per product in `data/site.json` "products". See README.md for fields. Tier `rdpa` is each product's 1/1 patch-auto set: MLB Debut Patch Autographs (197) in baseball, 2023/2024 Prem1ere Patch Autographs (106) in football. `run` is the print run: 1 = 1/1, 4 = set of printing plates, 5/8/10 = serial-numbered. Only serial-numbered cards are tracked. Check each product's `lastScan` and focus on what has surfaced since then.

## Browser pass first (when the Claude desktop app's built-in browser is reachable)
The built-in browser is signed in to X, Instagram and Facebook (read only: never like, follow, post or message). Load the `mcp__remote-devices__Claude_Browser__` tools with ToolSearch. If they can't reach the computer, say so in the run note and skip to Search.
- X, baseball: open https://x.com/Tp35Cards and scroll the timeline back to the product's lastScan, collecting each post's text and status link (a small javascript_tool loop that scrolls and reads `article` elements works; keep each call under ~30 s). TP35 posts every debut patch as "NAME DEBUT PATCH ... n/197". Log each one on that player's rdpa hit with the post's status URL.
- X, football: TP35 posts Prem1ere Patches as "NAME PREM1ERE PATCH ... n/106" (ignore /98, /105 and /270 counts, which are other years' sets).
- X search (Latest tab): `"chrome update" (superfractor OR "1/1" OR "/5" OR "/10" OR plate) since:YYYY-MM-DD` and the same with "chrome football". Good accounts: @Time2Rip (posts eBay listings), @SportsCardInv, @Topps, @1of1cardspotter, @WeTheHobby, @breakanalytics.
- Stadium Club Football (no patch autos): X search `"stadium club" football (auto OR "1/1" OR "/5" OR "/10" OR "gold rainbow" OR foilboard OR superfractor) since:YYYY-MM-DD`. Its 1/1 is the Gold Rainbow Foilboard (Members Only boxes use SuperFractor). Log Rookie Auto, Base Auto and Legends of the Lens Gold Rainbow /Red /5 /Black /10 /Club Reserve /10 sightings on the matching hit; other big Stadium Club 1/1s go in that product's pulls list.
- 2026-27 Topps Chrome Basketball (no patch autos; Jumbo out Dec 18, Hobby Dec 31): X search `"chrome basketball" (superfractor OR "1/1" OR logoman OR "/5" OR "/10") since:YYYY-MM-DD`. Ignore 2025-26 and Flagship/Hoops posts. Log Gold Logoman (Flagg, SGA, Wembanyama), Rookie Auto and Topps Chrome Auto SuperFractor/Red /5/Black /10 and base SuperFractor sightings on the matching hit; other big 1/1s go in pulls.
- Instagram: check @topps, @toppstouchdown, @toppsdugout and @tp35cards for posts since lastScan.
- Facebook (signed in; read only, never like, comment, join, post or message; about 10 page loads per run). Groups the user has joined come first, read newest-first with `?sorting_setting=CHRONOLOGICAL`, because in-group search returns very little:
  - Sports Cards Nonsense: https://www.facebook.com/groups/sportscardsnonsense/?sorting_setting=CHRONOLOGICAL (busiest; read every run)
  - TOPPS / TOPPS CHROME BST & Break (Humor Hitz): https://www.facebook.com/groups/750223293526768/?sorting_setting=CHRONOLOGICAL
  - Atlanta Braves Collectors: https://www.facebook.com/groups/braves/?sorting_setting=CHRONOLOGICAL
  Scroll back to lastScan with a javascript_tool loop over `div[aria-posinset]` (text + first `/posts/` link), keep posts matching chrome|update|debut|patch|prem1ere|superfractor|1/1|/5|/8|/10|plate, then open each match and look at its photo (screenshot or zoom), because captions are often vague ("2/5 from Costco update"). Log only when the photo shows the exact product, year and parallel, linking the post.
  Then, if joined, the public groups: Topps Chrome (groups/toppschrome), 2026 Bowman & Topps Chrome Autos/parallels (groups/1285250413319420), Topps Chrome Baseball Card Group (groups/210638429807017), Topps chrome NFL football (groups/886551964766201), Topps 2026 Football (groups/1408184087895590), NFL Football Cards (Jet Breakers, groups/1071156409985121). Check https://www.facebook.com/groups/joins/ for new card groups the user has joined.
  If Facebook shows a checkpoint, captcha or "suspicious activity" page, stop the Facebook pass at once and report it in the run note.
- Check each post is this exact product, year and parallel before logging.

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
