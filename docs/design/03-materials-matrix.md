# Materials matrix

Every part in this kit has at least two paths: a **free/thrift/trash tier**
(reuse what's already around the house or in a $2 thrift-store bin) and a
**makerspace tier** (laser-cut plywood/acrylic, 3D-printed, vinyl-cut). Most
parts have a third, in-between **basic hardware-store tier**. Pick per part,
not per instrument — `config/schema/organ-config.schema.json`'s
`materials` map lets every part name its own tier.

The goal isn't "cardboard organ" as a gimmick — it's that the *same config
and generated cut files* work whether you're printing a cut-to-scissors PDF
at home or sending the SVG to a library makerspace laser, so a builder can
start free and upgrade part-by-part later without redesigning anything.

## Reuse-first material list (the "common trash" tier)

These are deliberately framed as "things you likely already have or can get
free/cheap," not weaker substitutes:

| Material | Where it comes from | Used for |
|---|---|---|
| **Cereal/cracker box board** | Recycling bin | Pipe body panels (small/treble pipes), windway shim, pressure-box internal baffles, tracker-bar template |
| **Corrugated shipping boxes** | Recycling, any delivery | Larger pipe body panels (bass), case panels, jig bases, structural ribs (2–3 layers laminated with white glue for stiffness) |
| **Cereal-box or shipping-box board, waxed-side-out** | Same boxes | Any panel that touches moving air directly, for a smoother, less-porous bore surface |
| **Worn-out cotton shirts, pillowcases, bedsheets** | Your own closet / thrift store rag bin | The cloth hinge layer of bellows and reservoir gussets (the airtight layer goes over this — see below), pipe-rack felt-equivalent padding, dust covers |
| **Old leather belts, jackets, or shoes (thrift store)** | Thrift store, yard sales | Real leather gussets/valves for bellows and reservoir — thrift leather goods are a legitimate, much cheaper source of usable leather than buying a hide, and the brief's "foolproof" goal doesn't require large uncut pieces: bellows gussets are pieced from strips |
| **Duct tape / packing tape** | Hardware or dollar store | The airtight sealing layer over a cloth bellows hinge (this project's cardboard-tape bellows gusset is cloth-for-flex + tape-for-seal, layered, not tape alone flexing over and over, which cracks) |
| **Fish-tank air-line tubing** | Pet store, or a thrift-store/yard-sale aquarium kit | Wind feed hose from the pressure box to each pipe (see bore-size notes below) |
| **Drinking straws (paper or reusable)** | Kitchen drawer | Small-bore feed tubing for the smallest treble pipes, or as a disposable liner inside a 3D-printed/laser nozzle while prototyping bore size |
| **Wine corks / bottle corks** | Recycling, thrift store housewares | Stopper caps for small stopped pipes (carved/sanded to a friction fit) — large stopped bass pipes still use a flat cardboard/wood cap, corks are for the small end of the rank |
| **Wooden kitchen spoons, chopsticks, paint-stir sticks, pencils** | Kitchen drawer, free at any paint counter | Crank handle blanks, connecting rods, pulley axles, pipe-foot locating pins |
| **CDs/DVDs, old record LPs, round plastic lids (yogurt tubs, coffee cans)** | Recycling, kitchen | Drive discs and pulleys — CDs already have a center hole close to many small-hub axle sizes; a thrift-store turntable record can be repurposed as a much larger drive disc blank |
| **Juice/milk cartons (the waxed laminated kind), takeout containers** | Recycling, kitchen | Small reservoir valve flaps, bellows internal check-valve flaps — the wax lamination is naturally closer to airtight than plain cardboard |
| **Rubber bands, old bicycle inner tubes (thrift/bike shop scraps)** | Junk drawer, bike shop | Spring tension for the reservoir relief valve, hinge return tension, drive-belt substitute for small pulleys |
| **Binder clips, clothespins** | Office drawer | Temporary clamping during glue-up (bellows corners, pipe panel glue-ups) — called out specifically because the research notes (`docs/research/05-...md`) flag un-clamped glue joints as a recurring bellows failure point |
| **A picture-frame glass/acrylic offcut, a clear plastic food-container lid** | Thrift store, kitchen recycling | The pressure-box inspection window (the research notes flag the window seal itself, not the window material, as the typical failure point — use contact cement regardless of what the window itself is cut from) |

## The three tiers, by part

| Part | Trash/thrift tier | Hardware-store tier | Makerspace tier |
|---|---|---|---|
| Pipe body (treble) | Cereal-box board, scissors + white glue, duct-tape-sealed corners | 3mm plywood or basswood strips, wood glue | Laser-cut 3mm plywood/MDF (finger-jointed from the generated SVG) or 3D-printed (sealed print, 100% infill at the mouth) |
| Pipe body (bass/stopped) | Laminated corrugated board (2–3 layers, glued, for stiffness) | 6mm plywood | Laser-cut plywood, glued box joints from the generated SVG |
| Pipe cap/stopper | Wine cork (small), cardboard disc + tape (large) | Dowel + sandpaper fit | 3D-printed stopper, parametric diameter from `pipes.json` |
| Tuning mechanism (captive leadscrew, per `06-pipe-tuning-mechanisms.md`) | Scavenged screw/bolt + wing nut from a junk drawer, or a long wood screw turned through a threaded wooden block (friction-fit fallback also acceptable at this tier, with known sharpening-drift — see `06-pipe-tuning-mechanisms.md`) | Hardware-store bolt + wing nut riding through two fixed wood blocks (one drilled clearance, one tapped or nut-captured) | 3D-printed leadscrew nut/carriage riding a printed or hardware-store threaded rod, parametric clearance from `pipes.json` |
| Bellows gusset | Old cotton shirt/pillowcase + duct tape over the folds | Rip-stop nylon + fabric-backed vinyl | (no upgrade needed — flexible gussets stay fabric-based even in the makerspace tier; laser-cut rigid-panel accordion bellows is the alternative design, not an upgrade of this part) |
| Bent-pipe miter joint/collar (optional, per `07-bent-pipes-compact-footprint.md`) | A hose-clamp (or two) cinched over a taped/glued sleeve joint, releasable by loosening the clamp | Hardware-store pipe collar or threaded coupling | 3D-printed snap-fit or threaded collar sized to the exact bend angle from `pipes.json` |
| Bellows rigid panels | Corrugated board, laminated | 1/4" plywood | Laser-cut plywood or acrylic |
| Reservoir weight/spring | Thrift-store belt buckle or heavy washers (weighted) / bicycle-inner-tube strip or a repurposed retractable-pen spring (sprung) | Screen-door or garage-sale extension springs, hardware-store washers | 3D-printed calibrated weight shells (fill with sand/BBs to a computed mass), laser-cut spring-steel shim (specialty order, flagged as the one sub-part genuinely hard to DIY) |
| Crank handle | A wooden spoon handle or a thrift-store drawer-pull knob on a dowel | Hardware-store cabinet knob + threaded rod | 3D-printed ergonomic handle |
| Pulleys/drive discs | CDs/DVDs, repurposed record LP, coffee-can lid | MDF discs cut with a hole saw | Laser-cut plywood/acrylic discs, or 3D-printed |
| Crankshaft | A bent coat hanger or welding rod for light loads, wood dowel crank arms | Threaded rod + pillow-block bearings | 3D-printed bearing blocks, laser-cut crank arms |
| Connecting rods | Chopsticks, paint-stir sticks | Dowels + screw eyes | 3D-printed rods with printed ball/socket ends |
| Hose connections | Drinking straws (treble), fish-tank airline tubing (mid/bass), friction-fit into a drilled/laser-cut hole | Vinyl aquarium tubing + hose clamps | 3D-printed barbed fittings sized exactly to each pipe's computed bore |
| Clutch mechanism | A notched cardboard disc + a spring-loaded cotter pin (push-pull engage/disengage) | Hardware-store detent ball/spring plunger | 3D-printed cam/detent assembly |
| Pressure box | Laminated corrugated board, taped seams | 1/2" plywood box, wood glue | Laser-cut finger-jointed plywood box, **or** a fully clear acrylic/thrift-glass box (see `05-program-readers-and-roll-options.md`) |
| Pressure box lid/window | Cardboard lid + plastic food-lid window, contact cement seal | Plywood lid + acrylic offcut window | Laser-cut lid with a cut acrylic window pocket |
| Program reader (roll/booklet) | Register/adding-machine tape roll or taped-together printer paper, hand-cut holes | Fan-folded cardstock booklet, home-printer-cut holes | Vinyl-cut roll (length-limited per load, see `05-...md`) or laser-cut fan-fold booklet |
| MIDI controller (optional) | N/A — this stage needs real electronics regardless of material tier | Arduino/Pico + shift registers + transistor drivers (see `05-...md`) | 3D-printed valve-manifold housing, laser-cut mounting plate; optional Pi Zero for SD card/Bluetooth |
| Base/case panels | Corrugated board panels, glued ribs for stiffness | 1/2" plywood | Laser-cut plywood with finger joints |
| Straps (chest-worn) | Old belt(s) from a thrift store, or seatbelt webbing offcut | Hardware-store nylon webbing + buckles | (no upgrade needed — webbing is webbing; a 3D-printed or laser-cut buckle/hardware clip is the only makerspace-tier addition) |
| Motor mount (optional) | Hose clamps + a wood block, for a reclaimed small gear-motor | Hardware-store motor mount bracket | 3D-printed mount matched to a specific motor's bolt pattern |

## Air-tightness and bore-size notes that apply across every tier

- **Seal every porous panel from the inside**, regardless of material —
  cardboard, plywood, and MDF are all porous enough to leak invisibly at this
  project's low operating pressure (see `docs/research/05-known-failure-modes-
  and-lessons.md`, item 13). A thin coat of white glue (thinned 1:1 with
  water) or a wipe of leftover latex paint is enough; this is a required step
  in every stage doc that builds a wind-carrying part, not an optional
  "for durability" note.
- **Minimum feed bore scales with pipe size**, computed per note in
  `tools/pipe_scale`'s output — don't feed a bass pipe through the same
  drinking-straw bore that's fine for the smallest treble pipe; the generated
  cut list states the minimum bore per pipe so a builder mixing tubing sizes
  from the junk drawer can match the right scrap to the right pipe.
- **Any mechanically-retained gasket beats any permanently-glued one** for
  parts that will need servicing (pressure-box lid, connecting-rod pivots) —
  per the documented weatherstripping-residue failure in the research notes.
