// target_pipe.js — the single "currently selected pipe" shared between the
// 3D viewer (click a pipe box), the live SVG generator panel (pick a
// note), and the tuner panel (compares mic input against this target).
// One small shared module instead of each panel keeping its own idea of
// "the current pipe," so clicking a pipe in 3D and then opening the tuner
// compares against the same note you just clicked.

let current = null;
const listeners = new Set();

export function setCurrentTarget(target) {
  current = target;
  for (const fn of listeners) fn(current);
}

export function getCurrentTarget() {
  return current;
}

export function onTargetChange(fn) {
  listeners.add(fn);
  if (current) fn(current);
  return () => listeners.delete(fn);
}
