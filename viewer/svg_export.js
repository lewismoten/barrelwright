// svg_export.js — browser port of tools/pipe_scale/svg_export.py's panel
// layout, extended with the live generator's body-material/joint-allowance
// and lip-material/cut-up controls (see generator.js).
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

function text(x, y, s, size = 3) {
  return `<text x="${x}" y="${y}" font-size="${size}" font-family="sans-serif">${escapeXml(s)}</text>\n`;
}

function escapeXml(s) {
  return String(s).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
}

/**
 * One SVG containing all flat panels for a single pipe, extended with a
 * body-material joint allowance and a lip-material cut-up adjustment.
 * `bodyMaterialKey` is one of BODY_MATERIALS' keys; `lipMaterialKey` one of
 * LIP_MATERIALS' keys.
 */
export function pipePanelsSvg(pipe, bodyMaterialKey, lipMaterialKey) {
  const body = BODY_MATERIALS[bodyMaterialKey] ?? BODY_MATERIALS.trash;
  const lip = LIP_MATERIALS[lipMaterialKey] ?? LIP_MATERIALS.hardwood;

  const extraMm = body.kerf_mm + body.tab_mm; // lumped allowance, see file header
  const w = pipe.width_mm + extraMm;
  const d = pipe.depth_mm + extraMm;
  const bodyH = pipe.total_length_mm - pipe.foot_bore_mm;
  const footH = pipe.foot_bore_mm + 10;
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
  const totalHeight = Math.max(...panels.map((p) => p[2])) + 28; // label + material-note margin

  const svg = [svgHeader(totalWidth, totalHeight)];
  let xCursor = 0.0;
  for (const [name, pw, ph] of panels) {
    svg.push(rect(xCursor, 10, pw, ph));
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
    }

    if (name === "foot") {
      const boreX = xCursor + pw / 2 - pipe.foot_bore_mm / 2;
      svg.push(rect(boreX, 10 + ph - pipe.foot_bore_mm - 2, pipe.foot_bore_mm, pipe.foot_bore_mm, "orange"));
      svg.push(text(xCursor + 1, 10 + ph - pipe.foot_bore_mm - 4, `feed bore ${pipe.foot_bore_mm}mm`, 2.2));
    }

    xCursor += pw + gap;
  }

  svg.push(
    text(
      2,
      totalHeight - 3,
      `Body: ${body.label} — thickness ${body.thickness_mm}mm, kerf ${body.kerf_mm}mm, ` +
        `${body.joint_style} allowance ${body.tab_mm}mm (rough preview allowance, see svg_export.js comments)`,
      2.4
    )
  );
  svg.push("</svg>\n");
  return svg.join("");
}
