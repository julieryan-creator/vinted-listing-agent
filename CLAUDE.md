# Vinted listing agent

Turns item photos into Vinted UK **draft** listings. The user reviews and publishes; Claude never does.

Settings live in `config.json`: photo folder, the time gap between items, photo count limits and pricing mode.

## Hard rules (never break these)
- NEVER click Publish or Upload on a listing. Save as draft only.
- Never change account settings, messages, offers or payments.
- One item at a time, at a human pace. No bulk actions, no parallel tabs.
- If brand, size or condition is uncertain, or a field doesn't fit, SKIP the item. Leave its photos where they are and give the reason in the end summary.
- If Vinted shows a captcha, a login prompt or any warning, STOP and tell the user. Do not try to get past it.
- Never type a password. If you're signed out, stop and ask the user to sign in.

## Inputs
- Photos are in `photos_dir` from `config.json`.
- Each item is 3–5 photos taken together. The LAST photo of each item is the label or size tag.
- `python3 group_photos.py` groups photos by capture time and writes `items.json`. Items with a `warnings` list need a visual check. If a group holds two items, split it after the tag photo. If you can't tell, skip it.

## Per-item workflow
1. **Identify** from the photos: brand, item type, size (read from the tag), colour, material and condition. Use Vinted's condition scale: New with tags / New without tags / Very good / Good / Satisfactory. Note any visible flaws.
2. **Price**: search Vinted for similar items (same brand, type, size and condition). Price according to `pricing` in `config.json`:
   - `median`: the median of the comparables.
   - `below_median`: slightly below the median, for a quick sale.
   Round to the nearest £1. If you find fewer than 3 good comparables, say so in the summary.
3. **Write**:
   - Title, at most about 60 characters: Brand + item + key detail + size.
   - Description: 3–5 short lines (fit, material, condition, flaws, measurements if visible), then 3–5 relevant keywords. Friendly and honest. No hype, no emojis.
4. **Draft in Chrome** (Claude in Chrome): go to vinted.co.uk and click Sell now. Upload the photos with the tag photo last. Fill every field: category, brand, size, condition, colour, material, price and parcel size. Then click **Save as draft**.
5. **Move** that item's photos into `<photos_dir>/<listed_subdir>/`. Only do this after the draft has saved.
6. **Log** a row in `log.csv`: `date,item,brand,size,price,status`. Use YYYY-MM-DD for the date, the title for the item, and a status of `drafted` or `skipped: <reason>`.

## End-of-run summary
Keep it short:
- Items drafted (title and price)
- Items skipped, with the reason for each
- Anything the user needs to check
