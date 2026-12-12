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
