# Product Requirements Document

## The Perfume Dictionary — Current Build UI/UX Redesign

**Product:** The Perfume Dictionary  
**Project Type:** Existing Website Redesign  
**Version:** 1.0  
**Status:** Proposed  
**Scope:** Visual design, navigation refinement, component styling and homepage enhancement  
**Primary Goal:** Transform the existing dark interface into a brighter, warmer and more engaging fragrance-discovery experience without rebuilding the existing application architecture.

---

# 1. Product Overview

The Perfume Dictionary is an API-connected fragrance discovery platform that allows users to explore perfumes, perfume houses, fragrance notes, accords and perfumers.

The current build already contains the main information architecture and catalogue interfaces required for the core Perfume Dictionary experience.

Existing primary sections include:

- Home
- Perfumes
- Notes
- Accords
- Houses
- Perfumers
- Search

The purpose of this redesign is not to replace this structure.

The redesign will create a brighter and more recognisable visual identity while improving discovery, readability, interaction and preparation for upcoming features including the Personal Fragrance Assistant.

---

# 2. Current Build

The current website uses:

- very dark brown/black page backgrounds;
- cream/off-white typography;
- muted pink accent colour;
- serif display typography;
- minimalist navigation;
- text-led catalogue layouts;
- pill-shaped accord filters;
- understated borders;
- dark search fields;
- simple footer navigation.

The visual style currently feels:

- editorial;
- premium;
- sophisticated;
- minimal;
- fragrance-focused.

However, the extensive dark background also makes the experience feel:

- heavy;
- muted;
- less cheerful;
- visually repetitive across long catalogue pages;
- less suited to colourful fragrance discovery.

The redesign should preserve the sophistication while introducing more warmth, colour and visual hierarchy.

---

# 3. Product Objective

Create a visual system that makes The Perfume Dictionary feel:

**Bright**

**Cheerful**

**Modern**

**Editorial**

**Premium**

**Discoverable**

**Colourful without becoming childish**

The interface should communicate:

> Fragrance is sophisticated, but fragrance discovery should also be joyful.

---

# 4. Design Principle

The redesign should follow the principle:

## Bright editorial fragrance discovery

The application should not resemble a generic cosmetics e-commerce store.

It should remain recognisable as a **fragrance knowledge and discovery platform**.

The visual identity should combine:

**Editorial typography**

+

**Warm neutral surfaces**

+

**Bright fragrance-inspired colours**

+

**Structured fragrance information**

+

**Interactive discovery**

---

# 5. Elements to Preserve

The following aspects of the existing design should be retained.

## Serif Display Typography

The current large serif headings provide a strong editorial identity.

Examples include:

- Every perfume, explained.
- Perfumes
- Notes
- Accords
- Houses

These should remain prominent.

## Minimal Navigation

The navigation should remain relatively simple.

## Content-First Design

Fragrance information should remain the primary focus.

Decorative elements should support discovery rather than overwhelm content.

## Existing Information Architecture

Do not remove or fundamentally restructure:

- Perfumes
- Notes
- Accords
- Houses
- Perfumers
- Search

---

# 6. New Colour Direction

## Primary Palette

### Warm Vanilla

`#FFF8F1`

Usage:

- primary page background;
- large content surfaces;
- catalogue pages.

### White

`#FFFFFF`

Usage:

- cards;
- search panels;
- elevated surfaces;
- modals.

### Deep Espresso

`#2B1B1D`

Usage:

- primary text;
- footer;
- selected navigation;
- high-contrast components.

### Raspberry Pink

`#E83E72`

Usage:

- primary brand accent;
- primary CTA;
- links;
- selected states;
- hover interactions;
- Personal Fragrance Assistant.

### Coral

`#FF6B6B`

Usage:

- secondary actions;
- highlighting;
- recommendation UI.

### Peach

`#FFB38A`

Usage:

- cards;
- gradients;
- fragrance discovery surfaces.

### Butter Yellow

`#FFD966`

Usage:

- citrus;
- highlights;
- discovery prompts.

### Soft Lilac

`#CDB4DB`

Usage:

- powdery/floral content;
- Personal Fragrance Assistant;
- supporting UI.

### Mint

`#8EDBC5`

Usage:

- fresh/green fragrance content;
- success states;
- discovery cards.

---

# 7. Background Strategy

The existing dark background should be replaced across the majority of the application.

Primary background:

`#FFF8F1`

Alternative section backgrounds:

`#FFFFFF`

`#FFF0F2`

`#FFF3E8`

The dark espresso colour should remain strategically rather than disappearing completely.

Recommended dark surfaces:

- footer;
- selected promotional sections;
- occasional editorial banners;
- high-contrast navigation elements.

This retains continuity with the current design.

---

# 8. Colour Accessibility

Colour must never be the only method used to communicate meaning.

All text/background combinations must meet appropriate accessibility contrast standards.

Pastel accord colours should therefore primarily be used for:

- card backgrounds;
- badges;
- borders;
- decorative indicators.

Text should generally remain dark espresso.

---

# 9. Fragrance Colour System

Colour should become functional.

Each accord should receive a consistent colour family.

| Accord | Colour |
|---|---|
| Floral | `#FF8FAB` |
| Fruity | `#FF5D73` |
| Gourmand | `#D99058` |
| Citrus | `#FFD166` |
| Green | `#70C1A0` |
| Aquatic | `#68C5DB` |
| Woody | `#A8785A` |
| Amber | `#F2A65A` |
| Musky | `#D8C8D8` |
| Powdery | `#C8A2C8` |
| Spicy | `#D95D39` |
| Smoky | `#706A78` |
| Leather | `#8B5E4B` |
| Aromatic | `#84A98C` |
| White Floral | `#F4E7C5` |

These colours should remain consistent across the application.

---

# 10. Homepage Redesign

The homepage should become the primary fragrance discovery entry point.

## Hero

Retain:

# Every perfume, *explained.*

"explained." should use raspberry pink.

Background:

Warm vanilla.

Primary supporting text:

> Look up a fragrance and see what's in it: its notes from first spray to dry-down, its main accords, the house that made it and the perfumer behind it.

---

# 11. Homepage Search

The existing search remains a major homepage action.

Search field should become larger and more prominent.

Example placeholder:

> Try "vanilla", "oud", "Delina" or a perfume house

Primary button:

**Search**

Button colour:

Raspberry.

Hover:

Slightly darker raspberry.

---

# 12. Personal Fragrance Assistant

Add a prominent homepage feature beneath or close to the main search.

## Personal Fragrance Assistant

Suggested presentation:

Large colourful feature card.

Gradient:

Peach → Raspberry → Soft Lilac

Headline:

### Meet Your Personal Fragrance Assistant

Supporting copy:

> Discover fragrances based on what you actually enjoy.

Primary action:

**Find My Perfume**

Hovering over the card should reveal:

- Find My Perfume
- Blind Buy Check
- Layer My Collection
- Build My Scent Profile

On mobile, tapping opens the Personal Fragrance Assistant landing experience.

The feature may initially display a "Coming Soon" state until its functionality is complete.

---

# 13. Latest Releases

The current Latest Releases section should remain but become card-based.

Each fragrance card should support:

- perfume name;
- brand;
- launch year;
- primary accord;
- optional image;
- fragrance family.

Example:

### Angel Fantasm

Mugler · 2024

**Floral**

Cards should have:

- white background;
- subtle border;
- rounded corners;
- hover elevation.

---

# 14. Browse by Accord

The current accord pills should become colourful interactive chips.

Example:

`Floral`

Pink background.

`Fruity`

Coral/raspberry.

`Citrus`

Yellow.

`Green`

Mint.

`Aquatic`

Blue.

Hover behaviour:

- slight elevation;
- stronger colour;
- subtle scale;
- pointer cursor.

Clicking an accord takes the user to fragrances associated with that accord.

---

# 15. Perfumes Page

The existing Perfumes page currently combines:

- filters;
- perfume results;
- pagination.

This functionality should remain.

The redesign should improve separation between filters and results.

---

# 16. Perfume Filters

Filters should appear inside a light card or sidebar.

Background:

White.

Fields:

- Name
- Contains Note
- Accord
- Family
- House
- Concentration
- Release Year
- Sort

Primary button:

**Apply Filters**

Raspberry.

Secondary:

**Clear**

Text link or outlined button.

---

# 17. Perfume Results

Results should have stronger visual separation.

Each result may show:

### Perfume Name

**Brand · Year**

Fragrance family

Accord chips.

Future versions may include bottle imagery.

Desktop:

2–3 columns depending on viewport.

Mobile:

1 column.

---

# 18. Notes Page

The Notes page should move away from one continuous list of similarly styled links.

Notes should remain organised by fragrance family.

Example:

## 🌸 Floral

Light blush card.

- Rose
- Jasmine
- Peony
- Tuberose
- Orange Blossom

## 🍓 Fruity

Light peach card.

- Apple
- Blackberry
- Blackcurrant
- Cherry
- Apricot

## 🍮 Gourmand

Warm vanilla card.

- Almond
- Caramel
- Cacao
- Brown Sugar
- Coffee

Each family receives its associated colour.

---

# 19. Notes Search

Retain the current note search.

Improve prominence.

Placeholder:

> Search notes — e.g. vanilla, rose, orris

Users should be able to quickly jump to the corresponding note.

---

# 20. Note Detail Page

Each note should eventually have its own educational page.

Example:

# Vanilla

**Family:** Gourmand

Description.

### What vanilla smells like

### Where it comes from

### How it behaves in perfume

### Often paired with

### Perfumes containing vanilla

### Similar notes

This integrates with the existing Perfume Dictionary educational strategy.

---

# 21. Accords Page

The existing accord explanations should remain.

Instead of plain text sections, each accord becomes a card.

Example:

### 🌸 Floral

**Rose · Violet · Peony · Jasmine**

> The impression created by prominent floral materials.

Colour:

Pink.

Cards should support clicking through to:

**Explore Floral Perfumes**

---

# 22. Houses Page

The existing Houses page contains a large text-based catalogue of perfume brands.

The new design should improve scanning.

Provide:

### Search Houses

and:

### Browse A–Z

`A B C D E F ...`

Each house card/list item shows:

**Lattafa**

United Arab Emirates

**22 perfumes**

Future optional content:

- logo;
- founding year;
- country;
- short description.

---

# 23. Perfumers Page

Use the same structural approach as Houses.

Support:

- alphabetical browsing;
- search;
- perfume count;
- nationality where available.

Perfumer profile pages may eventually show:

- biography;
- houses worked with;
- notable perfumes;
- fragrance styles;
- associated notes.

---

# 24. Header

The header should become light.

Recommended:

Background:

`#FFF8F1`

Logo:

Deep espresso.

Navigation:

Deep espresso.

Active navigation:

Raspberry.

Search:

White field with rose-beige border.

Sticky behaviour may be introduced on desktop.

---

# 25. Navigation

Desktop:

**The Perfume Dictionary**

`Perfumes | Notes | Accords | Houses | Perfumers | Assistant`

Search icon/field.

Assistant may use raspberry accent to distinguish it.

---

# 26. Hover Behaviour

Hover states should contribute to the new cheerful character.

Use:

- subtle colour changes;
- underline animation;
- small elevation;
- slight card movement;
- accent borders.

Avoid excessive animation.

The experience should remain sophisticated.

---

# 27. Footer

Retain the dark visual identity here.

Background:

`#2B1B1D`

Typography:

Warm cream.

Footer sections:

### The Perfume Dictionary

> Discover the scent. Understand the fragrance. Find what suits you.

### Explore

- Search
- Perfumes
- Notes
- Accords
- Houses
- Perfumers

### Personal

- My Collection
- Scent Profile
- Layering Lab
- Blind Buy Assistant

### About

- Data Sources
- Methodology
- Privacy
- Terms

---

# 28. Preview/Data Disclaimer

The current build displays catalogue-development information prominently.

Production versions should move technical/debug information away from the main consumer experience.

Development information such as:

- API connection state;
- local environment;
- test-data notices;

should appear only in development environments or an admin/debug panel.

Where users need to know that information is incomplete or sample data, use a concise consumer-facing banner.

---

# 29. Responsive Design

All redesigned pages must support:

### Desktop

Large multi-column layouts.

### Tablet

2-column layouts.

### Mobile

Single-column layout.

On mobile:

- filters may collapse;
- navigation becomes menu/drawer;
- Assistant hover becomes tap;
- accord chips wrap;
- cards stack vertically.

---

# 30. Component System

Reusable components should be created rather than styling pages independently.

Required components:

```text
Button
SearchInput
Select
FilterPanel
FragranceCard
HouseCard
PerfumerCard
NoteCard
AccordCard
AccordChip
Badge
SectionHeader
AssistantCard
RecommendationScore
Pagination
Navigation
Footer
Modal
Tooltip
```

---

# 31. Design Tokens

Colours should be implemented as reusable tokens.

Example:

```text
--background-primary
--background-secondary
--surface
--text-primary
--text-secondary

--brand-primary
--brand-secondary

--accent-peach
--accent-yellow
--accent-lilac
--accent-mint

--accord-floral
--accord-fruity
--accord-gourmand
--accord-citrus
--accord-green
--accord-aquatic
--accord-woody
--accord-amber
```

Do not hard-code colours independently throughout components.

---

# 32. Typography

Maintain the current editorial serif identity for:

- H1;
- H2;
- fragrance names;
- house names;
- major editorial statements.

Use a clean sans-serif for:

- body copy;
- filters;
- navigation;
- metadata;
- buttons;
- forms.

This combination preserves sophistication while improving readability.

---

# 33. Card Design

Cards should use:

- white/light background;
- subtle rose-beige border;
- moderate rounded corners;
- generous spacing;
- minimal shadow.

Hover:

- slight elevation;
- accent border;
- smooth transition.

Avoid excessive glassmorphism.

---

# 34. Search Experience

Search should eventually become global.

Users should be able to search:

> Delina

> Lattafa

> Vanilla

> Rose

> Quentin Bisch

Results should identify entity type.

Example:

**Delina Exclusif**  
Perfume

**Parfums de Marly**  
House

**Vanilla**  
Note

**Floral**  
Accord

---

# 35. Empty States

Empty states should be helpful.

Instead of:

> No results.

Use:

### We couldn't find that fragrance.

> Try another spelling, search by house, or explore similar notes.

CTA:

**Browse Perfumes**

---

# 36. Loading States

Use skeleton cards or subtle loaders rather than blank screens.

Loading states should preserve page layout.

---

# 37. Accessibility

Requirements:

- keyboard navigation;
- visible focus states;
- sufficient contrast;
- descriptive labels;
- semantic HTML;
- screen-reader-friendly form controls;
- responsive text;
- reduced-motion support.

Colour must not be the only indicator of accord/family.

---

# 38. Performance

The redesign should not significantly reduce performance.

Requirements:

- lazy-load imagery;
- optimise images;
- minimise unnecessary animations;
- avoid oversized frontend libraries;
- cache catalogue requests where appropriate;
- paginate large result sets.

---

# 39. Relationship With Data Ingestion Platform

The redesigned frontend consumes curated Perfume Dictionary API data.

Architecture:

```text
External Data Sources
        ↓
Data Ingestion Platform
        ↓
Curated Fragrance Database
        ↓
Perfume Dictionary API
        ↓
Website
        ↓
Personal Fragrance Assistant
```

The frontend should not directly depend on external perfume APIs.

---

# 40. Relationship With Personal Fragrance Assistant

The redesigned visual system should prepare the website for:

- My Collection;
- Personal Scent DNA;
- perfume recommendations;
- blind-buy checks;
- collection similarity;
- layering recommendations.

The same accord colour system should be used throughout these features.

Example:

If Floral is pink in the Dictionary, Floral must also be pink in Scent DNA.

This creates a unified product language.

---

# 41. Development Priority

## Phase 1 — Design System

Implement:

- colour tokens;
- typography;
- buttons;
- forms;
- accord colours;
- cards;
- header;
- footer.

---

## Phase 2 — Existing Pages

Redesign:

1. Homepage
2. Perfumes
3. Notes
4. Accords
5. Houses
6. Perfumers

No major backend changes should be required for this phase.

---

## Phase 3 — Discovery Improvements

Add:

- richer fragrance cards;
- improved search;
- A–Z browsing;
- accord navigation;
- note detail pages;
- responsive filters.

---

## Phase 4 — Personalisation

Introduce:

- Personal Fragrance Assistant;
- My Collection;
- Scent DNA;
- Blind Buy Assistant;
- Layering Lab;
- Collection Analysis.

---

# 42. Out of Scope for Current Redesign

The following should not block the visual redesign:

- machine-learning recommendations;
- retailer price comparison;
- authentication marketplace;
- community reviews;
- social-media ingestion;
- fragrance embeddings;
- full mobile application;
- public recommendation API.

These can be delivered independently.

---

# 43. Acceptance Criteria

The redesign is successful when:

1. The site no longer uses a near-black background as the dominant page surface.

2. Warm cream becomes the principal background.

3. Raspberry becomes the primary interactive brand colour.

4. The existing serif editorial identity remains.

5. Accord colours are consistently implemented.

6. Homepage search remains prominent.

7. Personal Fragrance Assistant has a homepage entry point.

8. Perfumes filters remain fully functional.

9. Notes remain grouped by family.

10. Accords remain educational and browsable.

11. Houses remain searchable/browsable.

12. Existing catalogue functionality is not lost.

13. Desktop, tablet and mobile layouts work correctly.

14. Components share one design-token system.

15. Dark espresso remains strategically in the footer and selected high-contrast areas.

---

# 44. Desired User Impression

Before:

> "This looks like a serious perfume database."

After:

> "This is a beautiful place to discover, understand and personalise fragrance."

The website should sit between:

**fragrance encyclopaedia**

and

**personal fragrance discovery platform**

rather than resembling a conventional perfume retailer.

---

# 45. Final Design Direction

## The Perfume Dictionary

**Warm Vanilla + Espresso + Raspberry + Fragrance Colours**

The final visual identity should communicate:

**Knowledge without dullness.**

**Luxury without darkness.**

**Colour without clutter.**

**Personality without losing sophistication.**

The redesign should establish the visual foundation for the next evolution of Perfume Dictionary:

> **Discover the scent. Understand the fragrance. Find what suits you.**