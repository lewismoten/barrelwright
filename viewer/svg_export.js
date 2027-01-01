// svg_export.js — browser port of tools/pipe_scale/svg_export.py's panel
// layout, extended with the live generator's body-material/joint-allowance
// and lip-material/cut-up controls (see generator.js), plus the engrave
// layers, finger-joint geometry, and languid/windway/collar parts from
// docs/design/08-engraving-joints-and-voicing-registration.md. Keep this in
// sync with tools/pipe_scale/svg_export.py — same scheme, same defaults.
//
// Material-driven dimension changes, and the reasoning behind each number:
//
// Body material -> panel thickness, kerf compensation, and a "joint
// allowance" (how much extra material the panel needs at its glued/jointed
// edges, beyond the bare pipe dimension):
//   - trash (hand-cut cardboard, scissors): no kerf to compensate (nothing
//     removes material when cutting), but a glued overlap tab is still
//     needed at each seam. We use tab = 2x material thickness as a rough,
//     clearly-labeled rule of thumb for a hand-glued overlap margin — this
//     is NOT a sourced constant, just a sane "enough to hold glue without
//     being fussy to cut by hand" allowance.
//   - hardware (basswood strip / hand or table saw): same rough overlap-tab
//     reasoning as trash tier, plus a small kerf allowance for a saw blade
//     (~0.3mm, a typical fine-blade kerf, not laser-precise).
//   - makerspace (laser-cut plywood, finger/box-jointed): kerf comes from
//     the config's fabrication.laser_kerf_mm (measured per-laser in
//     reality). Tab width uses the common box-joint rule of thumb "finger
//     width ~= material thickness" (a standard woodworking guideline, not
//     anything specific to this project or any plan set) — see
//     docs/design/03-materials-matrix.md.
//
// Lip material -> cut-up adjustment factor (distinct from body material —
// this is specifically about the languid/upper-lip edge where the air jet
// splits to form the edge tone):
//   - hardwood/crisp edge: factor 1.0 (uses the stock physics-derived
//     cut-up from docs/research/02-pipe-acoustics-and-scaling.md as-is;
//     treated as the baseline this project's default cutup_fraction
//     already assumes).
//   - cork-faced (moderate): factor 1.07.
//   - folded cardboard / soft, thick edge: factor 1.15.
//   These two non-1.0 factors are a labeled engineering ASSUMPTION, not a
//   measured constant from any source — we don't have a study quantifying
//   exactly how much a softer/thicker lip edge needs. The direction (soft/
//   thick edges get a taller cut-up) is physically sensible (a less crisp
//   edge needs more clearance for the air jet to attach reliably before
//   the edge disrupts it) but every real pipe still needs the tuning jig's
//   cut-and-check voicing loop (jigs/tuning-jig.md,
//   docs/design/04-tuning-and-verification.md) to correct for the actual
//   material in hand — this control is a starting point for the preview,
//   not a substitute for voicing a real pipe.
//
// Engrave layers (docs/design/08-...md): 1) Helmholtz dot-notation note+
// octave on the foot (on by default), 2) optional decorative front flourish
// (off by default, purely cosmetic, lowest priority), 3) full ID (note/
// MIDI/frequency/open-or-stopped) on the back (on by default), 4)
// inside-edge joint index letters A/B/C/D at every panel-to-panel joint
// (on by default). Joint style: straight (butt) cut, the default, or
// finger/box joint (makerspace tier only) with odd finger count per edge
// and kerf/2 tab-grow/slot-shrink compensation.

export const BODY_MATERIALS = {
  trash: {
    label: "Cardboard (trash tier, hand-cut)",
    thickness_mm: 1.5,
    kerf_mm: 0.0,
    joint_style: "glued overlap tab",
    tab_mm: 1.5 * 2,
  },
  hardware: {
    label: "Basswood / 3mm plywood (hardware tier, hand/table saw)",
    thickness_mm: 3.0,
    kerf_mm: 0.3,
    joint_style: "glued overlap tab",
    tab_mm: 3.0 * 2,
  },
  makerspace: {
    label: "Laser-cut plywood (makerspace tier, finger/box-jointed)",
    thickness_mm: 3.0,
    kerf_mm: 0.15,
    joint_style: "box-joint finger",
    tab_mm: 3.0, // finger width ~= material thickness, standard box-joint rule of thumb
  },
};

export const LIP_MATERIALS = {
  hardwood: { label: "Hardwood / crisp edge (baseline)", factor: 1.0 },
  cork: { label: "Cork-faced lip (moderate)", factor: 1.07 },
  cardboard: { label: "Folded cardboard / soft, thick edge", factor: 1.15 },
};

// Defaults match docs/design/08-...md: layers 1/3/4 on, 2 (flourish) off.
export const DEFAULT_ENGRAVE_OPTIONS = {
  footNote: true,
  frontFlourish: false,
  backId: true,
  jointMarks: true,
};

export const DEFAULT_JOINT_OPTIONS = {
  style: "straight", // "straight" or "finger"
  materialThicknessMm: 3.0,
  kerfMm: 0.0,
};

function svgHeader(widthMm, heightMm) {
  return (
    `<svg xmlns="http://www.w3.org/2000/svg" ` +
    `width="${widthMm}mm" height="${heightMm}mm" ` +
    `viewBox="0 0 ${widthMm} ${heightMm}">\n`
  );
}

function rect(x, y, w, h, stroke = "red", fill = "none", strokeWidth = 0.1) {
  return `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}" stroke="${stroke}" stroke-width="${strokeWidth}"/>\n`;
}

function line(x1, y1, x2, y2, stroke = "blue", strokeWidth = 0.1, dash = null) {
  const dashAttr = dash ? ` stroke-dasharray="${dash}"` : "";
  return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${strokeWidth}"${dashAttr}/>\n`;
}

function polyline(points, stroke = "purple", strokeWidth = 0.1, fill = "none", dash = null) {
  const pts = points.map(([x, y]) => `${x},${y}`).join(" ");
  const dashAttr = dash ? ` stroke-dasharray="${dash}"` : "";
  return `<polyline points="${pts}" fill="${fill}" stroke="${stroke}" stroke-width="${strokeWidth}"${dashAttr}/>\n`;
}

function text(x, y, s, size = 3, fillColor = "black", anchor = null) {
  const anchorAttr = anchor ? ` text-anchor="${anchor}"` : "";
  return `<text x="${x}" y="${y}" font-size="${size}" font-family="sans-serif" fill="${fillColor}"${anchorAttr}>${escapeXml(s)}</text>\n`;
}

function escapeXml(s) {
  return String(s).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
}

// --- Engrave layer 1: Helmholtz-style dot notation --------------------------
// Historical Helmholtz pitch notation (c, c', c'' in print) adapted for
// engraving with combining diacritics (U+0307 dot above, U+0323 dot below)
// stacked once per octave of distance from a reference octave (4, middle
// C's octave) — public-domain notational convention, not invented here.
const NOTE_RE = /^([A-G])(#?)(-?\d+)$/;

export function helmholtzDotLabel(noteName, referenceOctave = 4) {
  const m = NOTE_RE.exec(noteName);
  if (!m) return noteName;
  const [, letter, sharp, octaveStr] = m;
  const octave = parseInt(octaveStr, 10);
  const diff = octave - referenceOctave;
  let dots = "";
  if (diff > 0) dots = "\u0307".repeat(diff);
  else if (diff < 0) dots = "\u0323".repeat(-diff);
  return `${letter}${dots}${sharp}`;
}

// --- Finger-joint ("castle wall" tab) geometry ------------------------------

export function fingerCountForEdge(edgeLenMm, nominalFingerMm) {
  let raw = Math.max(1, Math.round(edgeLenMm / Math.max(nominalFingerMm, 0.1)));
  if (raw % 2 === 0) raw += 1;
  return Math.max(3, raw);
}

export function fingerEdgePath(edgeLenMm, joints, startWithTab = true) {
  const count = fingerCountForEdge(edgeLenMm, joints.materialThicknessMm);
  const base = edgeLenMm / count;
  const halfKerf = joints.kerfMm / 2.0;
  const segs = [];
  for (let i = 0; i < count; i++) {
    const isTab = i % 2 === 0 === startWithTab;
    const seg = isTab ? base + halfKerf : base - halfKerf;
    segs.push([seg, isTab]);
  }
  return segs;
}

function jointNote(joints) {
  if (joints.style === "finger") {
    return `finger joint — ${joints.materialThicknessMm}mm material, kerf ${joints.kerfMm}mm (tabs +kerf/2, slots -kerf/2 per shoulder)`;
  }
  return "straight (butt) cut";
}

function fingerPanelOutline(x, y, w, h, joints) {
  const segs = fingerEdgePath(w, joints, true);
  const ptsTop = [[x, y]];
  let cx = x;
  for (const [seg, isTab] of segs) {
    const depth = joints.materialThicknessMm * 0.6;
    const cy = isTab ? y : y - depth;
    ptsTop.push([cx, cy]);
    cx += seg;
    ptsTop.push([cx, cy]);
  }
  ptsTop.push([x + w, y]);
  const full = [[x, y + h], [x, y], ...ptsTop.slice(1), [x + w, y + h], [x, y + h]];
  return polyline(full, "red");
}

// --- Front-panel decorative flourish (engrave layer 2, cosmetic, off by default)

function flourishSvg(xCursor, topY, w, h) {
  const step = Math.max(w / 6.0, 3.0);
  const y0 = topY + h * 0.12;
  const y1 = topY + h * 0.22;
  const pts = [];
  let x = xCursor + step / 2;
  while (x < xCursor + w) {
    pts.push([x, y1]);
    pts.push([x + step / 2, y0]);
    x += step;
  }
  if (pts.length < 2) return "";
  return polyline(pts, "purple", 0.1, "none", "1,0.5");
}

const JOINT_LETTERS = ["A", "B", "C", "D"]; // front-right, right-back, back-left, left-front

function jointMarksSvg(panelX) {
  const order = ["front", "right", "back", "left"];
  let out = "";
  for (let i = 0; i < 4; i++) {
    const aName = order[i];
    const bName = order[(i + 1) % 4];
    if (!panelX[aName] || !panelX[bName]) continue;
    const letter = JOINT_LETTERS[i];
    const [ax, aw, ah] = panelX[aName];
    const [bx, , bh] = panelX[bName];
    out += text(ax + aw - 4, 10 + ah - 4, letter, 2.6, "brown");
    out += text(bx + 2, 10 + bh - 4, letter, 2.6, "brown");
  }
  return out;
}

// --- Cardboard/trash-tier folded net layout ---------------------------------
// Same reasoning as tools/pipe_scale/svg_export.py's net_layout/pipe_net_svg
// — a real cardboard builder doesn't cut 4 separate panels + a separate
// foot block + a separate cap and seal every resulting edge; cardboard is
// flexible sheet stock, so it's made as a single flat net: front/right/
// back/left faces in a row, fold lines between them (not joints — one
// continuous piece), ONE glued/taped seam tab closing the loop, and a
// base-flap strip below that folds in to close the bottom. Used only for
// the trash/cardboard body-material tier (see generator.js's tier check);
// hardware/makerspace keep pipePanelsSvg above, where rigid separate
// panels + finger joints/rabbets already make sense.
const NET_FACE_ORDER = ["front", "right", "back", "left"];

export function netLayout(pipe, tabMm) {
  const w = pipe.width_mm;
  const d = pipe.depth_mm;
  const faces = [["front", w], ["right", d], ["back", w], ["left", d]];
  const faceX = {};
  const faceW = {};
  const foldX = [];
  let x = 0.0;
  for (const [name, fw] of faces) {
    faceX[name] = x;
    faceW[name] = fw;
    x += fw;
    foldX.push(x);
  }
  const seamX = x;
  const totalWidth = x + tabMm;
  const flapH = Math.min(w, d) * 0.5;
  const bodyH = pipe.total_length_mm;
  const totalHeight = bodyH + flapH;
  return { faceX, faceW, foldX, seamX, seamTabMm: tabMm, bodyH, flapH, totalWidth, totalHeight };
}

/**
 * One SVG containing the cardboard-tier folded net for a single pipe —
 * browser port of tools/pipe_scale/svg_export.py's pipe_net_svg. The
 * foot-label (Helmholtz note) and feed-bore/languid-rabbet features move
 * onto the back face's base flap (the unfolded region that corresponds to
 * "bottom and back" once folded) instead of a separate foot panel. Always
 * renders the mandatory "seal the inside" note, since cardboard is porous
 * regardless of seam count. Stopped pipes still get a separate cap panel
 * drawn alongside the net.
 */
export function pipeNetSvg(pipe, engrave = {}, tabMm = BODY_MATERIALS.trash.tab_mm) {
  const eng = { ...DEFAULT_ENGRAVE_OPTIONS, ...engrave };
  const layout = netLayout(pipe, tabMm);
  const topMargin = 10.0;
  const bottomMargin = 14.0;
  const totalWidth = layout.totalWidth + 20;
  const totalHeight = topMargin + layout.totalHeight + bottomMargin;

  const svg = [svgHeader(totalWidth, totalHeight)];

  svg.push(rect(0, topMargin, layout.totalWidth, layout.totalHeight));
  svg.push(text(2, topMargin - 3, `${pipe.note_name} (${pipe.midi_note}) — cardboard folded net, ONE seam`));

  for (const fx of layout.foldX.slice(0, -1)) {
    svg.push(line(fx, topMargin, fx, topMargin + layout.bodyH, "blue", 0.1, "2,1"));
  }
  const seamX = layout.seamX;
  svg.push(line(seamX, topMargin, seamX, topMargin + layout.totalHeight, "green", 0.1, "3,1"));

  for (const name of NET_FACE_ORDER) {
    svg.push(text(layout.faceX[name] + 2, topMargin + 5, name, 2.6));
  }

  const frontX = layout.faceX.front;
  const frontW = layout.faceW.front;
  const bodyH = layout.bodyH;
  const mouthY = topMargin + bodyH - pipe.cutup_mm;
  svg.push(line(frontX, mouthY, frontX + frontW, mouthY, "blue", 0.1, "2,1"));
  svg.push(text(frontX + 1, mouthY - 1, `cut-up ${pipe.cutup_mm}mm`, 2.2));
  const windwayY = topMargin + bodyH - 2;
  svg.push(line(frontX, windwayY, frontX + frontW, windwayY, "green", 0.1, "1,1"));
  svg.push(text(frontX + 1, windwayY + 4, "windway gap — set with shim, see jigs/tuning-jig.md", 1.8));

  const backX = layout.faceX.back;
  const backW = layout.faceW.back;
  if (eng.backId) {
    svg.push(
      text(backX + 2, topMargin + bodyH / 2,
        `${pipe.note_name}  MIDI ${pipe.midi_note}  ${pipe.frequency_hz} Hz  ${pipe.cap_or_open}`,
        3.0, "darkgreen")
    );
  }

  const flapY = topMargin + bodyH;
  const flapH = layout.flapH;
  svg.push(line(0, flapY, layout.seamX, flapY, "green", 0.1, "1.5,1"));
  for (const name of NET_FACE_ORDER) {
    const fx = layout.faceX[name];
    const fw = layout.faceW[name];
    svg.push(rect(fx, flapY, fw, flapH, "purple"));
    svg.push(text(fx + 1, flapY + flapH - 1, "fold in + glue/tape", 1.8));
  }

  const bore = pipe.foot_bore_mm;
  const boreX = backX + backW / 2 - bore / 2;
  const boreY = flapY + flapH / 2 - bore / 2;
  svg.push(rect(boreX, boreY, bore, bore, "orange"));
  svg.push(text(backX + 2, flapY + flapH / 2 - bore / 2 - 2, `feed bore ${bore}mm`, 2.0));

  const languidRabbetH = pipe.languid_thickness_mm || 0;
  if (languidRabbetH > 0) {
    const rabbetY = flapY + 1.5;
    svg.push(line(backX, rabbetY, backX + backW, rabbetY, "green", 0.1, "1.5,1"));
    svg.push(rect(backX, rabbetY, backW, languidRabbetH, "green"));
  }

  if (eng.footNote) {
    const dotLabel = helmholtzDotLabel(pipe.note_name);
    svg.push(text(backX + backW / 2, flapY + flapH + 4, dotLabel, 6, "darkgreen", "middle"));
  }

  const tabW = layout.seamTabMm;
  svg.push(rect(seamX, topMargin, tabW, layout.totalHeight, "red"));
  svg.push(
    text(seamX + tabW / 2, topMargin + bodyH / 2,
      "glue/tape tab — the ONE seam; fold over and glue/tape to the front face's inside edge",
      1.6, "black", "middle")
  );
  if (eng.jointMarks) {
    svg.push(text(seamX + 1, topMargin + 4, "S", 3.0, "brown"));
    svg.push(text(frontX + 1, topMargin + 4, "S", 3.0, "brown"));
  }

  svg.push(
    text(2, totalHeight - 8,
      "SEAL THE INSIDE before folding: cardboard is porous at any seam count — " +
        "coat the inside face with thinned white glue (1:1 water) or leftover latex " +
        "paint. See docs/design/03-materials-matrix.md \"Air-tightness and bore-size " +
        "notes that apply across every tier.\"",
      2.0, "darkred")
  );
  svg.push(
    text(2, totalHeight - 2,
      `Cardboard folded net: ${BODY_MATERIALS.trash.thickness_mm}mm stock, ` +
        `${tabMm}mm glue tab (rough hand-glue allowance, see svg_export.js comments)`,
      2.0)
  );

  if (pipe.stopped) {
    const capW = pipe.width_mm + 4;
    const capH = pipe.depth_mm + 4;
    const capX = layout.totalWidth + 10;
    svg.push(rect(capX, topMargin, capW, capH));
    svg.push(text(capX, topMargin - 3, `${pipe.note_name} (${pipe.midi_note}) — cap`));
  }

  svg.push("</svg>\n");
  return svg.join("");
}

/**
 * One SVG containing all flat panels for a single pipe, extended with a
 * body-material joint allowance, a lip-material cut-up adjustment, the
 * four engrave layers, and joint-style panel geometry.
 * `bodyMaterialKey` is one of BODY_MATERIALS' keys; `lipMaterialKey` one of
 * LIP_MATERIALS' keys. `engrave`/`joints` default to the design doc's
 * defaults (see DEFAULT_ENGRAVE_OPTIONS / DEFAULT_JOINT_OPTIONS above).
 */
export function pipePanelsSvg(pipe, bodyMaterialKey, lipMaterialKey, engrave = {}, joints = {}) {
  const body = BODY_MATERIALS[bodyMaterialKey] ?? BODY_MATERIALS.trash;
  const lip = LIP_MATERIALS[lipMaterialKey] ?? LIP_MATERIALS.hardwood;
  const eng = { ...DEFAULT_ENGRAVE_OPTIONS, ...engrave };
  const jnt = { ...DEFAULT_JOINT_OPTIONS, ...joints };
  // Finger joints are only meaningful at the makerspace tier.
  const effectiveJointStyle = jnt.style === "finger" && bodyMaterialKey === "makerspace" ? "finger" : "straight";
  const jntEff = { ...jnt, style: effectiveJointStyle, materialThicknessMm: body.thickness_mm, kerfMm: body.kerf_mm };

  const extraMm = body.kerf_mm + body.tab_mm; // lumped allowance, see file header
  const w = pipe.width_mm + extraMm;
  const d = pipe.depth_mm + extraMm;
  const bodyH = pipe.total_length_mm - pipe.foot_bore_mm;
  const footH = pipe.foot_bore_mm + 10;
  const languidRabbetH = pipe.languid_thickness_mm || 0;
  const gap = 10;

  const panels = [
    ["front", w, bodyH],
    ["back", w, bodyH],
    ["left", d, bodyH],
    ["right", d, bodyH],
    ["foot", w, footH],
  ];
  if (pipe.stopped) {
    panels.push(["cap", w + 4, d + 4]);
  }

  const totalWidth = panels.reduce((s, p) => s + p[1], 0) + gap * (panels.length - 1);
  const totalHeight = Math.max(...panels.map((p) => p[2])) + 30; // label + material-note margin

  const svg = [svgHeader(totalWidth, totalHeight)];
  let xCursor = 0.0;
  const panelX = {};
  for (const [name, pw, ph] of panels) {
    panelX[name] = [xCursor, pw, ph];

    if (jntEff.style === "finger" && ["front", "back", "left", "right"].includes(name)) {
      svg.push(fingerPanelOutline(xCursor, 10, pw, ph, jntEff));
    } else {
      svg.push(rect(xCursor, 10, pw, ph));
    }
    svg.push(text(xCursor, 7, `${pipe.note_name} (${pipe.midi_note}) — ${name}`));

    if (name === "front") {
      const mouthY = 10 + ph - pipe.cutup_mm;
      svg.push(line(xCursor, mouthY, xCursor + pw, mouthY, "blue", 0.1, "2,1"));
      svg.push(
        text(xCursor + 1, mouthY - 1, `cut-up ${pipe.cutup_mm}mm (lip: ${lip.label}, x${lip.factor})`, 2.2)
      );
      const windwayY = 10 + ph - 2;
      svg.push(line(xCursor, windwayY, xCursor + pw, windwayY, "green", 0.1, "1,1"));
      svg.push(text(xCursor + 1, windwayY + 4, "windway gap — set with shim, see jigs/tuning-jig.md", 1.8));
      if (eng.frontFlourish) {
        svg.push(flourishSvg(xCursor, 10, pw, ph));
      }
    }

    if (name === "back" && eng.backId) {
      svg.push(
        text(
          xCursor + 2,
          10 + ph / 2,
          `${pipe.note_name}  MIDI ${pipe.midi_note}  ${pipe.frequency_hz} Hz  ${pipe.cap_or_open}`,
          3.0,
          "darkgreen"
        )
      );
    }

    if (name === "foot") {
      const boreX = xCursor + pw / 2 - pipe.foot_bore_mm / 2;
      svg.push(rect(boreX, 10 + ph - pipe.foot_bore_mm - 2, pipe.foot_bore_mm, pipe.foot_bore_mm, "orange"));
      svg.push(text(xCursor + 1, 10 + ph - pipe.foot_bore_mm - 4, `feed bore ${pipe.foot_bore_mm}mm`, 2.2));

      if (languidRabbetH > 0) {
        const rabbetY = 10 + 2;
        svg.push(line(xCursor, rabbetY, xCursor + pw, rabbetY, "green", 0.1, "1.5,1"));
        svg.push(rect(xCursor, rabbetY, pw, languidRabbetH, "green"));
        svg.push(
          text(xCursor + 1, rabbetY + languidRabbetH + 3, `languid-register rabbet, depth ${languidRabbetH}mm`, 1.8)
        );
      }

      if (eng.footNote) {
        const dotLabel = helmholtzDotLabel(pipe.note_name);
        svg.push(text(xCursor + pw / 2, 10 + ph - pipe.foot_bore_mm - 10, dotLabel, 6, "darkgreen", "middle"));
      }
    }

    xCursor += pw + gap;
  }

  if (eng.jointMarks) {
    svg.push(jointMarksSvg(panelX));
  }

  svg.push(
    text(
      2,
      totalHeight - 8,
      `Body: ${body.label} — thickness ${body.thickness_mm}mm, kerf ${body.kerf_mm}mm, ` +
        `${body.joint_style} allowance ${body.tab_mm}mm (rough preview allowance, see svg_export.js comments)`,
      2.4
    )
  );
  svg.push(text(2, totalHeight - 2, `Joint style: ${jointNote(jntEff)}`, 2.0));
  svg.push("</svg>\n");
  return svg.join("");
}

// --- Separately-output windway-gap shim + hose-collar parts ----------------
// Per docs/design/08-...md item 2 and item 4. True 3D nozzle geometry needs
// a real STL exporter, which does not exist in this repo yet — this stays a
// flat profile/footprint only, clearly labeled as such.

export function windwayShimSvg(pipe, shimMaterialMm = 1.0) {
  const w = pipe.width_mm;
  const h = Math.max(pipe.windway_gap_mm * 6, 10);
  const svg = [svgHeader(w + 20, h + 20)];
  svg.push(rect(10, 10, w, pipe.windway_gap_mm * 4));
  svg.push(
    text(10, 7, `${pipe.note_name} windway-gap shim — gap ${pipe.windway_gap_mm}mm (shim stock ${shimMaterialMm}mm)`, 2.4)
  );
  svg.push("</svg>\n");
  return svg.join("");
}

export function hoseCollarSvg(pipe) {
  const bore = pipe.foot_bore_mm;
  const outer = bore + 8.0;
  const svg = [svgHeader(outer + 10, outer + 10)];
  const c = outer / 2 + 5;
  svg.push(`<circle cx="${c}" cy="${c}" r="${outer / 2}" fill="none" stroke="red" stroke-width="0.1"/>\n`);
  svg.push(`<circle cx="${c}" cy="${c}" r="${bore / 2}" fill="none" stroke="orange" stroke-width="0.1"/>\n`);
  svg.push(
    text(2, 6, `${pipe.note_name} hose collar — bore ${bore}mm (flat footprint; real 3D nozzle needs STL exporter)`, 2.2)
  );
  svg.push("</svg>\n");
  return svg.join("");
}
