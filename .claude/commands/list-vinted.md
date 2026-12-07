---
description: Turn photos in the Vinted folder into Vinted UK draft listings (drafts only, never published)
argument-hint: "[max items, e.g. 1]"
---

Run the Vinted listing workflow in CLAUDE.md from start to finish. Follow its hard rules exactly.

Max items this run: $ARGUMENTS (if blank, do every item).

1. Read `config.json`. If `pricing` is `UNSET`, ask the user whether to use `median` or `below_median`, save their answer, and carry on.
2. Run `python3 group_photos.py` and read `items.json`. If the photo folder is missing or empty, say so and stop.
3. Before opening Vinted, load the Claude in Chrome tools and check that the user is signed in at vinted.co.uk. If you see a login prompt, a captcha or a warning, stop and tell the user.
4. Work through the items one at a time in order, following the per-item workflow in CLAUDE.md. Look at every photo before you decide anything. If anything is uncertain, skip the item.
5. Finish with the end-of-run summary from CLAUDE.md.
