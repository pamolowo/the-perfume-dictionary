# 0011 — Bright editorial redesign (UI/UX PRD v1.0)

Status: accepted (owner, 2026-12-12). Source: `docs/prd/redesign-PRD-v1.md`. Front-end only; no API changes.

**Decisions.**
1. **One light theme.** The automatic dark theme (it followed the device's dark mode) is removed: warm vanilla
   `#FFF8F1` is the page, white cards, espresso `#2B1B1D` text; espresso stays for the banner and footer.
2. **Raspberry, accessibly.** `#E83E72` is used for display type ≥ 24 px and decoration (3.7:1 on vanilla). Links,
   buttons, focus and active states use `#C2255C` (5.4:1 on vanilla, 5.7:1 under white text) — same colour family,
   meets WCAG AA for normal text (PRD §8, §37).
3. **Scent colours.** One token per accord/family (`--accord-*`, PRD §9; plus earthy, fresh, chypre, fougère).
   Text never sits on the full colour: chips and cards use a light tint (`color-mix`) with a dot of the full colour,
   and the name is always written out, so Leather/Smoky/Woody/Spicy (below 4.5:1 with dark text) stay readable.
4. **Shared components** (`ui.tsx`, `accord-chip.tsx`, `perfume-entry.tsx`, `directory.tsx`, `prose.tsx`); pages don't
   hard-code colours.
5. **Houses and Perfumers** load the whole list (~160 each, via `loadAll`) and offer search + A–Z on the page,
   instead of 60-per-page paging, because the API has no letter filter (and no perfumer search) and the PRD keeps
   backend changes out of this phase.
6. **Personal Fragrance Assistant** has a homepage card and nav link leading to one "coming soon" page; footer
   "Personal" links stay hidden until each feature exists (owner decision).
7. **About pages.** Data sources and Methodology describe the real pipeline. Privacy and Terms are plain-language
   **drafts** (noindex, marked as drafts) for the owner to review; contact email and governing law are placeholders.
8. Developer information (API build) shows only outside production; the banner is a short consumer message.

## Refinement (owner, 2026-12-12) — `docs/prd/notes-assistant-refinement-PRD.md`

"Use colour to guide the eye. Use cards to define actions. Use whitespace to organise knowledge."
1. **Notes** is an open reference list again: one family per row, a colour dot beside the serif family name, a small
   muted note count, very light separators (`#EAD8D4`), notes as text links. On hover a note takes its family colour,
   mixed 45 % with espresso so every family stays ≥ 4.5:1 (pure citrus yellow or white floral would be unreadable as text).
2. **Note search** keeps the whole dictionary on screen and highlights matches in place (raspberry text, pale pink),
   with "Jump to" links; matching still uses the API, so other names count (orris → Iris).
3. **Houses and Perfumers** directories drop their cards for open entries with thin rules (refinement §35).
4. **Home Assistant card** uses the §22 gradient and is 20 % shorter (350 → 280 px at desktop); the four hover chips
   are gone (one CTA, refinement §20–21).
5. **Assistant page**: 2 × 2 action cards in the §26 colours, 12 px radius, subtle border/lift/colour on hover
   (200 ms), simple line icons; Layering copy now mentions suggested spray ratios.
6. The full navigation shows from 1024 px; tablets use the menu (at 768 px the six links squeezed the logo onto
   three lines).
7. Kept from the first decision: buttons and links use the accessible raspberry `#C2255C` (the §18 `#E83E72` would
   put white text at 3.9:1). Family tokens updated to §8 (earthy `#A88F68`, white floral `#E8D8A8`).
