# Batch 1 — check against each house's own page (100 to do)

For each perfume, find it on the house's own website. Confirm the name and concentration, and the notes if the page lists them. Record only what the page shows:

```bash
make catalogue-verify id=M0001 url=https://<the perfume on the house's site> by=<your name>
make catalogue-verify id=M0002 url=https://... by=<your name> fields=name,concentration
```

Only list in `fields` what the page actually shows (name, concentration, notes, release_year, perfumers). If the page contradicts the record (other notes or concentration, or the perfume isn't there), don't verify it: change the row's status to `rejected` in `data/catalogue/manifest.csv`, or tell Claude.

## M0001 — Yves Saint Laurent, Libre (edp)

- Top: Mandarin; Neroli; Lavender
- Heart: Orange Blossom; Jasmine Sambac
- Base: Musk; Vanilla
- Scento record: https://www.scento.com/perfumes/libre-yves-saint-laurent

## M0002 — Viktor&Rolf, Flowerbomb (edp)

- Top: Peony
- Heart: Rose
- Base: Freesia; Vanilla
- Scento record: https://www.scento.com/perfume-database/perfumes/viktor-rolf-flowerbomb

## M0003 — Maison Margiela Fragrances, Replica By the Fireplace (edt)

- Top: Pink Pepper; Orange Blossom; Clove
- Heart: Chestnut; Guaiac Wood; Cade
- Base: Vanilla; Balsam of Peru; Cashmeran
- Scento record: https://www.scento.com/perfume-database/perfumes/maison-margiela-replica-by-the-fireplace

## M0004 — Versace, Dylan Blue (edt)

- Top: Bergamot; Grapefruit; Fig; Aquatic Accord
- Heart: Violet Leaf; Pepper; Papyrus; Ambroxan; Patchouli
- Base: Musk; Tonka Bean; Saffron; Incense
- Scento record: https://www.scento.com/perfume-database/perfumes/versace-dylan-blue

## M0005 — Lancôme, Idôle (edp)

- Top: Bergamot; Pear; Pink Pepper
- Heart: Rose; Jasmine
- Base: Musk; Vanilla; Patchouli; Cedarwood
- Scento record: https://www.scento.com/perfumes/idole-lancome

## M0006 — Yves Saint Laurent, La Nuit de L'Homme (edp)

- Top: Pepper; Anise; Bergamot
- Heart: Lavender; Labdanum
- Base: Vanilla; Patchouli; Vetiver
- Scento record: https://www.scento.com/perfumes/la-nuit-de-lhomme-yves-saint-laurent

## M0007 — Carolina Herrera, 212 VIP (edp)

- Top: Bergamot; Passion fruit
- Heart: Gardenia; Rum
- Base: Benzoin; Musk
- Scento record: https://www.scento.com/perfume-database/perfumes/carolina-herrera-212-vip

## M0008 — Givenchy, Gentleman (edp)

- Top: Pepper; Lavender
- Heart: Iris; Balsam of Peru
- Base: Patchouli; Vanilla
- Scento record: https://www.scento.com/perfume-database/perfumes/givenchy-gentleman

## M0009 — Chloé, Nomade (edp)

- Top: Plum
- Heart: Freesia
- Base: Oakmoss
- Scento record: https://www.scento.com/perfumes/nomade-chloe

## M0010 — Gucci, Bloom (edp)

- Top: Rangoon creeper
- Heart: Tuberose
- Base: Jasmine
- Scento record: https://www.scento.com/perfumes/gucci-bloom-gucci

## M0011 — Burberry, Her (edp)

- Top: Blackcurrant; Blueberry; Raspberry
- Heart: Jasmine; Violet
- Base: White Woods; Musk; Amber
- Scento record: https://www.scento.com/perfumes/burberry-her-burberry

## M0012 — Yves Saint Laurent, Mon Paris (edp)

- Top: Strawberry; Raspberry; Pear; Bergamot; Orange
- Heart: Datura flower; Peony; Orange Blossom; Jasmine Sambac
- Base: Patchouli; Musk; Ambroxan; Cedarwood; Oakmoss; Vanilla
- Scento record: https://www.scento.com/perfumes/mon-paris-yves-saint-laurent

## M0013 — Viktor&Rolf, Bonbon (edp)

- Top: Mandarin
- Heart: Orange Blossom
- Base: Caramel
- Scento record: https://www.scento.com/perfume-database/perfumes/viktor-rolf-bonbon

## M0014 — Givenchy, L'Interdit (edp)

- Top: Orange Blossom
- Heart: Jasmine; Tuberose
- Base: Vetiver; Patchouli
- Scento record: https://www.scento.com/perfumes/linterdit-eau-de-parfum-givenchy

## M0015 — Gucci, Guilty (edp)

- Top: Mandora; Pink Pepper
- Heart: Lilac
- Base: Patchouli
- Scento record: https://www.scento.com/perfumes/gucci-guilty-gucci

## M0016 — Maison Margiela Fragrances, Replica Lazy Sunday Morning (edt)

- Top: Pear; Lily of the Valley; Aldehydes
- Heart: Iris; Rose; Orange Blossom
- Base: Patchouli; Ambrette; Musk
- Scento record: https://www.scento.com/perfume-database/perfumes/maison-margiela-replica-lazy-sunday-morning

## M0017 — Prada, Luna Rossa Ocean (edp)

- Top: Grapefruit
- Heart: Incense
- Base: Vanilla
- Scento record: https://www.scento.com/perfumes/luna-rossa-ocean-prada

## M0018 — Bvlgari, Aqva Pour Homme (edt)

- Top: Mandarin
- Heart: Santolina
- Base: Clary Sage
- Scento record: https://www.scento.com/perfume-database/perfumes/bvlgari-aqva-pour-homme

## M0019 — Hugo Boss, Boss Bottled (edp)

- Top: Apple; Bergamot; Pepper
- Heart: Cinnamon; Nutmeg; Cardamom
- Base: Vetiver; Musk
- Scento record: https://www.scento.com/perfumes/boss-bottled-hugo-boss

## M0020 — Versace, Pour Homme (edt)

- Top: Bergamot; Lemon; Petitgrain; Neroli
- Heart: Geranium; Clary Sage; Hyacinth; Cedarwood
- Base: Amber; Tonka Bean; Musk
- Scento record: https://www.scento.com/perfume-database/perfumes/versace-pour-homme

## M0021 — Dior, Poison (edt)

- Top: Coriander
- Heart: Tuberose
- Base: Opoponax
- Scento record: https://www.scento.com/perfume-database/perfumes/dior-poison

## M0022 — Montblanc, Explorer (edp)

- Top: Bergamot; Pomarose; Sage
- Heart: Vetiver; Leather; Sandalwood
- Base: Patchouli; Ambrofix; Akigalawood
- Scento record: https://www.scento.com/perfumes/explorer-montblanc

## M0023 — Ralph Lauren, Polo Blue (edp)

- Top: Bergamot; Sea Notes; Cardamom
- Heart: Iris; Basil Verbena; Clary Sage
- Base: Vetiver; Wood; Patchouli
- Scento record: https://www.scento.com/perfume-database/perfumes/ralph-lauren-polo-blue

## M0024 — Tom Ford, Neroli Portofino (edp)

- Top: Bergamot; Mandarin; Lemon; Lavender; Myrtle; Rosemary; Bitter orange
- Heart: Orange Blossom; Jasmine; Neroli; Pittosporum
- Base: Amber; Ambrette; Angelica
- Scento record: https://www.scento.com/perfumes/neroli-portofino-tom-ford

## M0025 — Carolina Herrera, CH (edt)

- Top: Bergamot; Grapefruit
- Heart: Rose; Jasmine Sambac
- Base: Patchouli; Praline
- Scento record: https://www.scento.com/perfume-database/perfumes/carolina-herrera-ch

## M0026 — Issey Miyake, L'Eau d'Issey Pour Homme (edt)

- Top: Yuzu
- Heart: Cinnamon; Nutmeg
- Base: Sandalwood
- Scento record: https://www.scento.com/perfumes/leau-dissey-pour-homme-issey-miyake

## M0027 — Kenzo, Kenzo Homme (edp)

- Top: Sea Notes
- Heart: Leather
- Base: Patchouli
- Scento record: https://www.scento.com/perfume-database/perfumes/kenzo-kenzo-homme

## M0028 — Moschino, Toy Boy (edp)

- Top: Bergamot; Pink Pepper; Elemi; Nutmeg; Green pear; Clove
- Heart: Rose; Flax flower; Cashmeran; Magnolia
- Base: Vetiver; Ambermax; Sylkolide
- Scento record: https://www.scento.com/perfumes/toy-boy-moschino

## M0029 — Rabanne, Olympéa (edp)

- Top: Mandarin; Ginger lily; Jasmine
- Heart: Salty vanilla
- Base: Cashmere Wood; Ambergris
- Scento record: https://www.scento.com/perfumes/olympea-parfum-rabanne

## M0030 — Nina Ricci, L'Air du Temps (edp)

- Top: Carnation; Gardenia
- Heart: Rose; Jasmine
- Base: Sandalwood; Iris
- Scento record: https://www.scento.com/perfume-database/perfumes/nina-ricci-lair-du-temps

## M0031 — Kayali, Utopia Vanilla Coco 21 (edp)

- Top: Honeysuckle; Pear blossom; Lemon; Coconut
- Heart: Jasmine; Gardenia; Tuberose; Ambrette
- Base: Sandalwood; Patchouli; Vanilla; Musk
- Scento record: https://www.scento.com/perfume-database/perfumes/kayali-utopia-vanilla-coco-21

## M0032 — Roberto Cavalli, Paradiso (edp)

- Top: Citrus; Mandarin; Bergamot
- Heart: Jasmine
- Base: Pine; Cypress; Laurel Leaf
- Scento record: https://www.scento.com/perfume-database/perfumes/roberto-cavalli-paradiso

## M0033 — Davidoff, Cool Water Woman (edt)

- Top: Pineapple; Lemon; Lily; Lotus; Melon; Blackcurrant; Calone
- Heart: Jasmine; Lily of the Valley; Rose; Water Lily; Hawthorn; Honey; Lotus
- Base: Raspberry; Musk; Sandalwood; Violet; Blackberry; Vetiver; Peach; Vanilla
- Scento record: https://www.scento.com/perfume-database/perfumes/davidoff-cool-water-woman

## M0034 — Guerlain, Shalimar (edp)

- Top: Floral notes; Bergamot
- Heart: Iris; Jasmine; Rose
- Base: Vanilla; Opoponax; Tonka Bean
- Scento record: https://www.scento.com/perfumes/shalimar-eau-de-parfum-guerlain

## M0035 — Creed, Aventus (edp)

- Top: Lemon; Pink Pepper; Apple; Bergamot; Blackcurrant
- Heart: Pineapple; Jasmine; Patchouli
- Base: Birch; Ambroxan; Cedarwood; Oakmoss; Musk
- Scento record: https://www.scento.com/perfumes/aventus-creed

## M0036 — Maison Francis Kurkdjian, Baccarat Rouge 540 (edp)

- Top: Jasmine; Saffron
- Heart: Cedarwood
- Base: Ambergris
- Scento record: https://www.scento.com/perfumes/baccarat-rouge-540-maison-francis-kurkdjian

## M0037 — Byredo, Gypsy Water (edp)

- Top: Bergamot; Juniper; Lemon; Pepper
- Heart: Incense; Iris; Pine Needle
- Base: Amber; Sandalwood; Vanilla
- Scento record: https://www.scento.com/perfumes/gypsy-water-byredo

## M0038 — Parfums de Marly, Layton (edp)

- Top: Apple; Bergamot; Cardamom
- Heart: Lavender; Violet; Geranium
- Base: Patchouli; Vanilla; Guaiac Wood; Praline
- Scento record: https://www.scento.com/perfumes/layton-parfums-de-marly

## M0039 — Kilian Paris, Angels' Share (edp)

- Top: Cognac
- Heart: Oakwood; Cinnamon
- Base: Tonka Bean; Sandalwood; Praline
- Scento record: https://www.scento.com/perfumes/angels-share-by-kilian

## M0040 — Guerlain, Mitsouko (edp)

- Top: Citrus; Jasmine; Bergamot; Rose
- Heart: Lilac; Peach; Jasmine; Ylang-Ylang; Rose
- Base: Spice; Amber; Cinnamon; Vetiver; Oakmoss
- Scento record: https://www.scento.com/perfume-database/perfumes/guerlain-mitsouko

## M0041 — Frédéric Malle, Portrait of a Lady (edp)

- Top: Rose
- Heart: Blackcurrant; Raspberry; Clove
- Base: Patchouli; Sandalwood; Frankincense
- Scento record: https://www.scento.com/perfumes/portrait-of-a-lady-frederic-malle

## M0042 — Creed, Silver Mountain Water (edp)

- Top: Bergamot; Mandarin; Neroli
- Heart: Sea Notes; Tea; Blackcurrant
- Base: Sandalwood; Musk
- Scento record: https://www.scento.com/perfumes/silver-mountain-water-creed

## M0043 — Jo Malone London, English Pear & Freesia (concentration not recorded)

- Top: Pear
- Heart: Freesia
- Base: Patchouli
- Scento record: https://www.scento.com/perfume-database/perfumes/jo-malone-english-pear-and-freesia

## M0044 — Maison Francis Kurkdjian, Aqua Universalis (edt)

- Top: Lemon; Bergamot
- Heart: Floral notes
- Base: Musk
- Scento record: https://www.scento.com/perfume-database/perfumes/mfk-aqua-universalis

## M0045 — Byredo, Bal d'Afrique (edp)

- Top: Buchu; African Marigold; Bergamot; Blackcurrant
- Heart: Cyclamen; Jasmine; Violet
- Base: Tonka Bean; Cedarwood; Musk; Vetiver
- Scento record: https://www.scento.com/perfumes/bal-dafrique-byredo

## M0046 — Parfums de Marly, Delina (edp)

- Top: Bergamot; Lychee; Rhubarb
- Heart: Rose; Nutmeg
- Base: Cashmeran; Musk; Vetiver
- Scento record: https://www.scento.com/perfumes/delina-parfums-de-marly

## M0047 — Kilian Paris, Love, Don't Be Shy (concentration not recorded)

- Top: Neroli
- Heart: Rose; Honeysuckle
- Base: Marshmallow; Labdanum
- Scento record: https://www.scento.com/perfumes/love-dont-be-shy-by-kilian

## M0048 — Amouage, Reflection Man (concentration not recorded)

- Top: Rosemary; Red Pepper; Petitgrain
- Heart: Neroli; Iris; Jasmine; Ylang-Ylang
- Base: Vetiver; Patchouli; Sandalwood; Cedarwood
- Scento record: https://www.scento.com/perfumes/reflection-man-amouage

## M0049 — Frédéric Malle, Musc Ravageur (edp)

- Top: Bergamot; Mandarin; Lavender
- Heart: Amber; Vanilla; Musk
- Base: Sandalwood; Musk
- Scento record: https://www.scento.com/perfumes/musc-ravageur-frederic-malle

## M0050 — Creed, Green Irish Tweed (edp)

- Top: Lemon; Verbena; Mint; Bergamot; Galbanum
- Heart: Lavender; Violet; Geranium
- Base: Sandalwood; Ambroxan; Cedarwood; Oakmoss
- Scento record: https://www.scento.com/perfumes/green-irish-tweed-creed

## M0051 — Jo Malone London, Wood Sage & Sea Salt (concentration not recorded)

- Top: Ambrette
- Heart: Salt
- Base: Sage
- Scento record: https://www.scento.com/perfume-database/perfumes/jo-malone-wood-sage-and-sea-salt

## M0052 — Maison Francis Kurkdjian, Grand Soir (edp)

- Top: Labdanum
- Heart: Benzoin
- Base: Vanilla; Amber
- Scento record: https://www.scento.com/perfumes/grand-soir-maison-francis-kurkdjian

## M0053 — Byredo, Mojave Ghost (edp)

- Top: Ambrette; Naseberry
- Heart: Magnolia; Sandalwood; Violet
- Base: Cedarwood; Musk; Vetiver
- Scento record: https://www.scento.com/perfumes/mojave-ghost-byredo

## M0054 — Parfums de Marly, Pegasus (edp)

- Top: Anise; Bergamot; Almond
- Heart: Cypress; Violet Leaf; Orange Blossom
- Base: Ambroxan; Vanilla; Sandalwood
- Scento record: https://www.scento.com/perfumes/pegasus-by-parfums-de-marly

## M0055 — Montale, Arabians Tonka (edp)

- Top: Bergamot; Saffron
- Heart: Rose; Oud
- Base: Amber; Oakmoss; Tonka Bean; Leather; Brown Sugar; Musk
- Scento record: https://www.scento.com/perfumes/arabians-tonka-montale

## M0056 — Mancera, Cedrat Boise (concentration not recorded)

- Top: Citrus; Blackcurrant; Cold spices
- Heart: Jasmine; Patchouli
- Base: Woody notes; Leather; Oakmoss; Vanilla
- Scento record: https://www.scento.com/perfumes/cedrat-boise-mancera

## M0057 — Kilian Paris, Good Girl Gone Bad (concentration not recorded)

- Top: Orange Blossom; Rose
- Heart: Osmanthus; Tuberose
- Base: Daffodil
- Scento record: https://www.scento.com/perfumes/good-girl-gone-bad-by-kilian

## M0058 — Nishane, Hacivat (extrait)

- Top: Bergamot; Pineapple; Grapefruit
- Heart: Jasmine; Patchouli; Cedarwood
- Base: Clearwood; Oakmoss; Dry timberwood
- Scento record: https://www.scento.com/perfumes/hacivat-nishane

## M0059 — Guerlain, Jicky (edp)

- Top: Bergamot; Lavender; Rosemary
- Heart: Fern
- Base: Wood; Tonka Bean; Vanilla; Opoponax
- Scento record: https://www.scento.com/perfume-database/perfumes/guerlain-jicky

## M0060 — Tiziana Terenzi, Kirke (extrait)

- Top: Passion fruit; Peach; Raspberry; Blackcurrant; Pear; Sand
- Heart: Lily of the Valley
- Base: Heliotrope; Sandalwood; Vanilla; Patchouli; Musk
- Scento record: https://www.scento.com/perfumes/kirke-tiziana-terenzi

## M0061 — Lattafa, Khamrah (concentration not recorded)

- Top: Cinnamon; Nutmeg; Bergamot
- Heart: Dates; Praline; Tuberose; Mahonial
- Base: Vanilla; Tonka Bean; Amberwood; Myrrh; Benzoin; Akigalawood
- Scento record: https://www.scento.com/perfumes/khamrah-lattafa

## M0062 — Armaf, Club de Nuit Intense Man (edp)

- Top: Apple; Bergamot; Blackcurrant; Pineapple; Lemon
- Heart: Rose; Birch; Jasmine
- Base: Musk; Ambergris; Patchouli; Vanilla
- Scento record: https://www.scento.com/perfumes/club-de-nuit-intense-man-armaf

## M0063 — Afnan, 9 PM Night Out (concentration not recorded)

- Top: Dragon fruit; Bergamot; Cognac; Lavender; Apple
- Heart: Cardamom; Mahonial; Suede; Toffee; Cedarwood
- Base: Tonka Bean; Akigalawood; Ambrofix; Patchouli
- Scento record: https://www.scento.com/perfume-database/perfumes/afnan-9pm

## M0064 — Lattafa, Yara (concentration not recorded)

- Top: Orchid; Heliotrope; Mandarin
- Heart: Gourmand accord; Tropical fruits
- Base: Vanilla; Musk; Sandalwood
- Scento record: https://www.scento.com/perfumes/yara-lattafa

## M0065 — Lattafa, Asad (concentration not recorded)

- Top: Pepper; Tobacco; Pineapple
- Heart: Patchouli; Coffee; Iris
- Base: Vanilla; Amber; Dry Wood; Benzoin; Labdanum
- Scento record: https://www.scento.com/perfumes/asad-lattafa

## M0066 — Armaf, Club de Nuit Milestone (edp)

- Top: Bergamot; Red fruits; Sea Notes
- Heart: Violet; Sandalwood; White Woods
- Base: Vetiver; Musk; Ambroxan
- Scento record: https://www.scento.com/perfumes/club-de-nuit-milestone-armaf

## M0067 — Afnan, 9 PM Elixir (edp)

- Top: Nutmeg; Elemi; Cardamom
- Heart: Pimento; Lavandin; Leather
- Base: Labdanum; Labdanum; Patchouli; Vanilla
- Scento record: https://www.scento.com/perfume-database/perfumes/afnan-9pm-elixir

## M0068 — Lattafa, Fakhar Black (edp)

- Top: Apple; Bergamot; Ginger
- Heart: Lavender; Sage; Juniper; Geranium
- Base: Tonka Bean; Cedarwood; Amberwood; Vetiver
- Scento record: https://www.scento.com/perfumes/fakhar-black-lattafa

## M0069 — Armaf, Club de Nuit Iconic (extrait)

- Top: Grapefruit; Lemon; Mint; Pink Pepper; Coriander
- Heart: Ginger; Melon; Nutmeg; Jasmine
- Base: Sandalwood; Cedarwood; Incense; Amber; Patchouli; Labdanum
- Scento record: https://www.scento.com/perfume-database/perfumes/armaf-club-de-nuit-iconic

## M0070 — Afnan, Supremacy Not Only Intense (concentration not recorded)

- Top: Bergamot; Apple; Blackcurrant
- Heart: Lavender; Patchouli; Oakmoss
- Base: Saffron; Musk; Ambergris
- Scento record: https://www.scento.com/perfumes/supremacy-not-only-intense-afnan

## M0071 — Lattafa, Fakhar Rose (edp)

- Top: Fruit; Pomegranate; Lily; Aldehydes
- Heart: Tuberose; Gardenia; Jasmine; Ylang-Ylang; Honeysuckle; Peony; Rose
- Base: Vanilla; Ambroxan; Musk; Sandalwood
- Scento record: https://www.scento.com/perfumes/fakhar-rose-lattafa

## M0072 — Armaf, Club de Nuit Precieux (concentration not recorded)

- Top: Bergamot; Lemon; Pink Pepper; Pepper; Pineapple; Pear; Caramel
- Heart: Anise; Lily of the Valley; Jasmine; Oakmoss; White Woods
- Base: Amber; Cedarwood; Leather; Patchouli; Musk; Vanilla; Ambroxan
- Scento record: https://www.scento.com/perfume-database/perfumes/armaf-club-de-nuit-precieux

## M0073 — Afnan, Supremacy Silver (concentration not recorded)

- Top: Apple; Bergamot; Oakmoss
- Heart: Pineapple; Patchouli; Jasmine
- Base: Musk; Ambergris; Birch
- Scento record: https://www.scento.com/perfume-database/perfumes/afnan-supremacy-silver

## M0074 — Lattafa, Khamrah Qahwa (concentration not recorded)

- Top: Cinnamon; Cardamom; Ginger
- Heart: Praline; Candied fruits; White Flowers
- Base: Vanilla; Coffee; Tonka Bean; Benzoin; Musk
- Scento record: https://www.scento.com/perfumes/khamrah-qahwa-lattafa

## M0075 — Armaf, Odyssey Mega (edp)

- Top: Ginger; Bergamot; Orange; Lemon; Mint
- Heart: Pineapple; Sage; Juniper; Geranium
- Base: Musk; Cedarwood; Vetiver; Tonka Bean
- Scento record: https://www.scento.com/perfume-database/perfumes/armaf-odyssey-mega

## M0076 — Afnan, Supremacy Incense (concentration not recorded)

- Top: Bergamot; Oregano; Pepper
- Heart: Amber; Labdanum; Opoponax
- Base: Leather; Sandalwood; Patchouli; Oud
- Scento record: https://www.scento.com/perfume-database/perfumes/afnan-supremacy-incense

## M0077 — Armaf, Odyssey Aoud (edp)

- Top: Nutmeg; Lavender; Saffron
- Heart: Oud; Woody notes
- Base: Ambroxan; Musk; Patchouli
- Scento record: https://www.scento.com/perfume-database/perfumes/armaf-odyssey-aoud

## M0078 — Afnan, Turathi Blue (edp)

- Top: Bergamot; Mandarin
- Heart: Amber; Woody notes
- Base: Musk; Patchouli; Spicy notes
- Scento record: https://www.scento.com/perfumes/turathi-blue-afnan

## M0079 — Rasasi, Hawas for Him (edp)

- Top: Bergamot; Apple; Lemon; Cinnamon
- Heart: Orange Blossom; Cardamom; Plum
- Base: Patchouli; Ambergris; Driftwood; Musk
- Scento record: https://www.scento.com/perfume-database/perfumes/rasasi-hawas-for-him

## M0080 — Swiss Arabian, Shaghaf Oud (concentration not recorded)

- Top: Saffron; Oud
- Heart: Rose; Praline; Oud
- Base: Oud; Vanilla
- Scento record: https://www.scento.com/perfume-database/perfumes/swiss-arabian-shaghaf-oud

## M0081 — Al Haramain, Amber Oud Gold Edition (edp)

- Top: Bergamot; Green leaves
- Heart: Melon; Pineapple; Gourmand accord; Amber
- Base: Woody notes; Vanilla; Musk
- Scento record: https://www.scento.com/perfumes/amber-oud-gold-edition-al-haramain

## M0082 — Orientica, Amber Rouge (edp)

- Top: Jasmine; Orange
- Heart: Saffron; Praline
- Base: Algae; Amber; Oakmoss
- Scento record: https://www.scento.com/perfume-database/perfumes/orientica-amber-rouge

## M0083 — Rasasi, Hawas Ice (edp)

- Top: Apple; Lemon; Bergamot; Anise
- Heart: Plum; Orange Blossom; Cardamom
- Base: Oakmoss; Amber; Musk; Driftwood
- Scento record: https://www.scento.com/perfume-database/perfumes/rasasi-hawas-ice

## M0084 — Ajmal, Evoke (edp)

- Top: Bergamot; Pink Pepper
- Heart: Rose; Jasmine; Iris
- Base: Oakmoss; Patchouli; Vanilla
- Scento record: https://www.scento.com/perfume-database/perfumes/ajmal-evoke

## M0085 — Swiss Arabian, Layali (concentration not recorded)

- Top: Blackcurrant; Orange Blossom; Plum
- Heart: Ylang-Ylang; Rose; Jasmine
- Base: Oud; Amber
- Scento record: https://www.scento.com/perfume-database/perfumes/swiss-arabian-layali

## M0086 — Arabian Oud, Madawi (edp)

- Top: Pineapple
- Heart: Orange Blossom
- Base: Patchouli
- Scento record: https://www.scento.com/perfume-database/perfumes/arabian-oud-madawi

## M0087 — Rasasi, La Yuqawam (edp)

- Top: Thyme; Saffron; Raspberry
- Heart: Artemisia; Jasmine; Frankincense
- Base: Leather; Suede; Woody notes; Amber
- Scento record: https://www.scento.com/perfume-database/perfumes/rasasi-la-yuqawam

## M0088 — Lacoste, L.12.12 Rouge (edt)

- Top: Mandarin; Mango; Tea
- Heart: Ginger; Cardamom; Pepper
- Base: Benzoin; Woody notes
- Scento record: https://www.scento.com/perfume-database/perfumes/lacoste-l-12-12-rouge

## M0089 — Tommy Hilfiger, Tommy Girl (edt)

- Top: Blackcurrant; Mandarin; Apple Blossom
- Heart: Honeysuckle; Lily; Violet; Mint; Grapefruit; Lemon; Rose
- Base: Magnolia; Leather; Sandalwood; Jasmine; Cedarwood
- Scento record: https://www.scento.com/perfume-database/perfumes/tommy-hilfiger-tommy-girl

## M0090 — Lacoste, Touch of Pink (edt)

- Top: Blood Orange; Cardamom
- Heart: Jasmine; Violet Leaf
- Base: Sandalwood; Musk
- Scento record: https://www.scento.com/perfume-database/perfumes/lacoste-touch-of-pink

## M0091 — Kenneth Cole, Black (edt)

- Top: Basil; Mandarin; Mint; Ginger
- Heart: Cedarwood; Violet; Lotus; Nutmeg
- Base: Ambergris; Wood; Frankincense; Leather; Musk
- Scento record: https://www.scento.com/perfume-database/perfumes/kenneth-cole-black

## M0092 — Ariana Grande, Cloud (concentration not recorded)

- Top: Lavender; Pear; Bergamot
- Heart: Coconut; Praline; Vanilla
- Base: Cashmere Wood
- Scento record: https://www.scento.com/perfumes/cloud-ariana-grande

## M0093 — Nautica, Voyage (edt)

- Top: Apple; Green leaves
- Heart: Lotus; Mimosa
- Base: Amber; Cedarwood; Oakmoss; Musk
- Scento record: https://www.scento.com/perfume-database/perfumes/nautica-voyage

## M0094 — Sol de Janeiro, Cheirosa 62 (edp)

- Top: Pistachio; Almond
- Heart: Heliotrope; Jasmine
- Base: Vanilla; Caramel; Sandalwood
- Scento record: https://www.scento.com/perfume-database/perfumes/sol-de-janeiro-cheirosa-62

## M0095 — Kenneth Cole, Reaction (edt)

- Top: Lime; Melon; Apple
- Heart: Lily of the Valley; Melon
- Base: Musk; Patchouli; Sandalwood
- Scento record: https://www.scento.com/perfume-database/perfumes/kenneth-cole-reaction

## M0096 — Ariana Grande, Sweet Like Candy (concentration not recorded)

- Top: Blackberry; Bergamot; Pear
- Heart: Jasmine Sambac; Frangipani; Honeysuckle
- Base: Blackcurrant; Marshmallow; Cashmere Wood; Vanilla
- Scento record: https://www.scento.com/perfumes/sweet-like-candy-ariana-grande

## M0097 — Ariana Grande, R.E.M. (concentration not recorded)

- Top: Quince; Fig; Caramel; Marshmallow
- Heart: Pear blossom; Lavender
- Base: Tonka Bean; Musk; Sandalwood
- Scento record: https://www.scento.com/perfume-database/perfumes/ariana-grande-r-e-m

## M0098 — Guess, Bella Vita (edp)

- Top: Blackcurrant; Cherry; Lemon
- Heart: Jasmine; Tuberose; Vanilla
- Base: Musk; Praline; Tonka Bean; Amberwood
- Scento record: https://www.scento.com/perfume-database/perfumes/guess-bella-vita

## M0099 — Hollister, Festival Nite (edp)

- Top: Coconut; Freesia; Mandarin
- Heart: Blackcurrant; Apple Blossom; Orchid
- Base: Vanilla; Marshmallow; Amber
- Scento record: https://www.scento.com/perfume-database/perfumes/hollister-festival-nite

## M0100 — Abercrombie & Fitch, Fierce Cologne (edc)

- Top: Lemon; Fir Balsam; Cardamom; Petitgrain; Orange
- Heart: Jasmine; Lily of the Valley; Rosemary; Rose
- Base: Rosewood; Oakmoss; Musk; Vetiver
- Scento record: https://www.scento.com/perfume-database/perfumes/abercrombie-and-fitch-fierce-cologne
