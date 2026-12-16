# ABC — fix_title_intro handoff (2026-12-15)

**Asked for (Trevor):** an animated title screen. A book opens and flips through to the title page, then a final page turns to the menu, using the game's own art.

**Install:** `python3 fix_title_intro.py && python3 build.py`.
**Writes:** `src/game.src.html` only, plus a `.bak_<stamp>`.
**Needs:** fix_menu_book (the book menu it hands over to).
**Preview without installing:** `python3 make_ti_preview.py`. It writes `dist/ABC_title_preview.html`. It plays once per tab; open a new tab or add `?intro=1` to see it again.

## The sequence (about 4 s plus two taps)
1. **Closed book.** It's centred on the table, in red leather with gilt tooling.
   - The cover has a cream pasted-on label holding `ABC_CREST`, then "A LITERARY SCRIMMAGE" and "VOL. XII".
   - Hint: "Tap the book to open it". This first tap also unlocks audio on phones.
2. **Opening (1.05 s per leaf).** The cover swings open onto marbled endpapers with an Ex Libris plate, and the book slides to centre. Four leaves then flip, 0.55 s apart, each with the page-flip sound. The plates, all drawn from game data at runtime:
   - **I and II, Dramatis Personae:** the first illustrated character of each of the 12 decks, with the deck name.
   - **III, The Critical Lenses:** six Lens illustrations.
   - **IV, A Bestiary of Mal-gorithms:** four boss portraits with names and subtitles.
   - **V, New Editions:** the three expansion boxes and the silver and gold booster art.
   - **Frontispiece:** the Sensory Over-lord. If that art is missing it falls back to a boss, then to the card back.
3. **Title page.**
   - Left page: the frontispiece.
   - Right page: the crest, "A Literary Scrimmage", "In Three Acts · Play · Campaign · Study", "Lakefront U Press", and a pulsing **Tap to begin** button.
4. **Final turn.**
   - The table and the right page clear, so the real menu's contents page shows through as the title leaf turns.
   - Then the overlay fades out, leaving the real menu's left page (the crest) where the frontispiece was.
   - On desktop the intro book is laid out at exactly the menu book's place and size. It follows the menu as it settles: fonts loading, resizes.
   - On phone the book is one page wide. Each leaf turns off to the left and fades, and the menu appears underneath.

## Controls and when it plays
- **Skipping:** Skip (top right) or Esc ends it at once. A tap while leaves are flipping jumps to the title page. Enter or Space advances.
- **When it plays:** once per browser session, on the first menu (`sessionStorage abc_intro_seen`). Coming back to the menu never replays it.
- **When it doesn't:**
  - Reduce motion or Calm effects (always wins).
  - `localStorage abc_intro = 'off'`.
  - Automated browsers (`navigator.webdriver`), so the existing test suites are unaffected.
- **Forcing it:** `?intro=1` (unless Reduce motion is on).

## Code
- **JS block** (before `menuScreen`):
  - `ABC_TI` state and `abcTiStart`, `abcTiPlates`, `abcTiTitle`, `abcTiRect`, `abcTiFit`, plus the stage functions.
  - `render` is wrapped: after the first menu render it starts the intro if it's wanted.
  - Debug handle: `window.ABC_TIX` = `{state, start, end, advance, wanted}`.
- **CSS block:**
  - The leaves are 3D (`preserve-3d`), hinged on the spine, with two `backface-visibility:hidden` faces.
  - Leaves that land on the left take a rising z-index, so the last one turned sits on top.
  - Only transform and opacity animate; there are no filters.
- **No new assets:** every picture is an existing data URL (`ABC_CREST`, character `img`, `DATA.crits[].img`, `ABC_BOSS_IMG`, `EXPANSIONS[].box`, `PACK_ART`, `ABC_SOL_FACES`).
- **vcheck:**
  - 0 original lines changed.
  - Placeholders and the DATA block are identical.
  - All 19 script blocks compile.

## Tests
- **New `test_title_intro.py`, 33 checks:**
  - **Desktop and phone:**
    - the closed book opens over the menu already in place
    - the open book matches the menu book's place and size exactly (desktop)
    - at least 25 real pictures on the plates
    - the menu can't be tapped through
    - tap opens, the leaves flip in order, then the title page, with a page-flip sound per leaf and the last-turned leaf on top
    - no sideways scroll
    - Tap to begin clears the table so the menu shows through, then the overlay is gone and the menu works straight away
    - returning to the menu doesn't replay it
    - no page errors
  - **Controls:** Skip, Esc mid-flip, a tap mid-flip jumping to the title page, and Enter.
  - **When it stays away:** automated browsers skip it unless forced; Reduce motion skips it even when forced; `abc_intro=off` turns it off.
- **`run_all.py`** now includes `test_title_intro.py`.
- validate.js: 8/8. Full suite: every suite unrelated to the still-pending patches passes (29/32 on this build alone; the 3 others test fix_duo_cardview / fix_pixel_menu_fx, which this build lacks). With fix_duo_cardview + fix_pixel_menu_fx + this patch together: title 33/33, menu book 44/44, pixel FX 45/45, Duo 52/52.
