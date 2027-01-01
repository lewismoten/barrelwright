# Research: builder success factors (beyond the known-failure-modes file)

`05-known-failure-modes-and-lessons.md` already covers the John-Smith-specific
failure reports (MMDigest/melright/Busker Organ Forum). This file goes
further in five directions: (1) beginner failure points from *other* builder
logs (COAA journal, other forum threads) not already quoted there; (2) a
closer look at bellows/valve gasket material choices for a hobbyist, feeding
the sibling wind-system work in `tools/wind_system/`; (3) what the much
larger pipe-organ-restoration and player-piano-restoration communities say
about the exact same problems (voicing, wind regulation, leather/valve
maintenance); (4) simple household-tool QC checks per stage; (5) whether
build order itself should change. Per the IP policy in `sources.md`, every
source below is free/public commentary — no paid plan's dimensions or
drawings are used, even where a forum thread discusses someone else's paid
plan set by name.

## 1. Beginner failure points not already covered

- **Stiffener placement inside bellows cloth is a common first-timer
  mistake**: put too close to the fold edge, the stiffener binds and the
  bellows can't fully collapse, silently reducing stroke volume (and
  therefore wind supply) without any obvious leak to chase. A first-time COAA
  builder reports exactly this on his first feeder bellows attempt.
  **Relevant here**: our bellows stage doc should call this out explicitly as
  a distinct failure mode from leaking — a bellows can be airtight and *still*
  starve the organ if the stiffener placement silently kills stroke volume.
- **A single test pipe is underwhelming on its own — don't let that read as
  failure.** Multiple independent builders report the same reaction: one pipe
  blown alone sounds thin/unimpressive, and it's only in combination with
  others that it "becomes magical." **Relevant here**: worth a line in the
  tuning-jig doc so a first-time builder doesn't conclude their first voiced
  pipe is wrong just because it sounds underwhelming solo — the acceptance
  criterion is "speaks promptly, holds pitch, doesn't hiss/choke," not "sounds
  impressive by itself."
- **A shallow saw kerf as an index-alignment trick**: a builder struggling to
  drill a tracker-bar hole pattern in a straight line was advised to cut a
  very thin, shallow saw kerf across the whole blank *before* drilling —
  it gives the drill bit (and the eye) a straight reference line to follow,
  then gets sanded off after drilling. **Relevant here**: this generalizes to
  any of this project's notch/hole-spacing layouts (pipe rack, tracker bar,
  punch template) done by hand rather than laser/CNC — add it to the
  materials matrix as a free, low-tech alignment technique for the hand-tool
  tier.
- **"Windy"/breathy pipe speech is very often debris, not a design flaw.** A
  2024 forum builder's unevenly speaking pipes were traced to splinters or
  other debris partially blocking the windway or feed tube, causing
  turbulence — not a bad cut-up or wrong angle. The responding experienced
  builder's advice: the windway must be completely clean and obstruction-free
  before any other voicing adjustment is tried. **Relevant here**: add "blow
  out/inspect the windway for debris" as the *first* troubleshooting step in
  the tuning jig procedure, before touching cut-up or windway gap — it's
  free, reversible, and catches a surprisingly common cause.
- **Resist improvising mid-build; prototype material choices are fine, but
  commit to one design per part before moving on.** Several experienced
  builders on the Busker Organ Forum warn newer builders against converting
  to CAD, switching plan scales, or substituting an unfamiliar design
  mid-build — not because deviation is bad, but because *un-evaluated*
  deviation multiplies the number of simultaneously-unverified variables when
  something doesn't work, making it impossible to tell which change broke it.
  One builder who tried a from-scratch unconventional tracker design
  abandoned it after bellows leaks he couldn't diagnose because the internal
  valves were inaccessible by design. **Relevant here**: this directly
  supports this project's own "config-driven, one formula, no free-hand cut
  to fit" philosophy (`05-known-failure-modes-and-lessons.md` item 1) — and
  argues for building the *first* unit exactly per this repo's generated
  dimensions before a builder starts customizing, so there's a known-working
  baseline to diff against.
- **Balsa is fine for a disposable prototype, bad for a keeper.** One
  builder's first organ used balsa pipes and is "still going strong" but
  doesn't travel and is only used occasionally; the same builder now uses
  harder wood because balsa "won't stand up to much wear and tear," agreeing
  with the independent 1999 MMDigest report already in `05-known-failure-
  modes-and-lessons.md` item 3. **Relevant here**: this is corroborating
  evidence (a second, independent source) for an already-made design
  decision (hardened lip/languid reinforcement on every body material tier),
  not a new decision — recorded here for the citation trail.
- **Decide your program-reader hardware (MIDI valves, tracker bar, etc.)
  before, not after, laying out the pressure box/wind chest.** A Busker Organ
  Forum thread about adding MIDI solenoid valves to a traditional box
  repeatedly highlights the same problem: valve footprint/weight, and the
  tubing-run geometry to reach each valve, should drive the box layout, not
  get squeezed in afterward. **Relevant here**: this project's config already
  treats the program-reader as swappable per
  `docs/design/05-program-readers-and-roll-options.md`, but the lesson is
  specifically about build *order*: pick/measure the actual valve or tracker
  hardware (or at minimum commit to its footprint in config) before cutting
  the pressure-box panels, not after.

## 2. Bellows/valve gasket material: leather vs. rubber(ized) cloth for a hobbyist

This directly informs the sibling wind-system generator work
(`tools/wind_system/`); at the time of writing `docs/design/09-wind-system-
generator.md` does not yet exist, so this is written for whoever starts it.

- **Leather is the traditional, best-documented, and most repairable choice,
  but it is a distinct skill and sourcing problem for a first-time builder.**
  Pipe-organ restoration sources consistently rank pneumatic/gusset leather
  above cloth for seal quality and gasket performance ("leather described as
  higher quality" in multiple restoration accounts; a dedicated organ-leather
  supplier's product line — rib leather, gusset leather with "bag," valve
  leather — shows leather is not one material but several, sized and tanned
  differently per part). A hobbyist needs to know *which* leather grade per
  part (valve facing vs. bellows rib vs. corner gusset) or risks using the
  wrong one (e.g., a too-stiff leather that won't collapse the fold, or a
  porous leather with no "bag" at a gusset corner that should flex).
- **Rubberized/rubber cloth is the cheaper, more available substitute, and is
  explicitly endorsed by the traditional restoration community itself when
  leather isn't practical** — the same COAA builder above chose reed-organ
  bellows cloth instead of John Smith's recommended leather specifically
  because it was cheaper and he didn't yet know if the organ would even work;
  he reinforced only the corners with leather. A direct account from a
  restored pipe organ (Blackpool) reports much of its original leather was
  replaced with rubber cloth and "is still working reasonably well" decades
  later. **For this project**: rubberized cloth (or the brief's own duct-
  tape-over-cloth variant already in `03-wind-system-bellows-reservoir.md`)
  at corners/gussets reinforced with a strip of scrap leather (a shoe repair
  shop or thrift-store leather item is enough — no full hide purchase
  needed) is a realistic, sourceable middle tier between pure leather and
  pure tape-on-cardboard, worth adding as an explicit materials-matrix row.
- **Synthetic (non-leather, non-rubber-cloth) cloth is the one material
  repeatedly discouraged by experienced builders for anything load-bearing**
  — "never, unless you like to recover the bellows every 20 years" for fully
  synthetic cloth on reed-organ bellows; a Busker Organ Forum veteran builder
  goes further and argues a first organ specifically should *not* go cheap
  on the bellows cloth at all ("the bellows are the engine of the organ... if
  the bellows are weak in any way the rest of the organ will be"). **For
  this project**: this is a real tension with the brief's cardboard/duct-tape
  default tier, and we resolve it the same way the research already does —
  duct-tape-over-cloth is kept as the accessible entry tier, but the bellows
  stage doc should say plainly that if a builder can source rubberized cloth
  or scrap leather at all, it's worth the upgrade over pure tape specifically
  at the fold/hinge corners, which is where tape-only construction fails
  first (per `05-known-failure-modes-and-lessons.md` item 10).
- **Adhesive compatibility is a real, easy-to-miss trap**: hot hide glue or
  fish glue (both water-soluble, re-openable) is what the restoration trade
  uses for leather-to-wood and cloth-to-wood bellows joints specifically
  *because* a later repair needs to un-glue it without damaging the leather;
  PVA/contact cement bonds are hard to reverse without damaging the part.
  Separately, modern rubber-cloth's coating can be *chemically dissolved* by
  PVC cement fumes if the cloth is later near PVC-pipe solvent-welding work —
  a materials-science report on a reed-organ restoration flags this
  explicitly. **For this project**: recommend hide glue (sold cheap as
  granules or a pre-made bottle) for bellows cloth/leather attachment in the
  materials matrix, specifically for repairability, and flag the PVC-fume
  interaction as a sequencing note if a builder is also using PVC pipe
  fittings for the feed-hose stage — do the solvent-welding away from, and
  before, gluing any rubber-cloth bellows part.
- **Valve leather wants to be soft and a little porous, not maximally
  sealed.** Player-piano restoration sources make a counter-intuitive point
  that's directly relevant to any of this project's valve/pouch parts (the
  program-reader's tracker valves): over-sealing a valve's leather with too
  much sealant stiffens it and can make the valve *slower* to respond, even
  though it seals better; the target is "reasonably airtight but not
  cartridge tight," with the bleed sized to tolerate some leather porosity
  rather than demanding zero porosity. **For this project**: don't chase a
  "perfectly sealed" valve facing on the tracker-valve program reader if one
  exists in a future config — light/flexible over maximally airtight is the
  correct trade there, unlike the pressure box and reservoir, where zero
  porosity really is the goal.

## 3. What the bigger pipe-organ and player-piano restoration communities know that transfers directly

These communities are much larger and longer-established than the barrel-
organ-specific hobby, and their public troubleshooting material gives this
project better diagnostic structure than barrel-organ sources alone offer:

- **A pipe-organ "dead note" (won't speak) troubleshooting write-up gives a
  scoping-before-diagnosis method directly applicable to this project's own
  "pipe won't speak" case**: first note whether the failure is isolated to
  one pipe or affects a whole rank/stop — that alone separates a per-pipe
  problem (dirt, a bad seal, a bent mouth) from a systemic one (wind supply,
  a shared valve, a tracker-bar blockage) before opening anything up. **For
  this project**: add this as the first branch point in whatever
  troubleshooting checklist the tuning-jig/verification doc ends up with —
  "does only this pipe fail, or do several fail together?" before any
  mouth/cut-up adjustment.
- **A symptom→likely-cause→fix table is a standard tool in the professional
  voicing literature and directly reusable for a beginner**: late speech or
  "chiff" → languid too low/lips too close/ears too tight; dull/stuffy → mouth
  too small or ears closed in; overblowing/doubling the octave → mouth too
  high or wind too strong; pitch wandering during play → unstable languid,
  wind fluctuation, or temperature drift. **For this project**: this table
  (condensed and adapted to our specific captive-leadscrew/rabbet-registered
  voicing parts, not copied verbatim) belongs in `04-tuning-and-verification.
  md` or the tuning jig doc as a first-pass diagnostic lookup, since right
  now that doc only describes *how to measure* pitch, not how to read a
  speech/tone symptom back to a probable cause.
  and a recommended listening order for checking a whole rank once voiced —
  speech cleanliness, pitch steadiness, tone balance, consistency across the
  rank, and stability as wind conditions change — transfers directly to this
  project's own "plot cut-up across the rank, look for a smooth curve"
  heuristic already in `05-known-failure-modes-and-lessons.md` item 9; the
  restoration community's version adds *listening* steps (not just measuring)
  that a non-expert can actually do by ear without instruments.
- **Player-piano restoration's pouch/valve-sealing trade-off (section 2,
  above) is itself evidence that "make it as airtight as physically possible"
  is not always the right engineering target** — professional restorers
  deliberately leave calibrated porosity in some valve parts. This is a
  useful corrective for a first-time builder who might otherwise treat every
  air leak the same way; the pressure box and reservoir truly do want zero
  leakage, but some valve/pouch parts are designed around a small, known
  amount of air bleed.
- **The restoration trade's insistence on testing one subassembly before
  burying it inside another** (stacks, valve chests, reservoirs all get
  bench-tested fully assembled but before being screwed into the piano or
  case) is the same staged-isolation principle already adopted into this
  project's stages from the barrel-organ sources
  (`05-known-failure-modes-and-lessons.md` item 10) — recorded here as
  independent corroboration from an entirely different, much larger hobbyist
  base, which increases confidence this is a generally sound principle and
  not an artifact specific to the John Smith design family.

## 4. Simple household-tool QC checks per stage

Beyond the jigs already documented (`jigs/tuning-jig.md`,
`jigs/test-pressure-rig.md`), these are free/cheap checks a first-time
builder can do with things already in a household:

1. **Homemade feeler gauges for the windway gap and cut-up**, when a proper
   feeler-gauge set isn't on hand: a standard playing card (~0.28mm), a
   store loyalty/credit card (~0.75mm), or thinner materials — cellophane,
   cassette tape, cigarette paper — used the way woodwind reed repair
   technicians use them as improvised feeler gauges of known, consistent
   thickness. Stack two or three together to approximate a target gap, then
   measure the stack with a ruler if no caliper is available. **Why it
   catches a mistake early**: it gives a builder without a feeler-gauge set
   or calipers a repeatable, known-thickness reference for the windway
   gap/cut-up instead of eyeballing it — directly serving the "only two
   dimensions are actually critical, and they're set by gauge" finding
   already in `05-known-failure-modes-and-lessons.md` item 2.
2. **A cheap digital caliper (~$20–30) is called out repeatedly across
   sources as the single highest-value tool purchase for pipe building** —
   used to check every panel/width/mouth dimension against the generated
   cut-list before cutting, not just after. **Why it catches a mistake
   early**: catching a cut panel that's 1–2mm off its spec *before* assembly
   is a five-minute fix; the same error found after glue-up means scrapping
   the pipe.
3. **Blow-test and visually inspect the windway for debris before any
   voicing adjustment** (per section 1 above) — hold the pipe foot up to a
   light source and look straight down the windway slit for shavings,
   sawdust, or glue squeeze-out; clear it with a thin strip of paper or
   compressed air (a drinking straw and a deep breath works) before touching
   cut-up or mouth width. **Why it catches a mistake early**: this is the
   single most common, entirely non-destructive cause of bad pipe speech, and
   checking it first means a builder doesn't "fix" a debris problem by
   permanently cutting more mouth/cut-up than needed.
4. **A shallow alignment kerf before hand-drilling any evenly-spaced hole
   pattern** (per section 1 above) — tracker bar holes, pipe-rack notches, or
   a manual punch template's guide holes. **Why it catches a mistake early**:
   misaligned holes in a tracker bar or punch template are exactly the
   "two tools disagreeing" failure this project's config-driven approach is
   built to avoid (`05-known-failure-modes-and-lessons.md` item 7); this
   gives the hand-tool tier builder (no laser/CNC) a free way to hold that
   same precision by hand.
5. **Soap-bubble solution as a second, complementary leak-finding method
   alongside the ear-tube technique already specified** — a simple dish-soap
   and water mix (roughly 1 part dish soap to 4 parts water; a spoonful of
   glycerin or corn syrup if on hand makes sturdier, easier-to-see bubbles)
   brushed or sprayed along a seam while the part is gently pressurized.
   **Why it's useful as a second method, not a replacement**: the ear-tube
   method (already adopted per item 11 in `05-known-failure-modes-and-
   lessons.md`) tells you *that* there's a leak and roughly *where*, by
   sound; soap bubbles show you the *exact* pinpoint visually once you've
   narrowed the search area by ear, which matters most on a seam too long to
   cover with the tube in one pass. This is explicitly *not* the bathtub-
   dunking method warned against — it's a small amount of solution on a
   towel-dry part, never submersion.
6. **"Listen in order" when a voiced rank is assembled**: speech cleanliness,
   then pitch steadiness, then tone balance, then consistency pipe-to-pipe
   (per the restoration-community checklist in section 3) — a four-item
   mental checklist a builder can run through by ear on every pipe with no
   tools at all, done *in that order* specifically because a later symptom
   (tone balance) can be a false trail if an earlier one (unsteady pitch) is
   the real problem.

## 5. Build order: validate pipes + a simple wind supply first

**Finding, with supporting evidence from multiple independent sources**:
build and voice at least one pipe — ideally a small run across the pitch
range — on a simple, temporary wind supply (mouth-blown for a first rough
check, then a basic hand bellows or the test-pressure rig) *before*
committing to the full bellows/reservoir/pressure-box/case build, even though
the current 16-stage list in `docs/design/02-build-stages.md` already puts
pipes first among the *permanent* build stages.

- A COAA builder explicitly reasoned through this exact trade-off before
  starting his band-organ build: "it seemed to me that the most critical
  items would be the pipes. It would be extremely frustrating to build the
  case, bellows, etc. first and then find out that one could not build a
  pipe that worked." He built a few small pipes, tested them by mouth-blowing
  (acknowledging that's "not really the way to test pipes" but good enough
  for a first check), got them sounding, and only then moved on — later
  noting that a dedicated pipe-specific test box would have been
  better than mouth-blowing once the project got serious about tuning, since
  pipes are voiced and tuned to a specific, constant pressure that breath
  can't hold steady.
- A Busker Organ Forum veteran builder, asked for beginner advice, answered
  simply: "Build 3 or 4 pipes first to see how that goes, test them and then
  build all [the rest]."
- Another experienced builder on the same forum specifically recommends
  building a small one- or two-pipe "voicing box" — a simple test fixture,
  not the real wind chest — *before* the actual wind chest, explicitly
  because final pipe voicing needs to happen at the real operating pressure
  the bellows will actually supply, and building a disposable test box is a
  cheap way to get that pressure available early without committing to the
  full wind-chest build first.
- A general hobbyist pipe-organ-building write-up independently converges on
  the same sequencing advice in general terms, not tied to any specific
  plan: build one octave of pipes first on a temporary wind supply, then a
  small test chest for 5–8 notes, and only once pitch, wind pressure, and
  voicing are proven on that small sample does it recommend scaling up to
  the full rank and case — explicitly framed as turning "one oversized
  experiment" into "a series of solvable modules."
- A freely-published (non-commercial, personal-site-hosted) construction
  manual for a different crank-organ design lists essentially the same
  build-order philosophy in its own words: get the pipes and a working
  blower/blower-activation mechanism in place early — specifically "it's
  more motivating if early enough you can hear them sing" — with tuning
  placed near the end once there's a real, complete wind path to tune
  against, rather than tuning against a temporary or inconsistent air
  source.

**Why this matters for a true first-timer, reasoning from the acoustics side
too**: pipe voicing is the single most failure-prone, skill-dependent step in
the whole build (per `05-known-failure-modes-and-lessons.md` item 2 — the
original designer himself said only cut-up and windway gap are voicing-
critical, and they're set "by ear/by gauge," not by a fixed number). It is
also, per this project's own stage ordering, the *cheapest* single part to
get wrong and redo. Those two facts together are exactly the argument for
front-loading it: validate the hardest, most irreducibly-by-ear skill in the
whole project on the cheapest possible part, with the least possible sunk
cost, before any case material, bellows leather/cloth, or crank-drive
hardware is committed.

**What this does *not* change**: the existing stage list's ordering for the
*permanent build* is still sound — pipes first, then rack, bellows,
reservoir, pressure box, etc., exactly as `02-build-stages.md` has it, and
nothing in the evidence above argues for a different order among the
permanent stages themselves. What it adds is a **zero-commitment validation
pass that happens before stage 1 is even started for real**: cut and voice
one or two throwaway pipes (or a small handful spanning the pitch range, if
the builder wants more confidence) fed by mouth or a simple improvised hand
bellows/the test-pressure rig, confirm they speak promptly and hold pitch,
*then* start the real stage-1 pipe build with that confidence already
banked. See the cross-reference note added to `02-build-stages.md`'s
overview section.

## Sources

See `sources.md`'s "Builder success factors" section (added this session)
for the full citation list backing every claim above.
