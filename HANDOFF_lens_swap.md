# ABC — fix_lens_swap handoff (2026-11-08)

**Bug (Trevor, Chrome, v11.13):** with a Lens deployed, the card view for another Lens in hand had its Play button greyed out, marked "A Lens is already active", so you could not swap Lenses.

**Cause:** a regression from fix_dragdrop_cards, which I wrote. The engine has always allowed a swap: `playCrit` archives the active Lens (it goes to the discard pile, gets a grave marker, and pays no reward) and deploys the new one. Before dd, the old hand view's Play button always called it. The dd card view added `lensBusy`, which disabled Play, and `abcDdKind` refused to drag a Lens while one was active.

**Install:** `python3 fix_lens_swap.py && python3 build.py`.
**Writes:** `src/game.src.html` only, plus a `.bak_<stamp>`.
**Needs:** fix_dragdrop_cards.

## Changes
These are 6 anchored replacements; there is no new code block. The marker comment sits on the `abcDdKind` line.
- **Card view:** when a Lens is active, the button reads **⇄ Swap** and is enabled. The note now reads "Swapping archives **<old>** — no reward, and its thesis progress is lost."
- **Drag:** `abcDdKind` returns `'lens'` even when a Lens is active. The drop chip on the Lens slot reads "Swap Lens · archives <old>".
- **Hand:** during Strategize, Lens cards stay lit (`playable`) and read "Tap to swap" in both the framed and classic hand faces.
- **Swap behaviour:** the swap itself is the game's own `playCrit`, unchanged. Reader-Response still asks you to name its type first, and the Filtered Feed boss lock still applies.
- **vcheck:** 8 original lines changed (6 anchors, 2 of which appear twice). Placeholders and DATA are identical.

## Tests
- New: `test_lens_swap.py`, 13 checks. It covers:
  - On desktop and phone: the hand card lit and reading "Tap to swap"; Swap enabled with a note naming the Lens to be archived; clicking Swap and answering the Reader-Response prompt equips the new Lens, archives the old one to the discard and grave, and removes the new one from the hand.
  - Dragging onto the slot shows "Swap Lens" and swaps.
  - With no Lens active, the button reads Play and no note shows.
- `run_all.py` now includes it.
- validate.js: 8/8.
- Full suite: 29/29 suites.
