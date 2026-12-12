# PRD — Notes Page & Personal Fragrance Assistant UI Refinement

**Product:** The Perfume Dictionary  
**Scope:** Notes Page + Personal Fragrance Assistant  
**Purpose:** UI/UX refinement of the existing implementation  
**Implementation Instruction:** Modify the current build. Do not rebuild unrelated pages or change existing backend/API functionality.

---

# 1. Objective

Refine the recently redesigned Notes and Personal Fragrance Assistant interfaces while preserving the new brighter visual identity.

The current redesign successfully introduces:

- warm cream backgrounds;
- raspberry brand accents;
- accord colours;
- brighter navigation;
- improved buttons;
- Personal Fragrance Assistant integration.

However, the redesigned Notes page has become too visually dense because every note family is presented inside a large coloured card.

The goal is to combine:

**the spacious editorial layout of the original Notes page**

with

**the brighter colour system of the new design.**

The Personal Fragrance Assistant should retain its card-based design because its four cards represent discrete user actions rather than large quantities of reference information.

---

# 2. Core Design Principle

## Editorial First, Cards Second

Do not place every type of content inside a card.

Use cards where content represents:

- actions;
- recommendations;
- discrete products;
- personalised results;
- interactive tools.

Use open editorial layouts where content represents:

- reference information;
- dictionaries;
- long lists;
- taxonomies;
- educational content.

Therefore:

| Content | UI Treatment |
|---|---|
| Notes | Open editorial list |
| Note families | Open sections |
| Individual notes | Text links |
| Accord navigation | Coloured pills |
| Assistant functions | Cards |
| Recommendations | Cards |
| Blind-buy result | Card |
| Layering result | Card |
| Scent DNA | Visual/card-based |
| Latest releases | Small cards |

---

# 3. NOTES PAGE — CURRENT ISSUE

The current Notes redesign uses a two-column grid of pastel cards.

Examples include:

- Amber;
- Aquatic;
- Aromatic;
- Citrus;
- Earthy;
- Floral;
- Fruity;
- Gourmand;
- Green;
- Leather;
- Musk;
- Powdery;
- Smoky;
- Spicy;
- White Floral;
- Woody.

Each card contains all notes associated with the family.

This produces excessive visual containment.

Large families such as:

- Floral;
- Fruity;
- Gourmand;
- Woody;
- Spicy;

contain many links, making the cards visually crowded.

The pastel colours themselves are not the problem.

The problem is:

**too many boxes + too much text inside each box + two-column competition for attention.**

---

# 4. NOTES PAGE — REQUIRED CHANGE

Restore the general structural layout of the original Notes page.

Each note family should appear as an independent horizontal section.

Use:

**one note family per row.**

Do NOT use the current two-column card grid.

Do NOT place every family inside a large coloured rectangle.

---

# 5. Notes Page Structure

Recommended structure:

```text
NOTES

The raw materials and impressions perfumes are described with,
grouped by family.

Many have other names: search for orris and you'll find iris.


[ Search notes — e.g. vanilla, rose, orris          ] [ Search ]


● Amber

Amber Accord   Amberketal   Ambermax   Amberwood
Ambrocenide   Ambrofix   Benzoin   Balsam of Peru ...


────────────────────────────────────────


● Aquatic

Algae   Aquatic Accord   Aquatic Flowers   Calypsone
Caviar   Fresh Wind   Green Watery Accord ...


────────────────────────────────────────


● Aromatic

Absinthe   Aromatic Notes   Artemisia   Basil
Basil Verbena   Bay   Camphor   Chamomile ...


────────────────────────────────────────


● Citrus

Bergamot   Bitter Orange   Blood Orange   Candied Citrus
Citron   Grapefruit   Lemon ...


────────────────────────────────────────
```

Continue this structure for every family.

---

# 6. Notes Page Background

Retain the new warm cream background.

Primary:

`#FFF8F1`

Do NOT restore the previous dark background.

The objective is to retain the brightness of the redesign while restoring the spaciousness of the original structure.

---

# 7. Note Family Colour

Continue using the new accord/family colour system, but use colour subtly.

Each note family should receive:

1. a small coloured dot;
2. optionally a very subtle coloured heading accent;
3. optional coloured hover state.

Example:

### ● Floral

Dot:

`#FF8FAB`

### ● Fruity

Dot:

`#FF5D73`

### ● Citrus

Dot:

`#FFD166`

### ● Aquatic

Dot:

`#68C5DB`

### ● Green

Dot:

`#70C1A0`

The colour should identify the family without creating a large block of colour.

---

# 8. Family Colour Tokens

Use the existing semantic colour system.

```text
Amber        #F2A65A
Aquatic      #68C5DB
Aromatic     #84A98C
Citrus       #FFD166
Earthy       #A88F68
Floral       #FF8FAB
Fruity       #FF5D73
Gourmand     #D99058
Green        #70C1A0
Leather      #8B5E4B
Musk         #D8C8D8
Powdery      #C8A2C8
Smoky        #706A78
Spicy        #D95D39
White Floral #E8D8A8
Woody        #A8785A
```

Use these as semantic tokens rather than repeating raw hex values throughout components.

---

# 9. Note Family Heading

Each family heading should use the existing serif display typography.

Example:

**● Floral**

Family name:

- serif;
- dark espresso;
- medium-large;
- clear visual hierarchy.

Dot:

- approximately 8–10px;
- semantic family colour.

---

# 10. Note Count

Retain the useful note count introduced in the redesign.

Example:

**● Floral**                 **55 notes**

However, the count should be visually secondary.

Use:

- small sans-serif;
- muted text;
- aligned near the family heading.

Do not allow the count to compete with the heading.

---

# 11. Individual Notes

Individual notes should remain text links.

Example:

`Rose`  
`Jasmine`  
`Peony`  
`Tuberose`  
`Orange Blossom`

Do NOT turn every note into a pill or button.

This would recreate the same clutter problem.

Instead use:

- compact text links;
- natural wrapping;
- comfortable spacing;
- subtle underline or colour on hover.

---

# 12. Note Hover State

Default:

Dark espresso text.

Hover:

Family accent colour.

Optional:

Thin underline.

Example:

`Rose`

on hover:

pink text + subtle underline.

Transitions should be approximately:

`150–200ms`

Avoid movement or scaling on individual note links.

---

# 13. Family Separators

Use subtle horizontal separators between note families.

Recommended:

`#EAD8D4`

The separator should be very light.

Purpose:

- structure;
- scanning;
- separation;

without recreating cards.

---

# 14. Vertical Spacing

Increase breathing room.

Each family should have approximately:

`28–40px`

vertical spacing.

Large families should naturally wrap across multiple lines.

Do not artificially constrain each family to the same height.

---

# 15. Desktop Notes Layout

Desktop:

One family per row.

Notes may wrap naturally across the available content width.

Maximum content width should remain aligned with the rest of the site.

Do not use two columns for families.

---

# 16. Tablet Notes Layout

Maintain:

one family per row.

Allow notes to wrap.

Reduce horizontal padding appropriately.

---

# 17. Mobile Notes Layout

Maintain:

one family per section.

Individual notes wrap naturally.

The family heading and note count may stack if required.

Do not introduce cards on mobile.

---

# 18. Notes Search

Retain the redesigned search.

Placeholder:

> Search notes — e.g. vanilla, rose, orris

Search button:

Raspberry.

`#E83E72`

Search should remain near the top of the page.

---

# 19. Search Results

When searching for a note:

Highlight matching notes.

Optionally scroll directly to the relevant family.

Example:

Search:

`vanilla`

Result:

### Gourmand

... Marshmallow · Praline · **Vanilla** · Vodka ...

The match may receive:

- raspberry text;
- subtle pale-pink background highlight.

Avoid opening a modal for basic note search.

---

# 20. Personal Fragrance Assistant — Homepage Card

Retain the existing homepage Assistant feature.

Current structure:

**Coming Soon**

### Meet your Personal Fragrance Assistant

> Discover fragrances based on what you actually enjoy.

**Find My Perfume**

The peach → pink → lilac gradient should remain.

---

# 21. Assistant Homepage Card Refinement

Reduce the vertical height of the Assistant homepage card by approximately:

**15–20%.**

The current implementation contains more vertical space than required.

Maintain generous whitespace, but make the feature feel more integrated with the homepage.

Do not add multiple additional buttons to the homepage card.

The primary homepage CTA remains:

**Find My Perfume**

Clicking the card or CTA opens `/assistant`.

---

# 22. Assistant Gradient

Recommended gradient:

```css
linear-gradient(
  110deg,
  #FFB38A,
  #FFB3C7,
  #CDB4DB
)
```

The exact gradient may be softened to preserve text contrast.

Avoid highly saturated neon gradients.

---

# 23. Assistant Page

Retain the current dedicated Personal Fragrance Assistant page.

Header:

**Coming Soon**

# Personal Fragrance Assistant

Supporting text:

> Discover fragrances based on what you actually enjoy. We're building it on top of the dictionary, so every suggestion will come with the notes and accords behind it.

---

# 24. Assistant Actions

Retain the four primary Assistant actions:

### Find My Perfume

Description:

> Tell it a few perfumes you love and what you're in the mood for; it suggests perfumes from the dictionary and explains why, using their notes and accords.

---

### Blind Buy Check

Description:

> Before buying something you haven't smelled, compare it with what you already enjoy: shared notes, accords and family.

---

### Layer My Collection

Description:

> Ideas for wearing two of your perfumes together, from how their accords combine to suggested spray chemistry.

Change "spray chemistry" if needed to:

> suggested spray ratios.

Preferred final wording:

> Ideas for wearing two of your perfumes together, including how their notes and accords complement each other and suggested spray ratios.

---

### Build My Scent Profile

Description:

> Your favourite notes, accords and families in one place, in the same colours you see across the dictionary.

---

# 25. Assistant Card Layout

Unlike Notes, the Assistant should retain cards.

Reason:

Each card represents one discrete action.

Desktop:

2 × 2 grid.

```text
┌────────────────────┐ ┌────────────────────┐
│ Find My Perfume    │ │ Blind Buy Check    │
└────────────────────┘ └────────────────────┘

┌────────────────────┐ ┌────────────────────┐
│ Layer Collection   │ │ Build Scent Profile│
└────────────────────┘ └────────────────────┘
```

Tablet:

2 × 2 where space allows.

Mobile:

1 column.

---

# 26. Assistant Card Colours

Retain soft differentiated backgrounds.

Suggested:

### Find My Perfume

Soft peach:

`#FFF0E8`

### Blind Buy Check

Soft pink:

`#FFE4EE`

### Layer My Collection

Soft lilac:

`#F2EBFA`

### Build My Scent Profile

Soft mint:

`#E6F5F0`

Text:

Deep espresso.

`#2B1B1D`

---

# 27. Assistant Card Interaction

Current "Coming Soon" cards should still feel interactive enough to communicate future functionality.

Hover:

- slightly stronger border;
- very small elevation;
- subtle background saturation increase.

Do not use dramatic scaling.

Recommended transition:

`180–220ms ease`

---

# 28. Assistant Card Icons

Optional.

If icons are introduced, use simple line icons.

Possible:

Find My Perfume → sparkle/search

Blind Buy → shopping bag/check

Layer Collection → overlapping droplets/bottles

Scent Profile → fingerprint/profile

Icons should support the text rather than dominate it.

Do not introduce emoji as the primary icon system.

---

# 29. Assistant Supporting Navigation

Retain:

**Browse Perfumes**

and

**Explore Accords**

These provide useful fallbacks while Assistant functionality is still being built.

Primary:

Browse Perfumes — raspberry filled button.

Secondary:

Explore Accords — outlined/light button.

---

# 30. Assistant Navigation

Retain **Assistant** in the main navigation.

Use raspberry for:

- active state;
- hover underline;
- active page indicator.

Do not make it look disconnected from the rest of the site.

---

# 31. Shared Design Language

The Assistant must use the same colour semantics as the Dictionary.

Example:

If:

Floral = pink

Fruity = raspberry

Aquatic = blue

Green = mint

Gourmand = caramel

then these colours must remain consistent inside:

- Notes;
- Accords;
- Assistant;
- Scent DNA;
- recommendations;
- layering;
- blind-buy results.

---

# 32. Future Scent Profile

When implemented, Scent Profile should use the same semantic colours.

Example:

```text
Floral      █████████░ 92%
Fruity      ████████░░ 86%
Gourmand    ███████░░░ 74%
Woody       ████░░░░░░ 43%
```

The visual system should therefore be established now.

---

# 33. Future Blind Buy Check

Do not implement full functionality as part of this UI refinement unless already scheduled.

Future result structure should support:

```text
Taste Match             92%
Blind Buy Confidence    87%
Collection Similarity   73%
Collection Uniqueness   48%
```

Verdict:

**BUY**

or:

**BUY IF CHEAP**

**SAMPLE FIRST**

**SKIP**

---

# 34. Future Layering Lab

The future Layering feature should use cards because each recommendation is a discrete recipe.

Example:

### Perfume A + Perfume B

**Compatibility: 91%**

Result:

Fruity · Floral · Vanilla · Musky

Suggested ratio:

2 sprays A  
1 spray B

---

# 35. Do Not Over-Card the Application

This is a critical implementation requirement.

Do not automatically wrap content in:

```text
background
border
border-radius
shadow
```

simply because a reusable Card component exists.

Use cards selectively.

### Cards appropriate for:

- Assistant actions;
- perfume results;
- latest releases;
- recommendations;
- layering recipes;
- blind-buy analysis;
- personalised results.

### Cards inappropriate for:

- long Notes lists;
- Houses A–Z lists;
- Perfumer directories;
- long taxonomies;
- basic editorial content.

---

# 36. Shadows

Use shadows sparingly.

Assistant cards may use a very subtle shadow on hover.

Notes sections should use:

**no shadow.**

Note families should not appear elevated.

---

# 37. Border Radius

Assistant cards:

`10–14px`

Buttons:

rounded/pill style where already used.

Notes:

No outer container radius because there should be no family card.

---

# 38. Typography

Retain current typography.

Serif:

- page titles;
- section headings;
- Assistant action titles;
- fragrance names.

Sans-serif:

- body copy;
- descriptions;
- note links;
- navigation;
- buttons;
- metadata.

Do not replace the current editorial serif identity.

---

# 39. Footer

Retain the dark espresso footer currently used in the redesign.

This provides useful contrast against the cream site.

Background:

`#2B1B1D`

Text:

Warm cream.

Maintain:

- brand description;
- Explore links;
- About links;
- Fragrance Assistant link.

---

# 40. Header

Retain the new light header.

Background:

Warm cream.

Assistant remains visible alongside:

Perfumes  
Notes  
Accords  
Houses  
Perfumers

Search remains on the right.

---

# 41. Responsive Requirements

Test at minimum:

`1440px`

`1024px`

`768px`

`390px`

Ensure:

- no note text overlaps;
- note links wrap correctly;
- Assistant cards stack correctly;
- search remains usable;
- navigation adapts appropriately;
- footer remains readable.

---

# 42. Accessibility

Requirements:

- semantic headings;
- keyboard-accessible note links;
- visible focus state;
- accessible search label;
- sufficient contrast;
- semantic buttons;
- no colour-only meaning.

Family dots must always appear alongside family names.

---

# 43. Do Not Change

For this implementation:

DO NOT change:

- API architecture;
- note data;
- current note-family relationships;
- routing structure;
- database;
- fragrance data;
- accord data;
- House data;
- Perfumer data;
- search backend;
- existing Assistant route.

This task is primarily a frontend refinement.

---

# 44. Implementation Priority

## Priority 1

Replace Notes two-column pastel-card layout with the open one-family-per-row editorial layout.

## Priority 2

Retain semantic family colours through small dots and hover accents.

## Priority 3

Retain Notes search and note counts.

## Priority 4

Reduce homepage Assistant card height by approximately 15–20%.

## Priority 5

Keep dedicated Assistant page as four cards.

## Priority 6

Ensure responsive behaviour.

---

# 45. Acceptance Criteria — Notes

The Notes refinement is complete when:

1. Warm cream background remains.

2. Two-column family card grid is removed.

3. Each note family occupies one horizontal section.

4. Large pastel family backgrounds are removed.

5. Each family has a semantic coloured dot.

6. Family heading remains serif.

7. Note count remains visible but secondary.

8. Notes remain compact text links.

9. Notes wrap naturally.

10. Subtle separators exist between families.

11. Search remains at the top.

12. Mobile retains the open layout.

13. No information from the existing Notes page is removed.

---

# 46. Acceptance Criteria — Assistant

The Assistant refinement is complete when:

1. Homepage Assistant gradient remains.

2. Homepage Assistant panel height is reduced approximately 15–20%.

3. Find My Perfume remains the primary CTA.

4. Dedicated Assistant route remains accessible.

5. Four Assistant functions remain visible.

6. Assistant uses a 2 × 2 card layout on desktop.

7. Cards stack appropriately on mobile.

8. Each card retains a soft differentiated colour.

9. Browse Perfumes and Explore Accords remain available.

10. Assistant remains visible in main navigation.

11. Assistant styling uses the same design system as the Dictionary.

---

# 47. Final UX Principle

The redesigned interface should feel:

**spacious rather than boxed**

**colourful rather than dark**

**editorial rather than dashboard-like**

**cheerful rather than childish**

**premium without being overly serious**

**informative without appearing crowded**

The Notes page should feel like browsing a beautifully designed fragrance reference book.

The Personal Fragrance Assistant should feel like entering the interactive, personalised part of that same reference book.

The two experiences should be visually related but should not use identical layout patterns.

## Final rule

> **Use colour to guide the eye. Use cards to define actions. Use whitespace to organise knowledge.**