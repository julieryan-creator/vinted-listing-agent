# Vinted listing agent

A [Claude Code](https://claude.com/claude-code) workflow that turns item photos in a folder into **draft** listings on Vinted UK. You review the drafts and publish them yourself. The agent never publishes.

> **Personal use, at your own risk.** Vinted's terms may restrict automated tools on the site. Read them before using this. The workflow goes at a human pace, one item at a time, saves drafts only, and stops at any captcha, login prompt or warning. Your account is still your responsibility.

## How it works

1. You photograph each item (3–5 photos), with the **size/label tag as the last photo**, and the photos sync to a folder.
2. `group_photos.py` groups the photos into items by the time each photo was taken and writes `items.json`.
3. `/list-vinted` runs the whole workflow for each item:
   - identifies brand, type, size, colour, material, condition and flaws from the photos
   - prices it from similar items on Vinted (median, or slightly below for a quick sale)
   - writes a title and an honest description
   - fills in the Sell form in Chrome and **saves it as a draft**
   - moves the photos to `Listed/` and adds a row to `log.csv`
4. You get a summary: what was drafted, what was skipped and why, and what to check.

The rules the agent follows are in [CLAUDE.md](CLAUDE.md).

## Requirements

- macOS (the script reads photo dates with `sips`)
- Python 3, standard library only
- Claude Code with the [Claude in Chrome](https://claude.com/chrome) extension, signed in to vinted.co.uk

## Setup

```bash
git clone https://github.com/julieryan-creator/vinted-listing-agent.git
cd vinted-listing-agent
cp config.example.json config.json
```

Edit `config.json`:

| Setting | What it does |
|---|---|
| `photos_dir` | Folder your item photos land in |
| `listed_subdir` | Subfolder that drafted items' photos are moved to |
| `gap_seconds` | Pause between photos that marks a new item (default 90) |
| `min_photos` / `max_photos` | Expected photos per item (default 3–5) |
| `pricing` | `median` or `below_median` (if left `UNSET`, you're asked on the first run) |

## Usage

Open Claude Code in this folder and run:

```
/list-vinted 1
```

Start with one item and check the draft. Leave out the number to do every item in the folder.

To check the grouping on its own:

```bash
python3 group_photos.py
```
