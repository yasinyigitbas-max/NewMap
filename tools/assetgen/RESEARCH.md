# assetgen research: what is on these buildings (2 Dec 2026)

Yasin, 2 Dec 2026: "we are running blind at this. Firstly make a research on what's on these kinds of buildings, how are
their textures and facades, what decorations they might have on the facades, then update the tool with the research.
Textures are rough and geometry is lacking ... fix the details by adding them with textures." And: "make a detailed
texture maker if need be to dress the models. Also add a function into the tool to make lively signs, billboards,
neons, statues."

This file is the brief the generator follows. Each finding is tied to what the tool does about it: **T** = a texture the
texture maker paints, **G** = geometry the builders make, **R** = a rule (where a thing goes, how big it is).
Sources are listed at the end.

## 0. Why the San Diego batch reads as plain boxes (the audit)
- Most models use 10-30 % of their quarter budget (a 625-tri shop spent 70). The budget is not the limit; the vocabulary is.
- Industrial walls used `W_siding` (horizontal house lap siding). Metal buildings are **vertical ribbed panel**, tilt-ups are
  **painted concrete with reveals**; neither exists in the atlas.
- Curtain and grid glass is the flat swatch `S_glass`: no mullions, no reflection, no floors, so it reads black.
- Roofs are one flat grey (`R_flat`) with one or two AC boxes. Real low roofs carry rows of rooftop units, skylights,
  hatches, vents and membrane seams, and that is what you see from a hill or a tower.
- No wall-mounted life: no wall packs, meters, panels, downspouts on box buildings, door canopies, dock gear, signs on
  poles, murals or grilles.
- The textures are halved from the 2048 kit page; the concrete reads blotchy green-grey, and nothing carries grime where
  water runs.

## 1. Material and texture findings (T)
| Material | What it looks like | Where | Texture plan |
|---|---|---|---|
| Stucco, sand / float finish | the most common finish on public and commercial buildings; lace-and-skip on most houses and strips; smooth on Spanish / Mission work (hard to patch, shows repairs) | strips, shops, apartments, civic, Spanish | `W_stucco_sand`: fine even grain, faint patch blotches, rain streaks under ledges |
| Tilt-up concrete | painted panels ~7-9 m wide; **reveals** (recessed grooves) as horizontal bands every ~3.6 m and as fake mullion grids; alternating paint colours and accent bands; parapet height varies; steel or ACM entry canopies; docks on the rear | warehouses, office parks, cold storage, data centres, gyms | `W_tiltup`: panel joints every 8 m, a reveal band, faint form marks, paint, light grime at the base. Accent bands come from geometry plus a tint |
| Ribbed metal panel (PBR profile) | vertical ribs ~0.3 m apart, a different-coloured **wainscot** at the bottom, ridge vents, gutters and downspouts, roll-up doors under small canopies, louvre vents | metal buildings, hangars, shipyards, recycling, fish market | `W_metal_rib`: ribs with highlight and shadow lines, faint rust bleed at the base and fasteners |
| Insulated metal panel | flat vertical flutes, tight joints, very clean, white or light grey | cold storage, data centres | `W_imp`: wide flat panels, 1 m joints, light fluting |
| Split-face CMU block | 0.4 × 0.2 m units, rough faces, running bond | auto repair, liquor stores, schools, jails, back walls of strips | `W_cmu` |
| Brick | running bond with a **soldier course** at lintels and the cornice; corbelled brick cornice; light / blond brick on 1920s commercial | SRO hotels, 1920s main street, the brewery, colleges | existing `W_brick` kept, plus `S_brick_dark` for the soldier course and corbel bands |
| Fibre-cement panel | a grid of panels with reveals; **colour blocking** on bump-outs (accents segment the facade); mixed with metal panel to save cost | 5-over-1 apartments, student housing, modern offices | `W_panel`: 1.2 × 2.4 m grid, flat paint; colour comes from the tint |
| Curtain wall glass | mullions 1.5 m apart, spandrel band at each slab, sky reflection with a gradient, some panes darker or blind | towers, office parks, dealerships | `W_curtain`: mullion grid, a spandrel at the floor line, a sky gradient, pane-to-pane tone shifts; emissive: random lit panes |
| Ribbon / strip window | dark tinted or reflective glass band between precast spandrels (1980s office park) | office park, county admin, clinics | `W_ribbon_glass`: a continuous tinted band with thin mullions every 1.5 m |
| Precast spandrel | smooth light concrete, sandblasted, crisp joints | parking garages, offices, jails | `W_precast` |
| Membrane roof (TPO / built-up) | white or grey sheets with seams every ~3 m, ponding marks, walk pads to units | every low flat roof | `R_membrane` |
| Standing-seam metal roof | ribs every 0.5 m | metal sheds, the Googie / drive-thru roofs | existing `R_metal` |
| Perforated metal / breeze block | screen walls over garage decks, stairs and plant; mid-century breeze block | parking garages, data centres, mid-century offices | `O_perf` and `O_breeze` cards |

**Weathering (T).** Dirt follows the water: rain carries evenly laid dirt down the wall and leaves it in streaks under
sills, ledges, scuppers and the ends of parapet caps. Shaded, porous and wet masonry darkens. Efflorescence is a white
powdery bloom on masonry. Rust stains show under metal fixings. In a texture this means a downward-streak mask, a darker
band at the base (splash), an AO-driven grime in corners (already in the vertex AO) and edge wear on raised parts.

**Albedo sanity (T).** Asphalt is about 0.05-0.15. Concrete is up to about 0.35 when new and darker when soiled. Brick is
about 0.2-0.4 and plaster about 0.4-0.45 (sRGB). The texture maker keeps base colours inside these ranges and leaves
the paint colour to the tint.

**Game technique.** Trim sheets: one page holds tiling materials plus trims and decals, and many meshes share it. Decals
put dirt under windows and balconies. This is how the kit already works: one atlas, tile strips and cards.

## 2. Facade findings per building family (G, R)
### Strip mall, mini-mall, pad shops, drive-thru, donut, taco, liquor
- **Sign band** over the storefronts, with **channel letters** on a **raceway** (letters 0.2-0.7 m on a 0.2 m raceway) or
  a lit **cabinet** sign. **G**: sign band fascia and raceway box; letters as a sign card.
- **Parapet with an EIFS cornice** (a foam cornice imitating cast stone); a **tower element** at the corner or anchor,
  often hip-roofed with tile, used as a landmark where sign rules are strict. **G**: cornice band (front, underside); a
  raised parapet piece; a tower with a hip or pyramid cap.
- **Canopy / arcade** over the walk: columns and a fascia, or a flat metal canopy. **G**.
- Storefront: aluminium frame, a **transom** above and a **kick plate / bulkhead** below. **T**: `O_storefront_t`.
- Vernacular San Diego: **hand-painted window signs** in bubble letters, **murals** on side walls (liquor stores, taco
  shops), **security bars** and **roll-down grilles**. **T**: `O_grille` (a roll-down grille, half down), `O_bars`
  window, mural cards; **G**: mural on the blank side wall.
- Googie and novelty (drive-ins, donut shops): angled or boomerang rooflines, big neon signs to catch a moving car,
  arrows, stars, giant objects on the roof (the giant donut). **G**: `sign` module: a rooftop novelty, an arrow pylon.
- **Pylon sign** (tall single pole, read from the road) and **monument sign** (low masonry base). **G**: `sign` module.

### 1920s brick commercial, SRO hotel, main street
- Two-part block: a storefront with a recessed entry, display windows, transoms and kick plates; a **storefront
  cornice (entablature)** carrying the sign; an upper facade of punched windows with **sills and lintels**; a corbelled
  brick or sheet-metal **roofline cornice**. Light or blond brick with decorative brick at the parapet.
- **Fire escapes**: landings at each floor, waist-high railings, ladders between landings, a **drop ladder** from the
  lowest landing, a gooseneck to the roof. **G**: `fire_escape` on a side.
- **Painted wall signs** (ghost signs) on the party walls. **G**: a sign card on a blank wall.
- Blade signs (perpendicular to the street), neon. **G**: `sign` module.

### Tilt-up warehouse, cold storage, data centre, office-park flex
- Reveals (texture), accent paint bands and a parapet that varies in height (raised over the entry). **G**: a parapet
  step and a raised entry bay.
- **Entry canopy** of steel or ACM, framing the door as a portal. **G**.
- **Dock doors on the rear**, often along the full length; the dock wall is concrete where trucks back up. **G**: a dock
  door card with its **seal / shelter** box and **bumpers**, a dock-high door (1.2 m) with a concrete apron.
- Data centres: **generator yard** and plant behind **louvre / acoustic screen walls**; plant screened by parapets.
  **G**: a louvre band, a screen-wall box, rows of rooftop units.
- Cold storage: **insulated metal panel**, clean and white, precast where trucks back up. **T** `W_imp`.

### Metal building (PEMB): sheds, shipyard halls, recycling, fish market, hangars
- Ribbed panels, coloured **wainscot**, **gutters and downspouts** (most buyers add them), **ridge vents**, **louvre
  vents**, **walk doors**, **roll-up doors with canopy hoods**. **G**: all of these.
- Hangars: **bi-fold** (folds up, mounted outside, up to about 27 m wide) or **sliding** doors on floor rails with door
  pockets at the sides. **G**: a hangar door with panel lines, rails, and the pocket boxes.

### Mid-century and 1980s office, clinic, county admin
- Mid-century: **sunscreens / brise-soleil** (aluminium tracery, fins), spandrel panels, mullions, breeze block.
  **G**: fins or louvres over the glass.
- 1980s office park: **reflective glass ribbon windows** between precast spandrels. **T**: `W_ribbon_glass`; **G**: the
  ribbon card already there, with sills.

### 5-over-1 apartments, student housing, senior living
- Bump-outs, recesses and balconies segment the long facade and define the units; **colour blocking** with fibre-cement
  accents; asymmetry in height, overhangs and window placement; varied parapet heights; the podium retail has a canopy.
  **G**: bays that step out 0.6 m with an accent panel; parapet steps; integrated balconies.

### Parking structures
- Precast **spandrels** (finished both faces), **stair towers** (often glass) and an **elevator tower** (masonry),
  **perforated metal screens**, open decks. **G**: a stair tower with glass, an elevator core, screen panels, a ramp
  reading as a sloped spandrel.

### Civic, school, church
- California schools: one-storey **finger plan** joined by a **covered walkway spine** (flat-roofed outdoor corridor);
  **portables** added to campuses, many permanent. **G**: covered walkway (posts and a flat roof); portables on blocks,
  with a ramp.
- Mission Revival church: smooth white stucco, red tile, a **bell gable (espadaña)** with arched bell openings, or a
  bell tower; **buttresses** on the side walls; a **quatrefoil** window; tall narrow windows; arcades; shaped parapets;
  tile **visor roofs** cantilevered off walls. **G**: espadaña on the gable, buttresses, a quatrefoil card.
- Dealerships: an **entrance portal** clad in ACM in the brand colour (the focal point); a big glass showroom; a
  **service drive** with an enclosed drive-through. **G**: a portal frame box over the entry, a service-drive canopy.

## 3. Signs, billboards, neon, statues (the new `ag_signs` module)
| Thing | Real-world facts | Generator |
|---|---|---|
| Billboard, bulletin | 14 × 48 ft (4.3 × 14.6 m, about 1:3.4); usually on a **monopole** (tubular steel, a concrete footing); a **catwalk** under the face; **stringers** behind; lit from below; often a **V** of two faces | `billboard(kind=bulletin\|poster, legs=mono\|v)`: pole, head frame, face card(s), catwalk with rail, light arms |
| Billboard, poster | 12 × 24-25 ft (3.7 × 7.5 m) | as above, smaller, often on 2 steel legs |
| Pylon sign | tall single pole, read from the road; stacked tenant cabinets | `pylon(h, cabinets)` |
| Monument sign | low masonry or aluminium cabinet base | `monument(w, h)` |
| Channel letters | separate 3-D letters on a raceway on the sign band | `channel(text card, raceway)` on a facade |
| Blade sign | projecting, its face perpendicular to the street | `blade(side, at, z)` |
| Neon | tubes 8-15 mm, in shapes of stars, flames, arrows and palm trees; reds and oranges from neon gas, blues from argon with mercury, other colours from coated glass; skeleton letters on a steel frame; motel signs with **arrows, boomerangs, trapezoids** read from a car | `neon(shape=arrow\|star\|script\|border, colour)`: emissive tube strips (emissive map), a backing cabinet or skeleton frame; `motel_sign`: pole, trapezoid cabinet, arrow, starburst |
| Rooftop novelty | a giant object on the roof (the 10 m donut) | `rooftop(kind=donut\|...)`: a low-poly torus or prism on posts |
| Statue | a bronze figure on a pedestal (plinth); the plinth sets the eye line; whole height 2-3 × shorter than the main viewing distance | `statue(pose, h, plinth)`: a low-poly human or abstract figure in bronze, a stepped stone plinth with a plaque card |
| Mural | painted side walls of liquor stores and taco shops | `mural(side)`: a card on a blank wall |

Neon and lit faces need light at night: the texture maker paints their glow into the emissive page.

## 4. What the tool gets from this (the build list)
1. **Texture maker** (`ag_texmaker.py`). It paints new tile materials (§1), detail cards (dock door, grille, bars,
   storefront with transom, wall pack, electrical panel, louvre band, breeze block, perforated screen, quatrefoil,
   hangar door, murals, billboard faces, neon shapes, statue bronze) and their normals, roughness and emissive, all
   procedural and deterministic. Weathering is built in: rain streaks, base splash, rust bleed. It packs everything
   into a quarter-set page that extends the city page, with its own layout file, and stays inside the quarter memory
   budget.
2. **Detail vocabulary in the builders** (§2), every piece a feature with a priority so the fitter still holds the
   cap: cornices, sign bands, raceways, tower elements, canopies, piers and reveals, sills and lintels, wainscot, door
   hoods, docks, downspouts, wall packs, meters, rooftop plant, skylights, hatches, ridge vents, fire escapes, bays
   and accent panels, stair towers, screens, espadañas, buttresses, covered walkways.
3. **`ag_signs`** (§3): billboards, pylons, monuments, blades, channel letters, neon, motel signs, rooftop novelties,
   statues and murals, as their own models or attached to a building.
4. Re-dress the San Diego catalog with the new materials and details. Then render, check, and compare with today's.

## Sources
- Tilt-up: [tilt-up.org project 6773](https://tilt-up.org/projects/profile/?id=6773), [6698](https://tilt-up.org/projects/profile/?id=6698), [6866](https://tilt-up.org/projects/profile/?id=6866), [6406](https://tilt-up.org/projects/profile/?id=6406), [forconstructionpros: freestanding tilt-up panels](https://www.forconstructionpros.com/concrete/article/11442365/warehouse-uses-freestanding-tiltup-concrete-panels-in-nontraditional-ways)
- Strip / storefront: [WA DAHP Anatomy of Main Street](https://dahp.wa.gov/sites/default/files/Anatomy_of_MainStreet.pdf), [TN storefront treatments](https://www.tn.gov/content/dam/tn/historicalcommission/tax-credit/historic-development-grant/thc_hdgp_treatments-storefronts.pdf), [Inside Self-Storage: towers and accents](https://www.insideselfstorage.com/building-materials-components/drawing-the-customer-s-eye-with-superior-self-storage-design-building-materials-and-accents), [Lake Park design guidelines](https://www.zoneomics.com/code/lake-park-FL/chapter_12), [NPS Preservation Brief 11: storefronts](https://www.nps.gov/orgs/1739/upload/preservation-brief-11-storefronts.pdf), [History Colorado: early 20th-century commercial](https://historycolorado.org/node/3675), [Wisconsin: storefront designs](https://wisconsinhistory.org/Records/Article/CS4165)
- Spanish / Mission: [Santa Barbara Spanish Colonial Revival guidelines](https://santabarbaraca.gov/sites/default/files/documents/Services/Historic%20Resources%20Design%20Guidelines/Historic_Design_Guidelines_Spanish%20Colonial%20Revival.pdf), [Santa Barbara Mission Revival guidelines](https://santabarbaraca.gov/sites/default/files/documents/Services/Historic%20Resources%20Design%20Guidelines/Historic_Design_Guidelines_Mission%20Revival.pdf), [NPS Mission Revival](https://www.nps.gov/articles/mission-revival-architecture.htm), [Architecture of the California missions](https://en.Wikipedia.com/wiki/Architecture_of_the_California_Missions), [noehill Spanish Revival](https://noehill.com/architects/style_spanish_colonial_revival.aspx), [PCAD La Valencia](https://pcad.lib.washington.edu/building/17988)
- Metal buildings: [Gensteel components](https://gensteel.com/building-faqs/building-customizations/components), [RHINO exterior options](https://www.rhinobldg.com/steel-building-exterior-options), [Allied accessories](https://www.alliedbuildings.com/?p=28261), [Metl-Span cold storage](https://metlspan.com/q8t6), [NAIOP: IMPs for cold storage](https://naiop.org/research-and-publications/magazine/2023/fall-2023/development-ownership/the-benefits-of-insulated-metal-panels-for-cold-storage-facilities), [Construction Specifier: IMP tips](https://www.constructionspecifier.com/tips-for-employing-insulated-metal-panels/3/)
- Hangars: [mototok hangar doors](https://www.mototok.com/blog/guide-to-airplane-hangar-doors), [AviationPros bi-fold doors](https://www.aviationpros.com/airports/buildings-maintenance/hangar-hangar-doors/article/53063591/how-to-switch-to-bi-fold-hangar-doors)
- Data centres: [C/S Group data centres](https://www.c-sgroup.com/market-data-centers), [PWC data-centre design standards](https://www.pwcgov.org/assets/2022-06/PWC_Data%20Center%20Overlay%20District%20Design%20Standards_6.09.22.pdf)
- Apartments: [Pro Builder multifamily exteriors](https://www.probuilder.com/design/house-styles/multifamily/article/55226329/whats-trending-for-multifamily-exteriors), [Allura apartment exteriors](https://allurausa.com/blog/apartment-exterior), [Architect: mid-rise facades](https://www.architectmagazine.com/design/buildings/striking-facades-transform-low-and-mid-rise-apartments-into-urban-showpieces/), [Milwaukee multifamily guidelines](https://city.milwaukee.gov/Designguidelines/UrbanDesignResources/UrbanDesignBuildingDevelopmentTypes/Multi-Family-Residential.htm)
- Parking: [PCI Ascent: precast parking](https://www.pci.org/PCI_Docs/Publications/Ascent%20Magazine/2013/Winter/Precast's%20Aesthetic%20Versatility%20Allows%20Parking%20Structures%20to%20Evolve.pdf), [Broadcom garage](https://centria.com/design_gallery/broadcom-parking-garage/), [Zahner Standard Parking](https://azahner.com/works/standard-parking-garage)
- Offices: [SOHO: 1964 Lewis medical tower](https://sohosandiego.org/enews/0321washingtonstreet550.htm), [PCAD office buildings](https://pcad.lib.washington.edu/building/7066)
- Schools: [LA Conservancy LAUSD historic context](https://www.laconservancy.org/wp-content/uploads/2022/11/Los-Angeles-Unified-School-District-Historic-Context-1870-1969.pdf), [FEMA 424 ch. 1](https://www.fema.gov/pdf/plan/prevent/rms/424/fema424_ch1.pdf), [Getty: Corona Avenue school](https://getty.edu/news/fresh-air-and-outdoor-learning-at-corona-avenue-school)
- Dealerships: [Park Place Lexus](https://designandbuildwithmetal.com/featured-projects/park-place-lexus), [Clark Knapp Honda](https://designandbuildwithmetal.com/featured-projects/clark-knapp-honda), [LaFontaine Buick GMC](https://designandbuildwithmetal.com/featured-projects/lafontaine-buick-pontiac-gmc-cadillac)
- Fire escapes: [NYC LPC fire escapes](https://www.nyc.gov/assets/lpc/downloads/pdf/LPCPermitGuidebook_Chapter13_FireEscapes.pdf), [Fire Engineering: fire escape basics](https://www.fireengineering.com/fire-prevention-protection/the-basics-of-fire-escapes/), [NPS ITS 43](https://www.nps.gov/orgs/1739/upload/its-43-fire-escapes-to-balconies.pdf)
- Vernacular: [Hyperallergic: hand-painted signs and murals of Latinx LA](https://hyperallergic.com/657312/the-hand-painted-signs-and-murals-of-latinx-la/), [LA Taco: Eddie's Jr. Liquor Mart](https://lataco.com/eddies-jr-liquor-mart-long-beach), [San Diego Magazine: Chula Vista food](https://sandiegomagazine.com/features/evolution-of-chula-vistas-food-scene/)
- Googie / novelty: [Googie architecture](https://Www.Wikipedia.org/wiki/Googie), [Randy's Donuts](https://Www.wikipedia.org/wiki/Randy%27s_Donuts), [LA Conservancy: Donut Hole](https://www.laconservancy.org/locations/donut-hole)
- Neon: [Times of San Diego: neon pools and motels](https://timesofsandiego.com/arts/2026/09/25/neon-pools-and-san-diegos-motel-boom/), [dsoderblog: The Boulevard](https://dsoderblog.com/category/the-boulevard/page/2), [NEH: Siren glow](https://www.neh.gov/article/siren-glow), [Neon sign](https://en.wikipedia.com/wiki/Neon_sign), [Signs of the Times: Neon 101](https://signsofthetimes.com/neon-101/), [madehow: neon sign](https://madehow.com/Volume-2/Neon-Sign.html)
- Signs: [Channel letter](https://www.wikipedia.org/wiki/Channel_letter), [FASTSIGNS channel letters](https://www.fastsigns.com/sub/57991/documents/Channel-Letter-Long-Blog.pdf), [Dave's Signs: sign types](https://davessigns.com/the-top-10-sign-types-and-best-uses-for-each)
- Billboards: [Billboard Insider: structures 101](https://billboardinsider.com/billboard-structures-101/), [Arkansas billboard valuation guide](https://dfa.arkansas.gov/wp-content/uploads/2025-Arkansas-Billboard-Valuation-Guide.pdf), [AdQuick sizes](https://www.adquick.com/answers/billboards/standard-billboard-sizes-and-formats), [Clear Channel A-Z](https://clearchanneloutdoor.com/blog/the-a-to-z-of-billboard-advertising/)
- Statues: [Pedestal](https://en.wikipedia.org/wiki/Pedestal), [Giant Sculptures: scale outdoors](https://giant-sculptures.com/blogs/outdoor-art-landscaping/large-garden-statues-how-to-get-the-scale-right-outdoors)
- Textures and weathering: [Angi stucco finishes](https://www.angi.com/articles/stucco-finishes.htm), [Architizer: specify stucco](https://architizer.com/blog/practice/details/how-to-specify-stucco/), [PCI: designer's notebook, weathering](https://www.pci.org/PCI_Docs/Publications/Ascent%20Magazine/2013/Summer/Designer's%20Notebook_Weathering.pdf), [MDPI: facade staining](https://www.mdpi.com/2504-446X/8/10/542), [Designing Buildings: pattern staining](https://www.designingbuildings.co.uk/wiki/Pattern_staining_and_soiling_in_stonework), [albedo chart](https://blog.csdn.net/cubesky/article/details/106095521), [Cool Pavements (arXiv)](https://arxiv.org/pdf/2409.12242), [Substance dirt generator](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/effects/generators/dirt), [Simple PBR layering masks](https://weisl.github.io/simple_pbr_layering/material_masks/), [Roblox: trim sheets](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets), [80.lv SanXia Street: trims and decals](https://80.lv/articles/005cg-001agt-sanxia-street-1940-modular-approach-trim-sheets-decals)
