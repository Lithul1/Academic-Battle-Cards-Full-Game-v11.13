# ABC — fix_duo_cardview handoff (2026-12-13)

**Bug, found by me while testing the next patch:** with the iPhone Duo open sideways, a card opened from the hand did not fit the right-hand page.

| Card type | Before |
|---|---|
| Lens | 468 pt wide; crossed the fold onto the battlefield |
| Bookmark, Act cards | 436 pt wide; came within 5 pt of the fold |
| Trivia | already fine |

**Cause:** the card view puts the card and its button column side by side, and that row is wider than one page of the open Duo. My Duo test opened only one random card, so it caught this only sometimes.

**Fix:** CSS only, and only for the sideways Duo layout (`body.abc-duo-l` card view):
- The buttons sit under the card.
- A Lens is sized to the page's height: about 344 pt wide, and its text keeps its readable size.
- Other cards are capped at 360 pt.

**Install:** `python3 fix_duo_cardview.py && python3 build.py`.
**Writes:** `src/game.src.html` only, plus a `.bak_<stamp>`.
**Needs:** fix_duo_layout and fix_dragdrop_cards.

## Tests
- **`test_duo_layout.py` (now 52 checks):** sideways, it opens a Lens, a Bookmark and a trivia card, and checks that each card view, buttons included, sits wholly on the right page: 16 pt or more from the fold, inside the screen, and above the bottom edge.
- **Without the fix:** the Lens and Bookmark checks fail.
- **With the fix:** 52/52.
- **vcheck:** 0 original lines changed.
