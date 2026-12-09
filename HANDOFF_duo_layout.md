# ABC — fix_duo_layout handoff (2026-12-07)

**What:** iPhone Duo layouts for the play screen.
- The cover screen.
- The open inner screen held sideways (a two-page book).
- The open inner screen held upright.

**Approved in preview:** the canvas mockups and the on-device test page (`abc_duo_preview.html`).

**Install:** `python3 fix_duo_layout.py && python3 build.py`
**Writes:** `src/game.src.html` only, plus a `.bak_<stamp>`.
**Needs:** the board redesign (`fix_board_layout_v1`..`v6`).
**Try it before installing:** `python3 make_duo_preview.py`. It writes `dist/ABC_duo_preview.html` and leaves `src/` untouched.

## Device facts (Apple tech specs)
- **Cover:** 5.4″, 1398×2034 px.
- **Inner:** 7.6″, 1878×2670 px. It folds like a book.
- **Point sizes:** Apple publishes none. I assumed the @3x scale, giving 466×678 pt for the cover and 890×626 / 626×890 pt for the inner screen.
- **Why that's safe:** each layout scales to fit the real window, so a different point size, or Safari's bars, only changes the scale.

## How it works
- **One more grid per posture.** The play screen is already one fixed-size stage (`.abc-stage`) with its parts placed on a CSS grid and scaled as a whole. This patch adds three stage sizes and grids, chosen by window size.
- **Phone parts.** Every Duo posture uses the phone stage's parts: touch sizes, the Inspect sheet and no tabletop tilt.
- **Body classes.** Duo posture adds `abc-duo` plus one of `abc-duo-c`, `abc-duo-l` or `abc-duo-p`, alongside the existing `abc-arena abc-phone`.

| Posture | Window (pt) | Stage | Layout |
|---|---|---|---|
| `c` cover | portrait, 420–540 wide, h/w 1.15–1.75 | 466×678 | Each page is one row: Backstage 2×2, Active and its moves, then deck and discard stacked. The opponent's Lens is a slim pill beside their name; yours sits above End Turn. Hand along the bottom. |
| `l` open sideways | landscape, 780–1000 wide, 460–700 tall, w/h 1.2–1.8 | 890×626 | Left page: the battlefield (phone grid). Spine: the phase tracker runs down the hinge; nothing to tap within 16 pt of it. Right page, your desk: Inspect panel, End Turn and a flat hand. A card opened from the hand reads on the right page and leaves the battlefield visible. |
| `p` open upright | portrait, 560–720 wide, h/w 1.15–1.75 | 626×890 | Opponent above the hinge: Backstage row, then Lens, Active and piles. Phase spine on the fold (y 429–461). You below: Lens and piles, Active, Backstage 2×2. End Turn and hand at the bottom. |

- **Other devices are untouched.** No other phone, iPad or desktop size falls in these ranges; the tests check 390×844, 430×932, 820×1180, 1024×768, 1280×720, 1280×800 and 1600×900.
- **Testing switches:**
  - `?duo=c`, `?duo=l` or `?duo=p` after the address (any browser), or `?duo=off`.
  - `localStorage abc_duo` set to `c`, `l`, `p` or `off`.
  - The existing classic-board escape hatch (`abc_layout=classic`) still wins.

## Code
- **JS block** (before `menuScreen`):
  - `abcDuoPosture()`, `abcDuoForced()`, `abcDuoSync()`, `ABC_DUO_STAGE`
  - Debug handle: `window.ABC_DUOX`.
- **Wraps** (reassignment, as earlier patches do):
  - `abcPhoneOn`: true in any Duo posture.
  - `abcArenaFit`: after the original runs, sets the Duo classes and the stage scale `--abc-k`, and refits names when the posture changes.
  - `abcLayoutSync`: clears the Duo classes when the arena is off.
- **CSS block:** about 75 rules scoped to `body.abc-arena.abc-phone.abc-duo-*[data-screen="play"]`. They place parts on the new grids and restyle the cover's Lens pills (a dark plate on the table). On the sideways desk, the Inspect hint says "tap" instead of "hover", and the hand-card view (`.modal-bg` holding `.hand-view`) starts at the hinge.
- **vcheck:**
  - 0 original lines changed.
  - Placeholders and the DATA block are identical.
  - All 19 script blocks compile.

## Tests
- **New `test_duo_layout.py`, 49 checks:**
  - **Each posture, at full size and with Safari's bars taking height:**
    - posture class, stage size and scale
    - every part on the stage with no overlaps
    - the spine on the hinge and nothing to tap within 16 pt of it (inner screen)
    - a real tap on the action button through the scaled stage
    - no page errors
  - **Card view:** a hand card opens on the right page sideways, and full screen on the cover and upright.
  - **Fold changes:** fold, unfold and rotate mid-match switch posture live and keep the same game, hand and Lens.
  - **Other devices:** seven non-Duo sizes are unchanged.
  - **Switches:** `?duo=`, the localStorage override and the classic escape hatch.
- **Changed `test_lens_swap.py`:** the "removed from hand" check now counts copies. When the random deal already held a second Reader-Response, it failed even though the swap worked (this happened on the unpatched baseline too).
- **`run_all.py`** now includes `test_duo_layout.py`.
- **Results:**
  - validate.js: 8/8.
  - Baseline (your source before this patch): 28/29. The one miss was the lens-swap test flaw above.
  - With the patch: 30/30 suites, including the new test.

## Not done / next
- **Not yet checked on a real Duo.** On-device measurements (the preview page's "Copy report") would confirm the point sizes; the layouts scale, so a mismatch only changes the scale.
- **Viewport Segments API:** not used, because WebKit doesn't expose it. The hinge is assumed at the screen's middle, which the preview page can verify.
- **Out of scope:** menus, Scrimmage map and other screens keep their current responsive behaviour on the Duo.
