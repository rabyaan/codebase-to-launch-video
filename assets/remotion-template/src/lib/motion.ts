import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

/**
 * Everything here is a pure function of the frame number. That is not a stylistic
 * preference - Remotion renders frames out of order and in parallel, so anything
 * derived from Date.now(), a ref that accumulates, or unseeded randomness will
 * tear across the output.
 */

export const EASE = {
  /** Decelerate. The default for UI entering: fast start reads as responsive. */
  out: Easing.bezier(0.16, 1, 0.3, 1),
  /** Symmetric. For camera moves, where an abrupt start looks like a jump cut. */
  inOut: Easing.bezier(0.65, 0, 0.35, 1),
  /** Accelerate. For elements leaving, so they clear the frame decisively. */
  in: Easing.bezier(0.7, 0, 0.84, 0),
};

/** Normalised 0-1 progress across a frame window, clamped at both ends. */
export const seg = (
  frame: number,
  start: number,
  end: number,
  easing: (n: number) => number = EASE.out
) =>
  interpolate(frame, [start, end], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing,
  });

/** Map a frame window onto an arbitrary output range. */
export const range = (
  frame: number,
  [start, end]: [number, number],
  [from, to]: [number, number],
  easing: (n: number) => number = EASE.out
) => from + (to - from) * seg(frame, start, end, easing);

/**
 * Spring entrance with an optional delay. Mild overshoot sells physicality;
 * anything springier than this starts to look like a toy rather than software.
 *
 * Pure function rather than a hook, so it is safe to call inside a .map() when
 * staggering a list - which is most of what entrances are used for.
 */
export const enter = (frame: number, fps: number, delay = 0, damping = 22) =>
  spring({ frame: frame - delay, fps, config: { damping, mass: 0.7 } });

/** Hook form, for the single-element case. */
export const useEnter = (delay = 0, damping = 22) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return enter(frame, fps, delay, damping);
};

/** Per-item delay for staggered reveals. 2-4 frames reads as a sweep; more drags. */
export const stagger = (index: number, per = 3) => index * per;

/** Seconds to frames, so storyboard timings can stay in seconds. */
export const s = (seconds: number, fps = 30) => Math.round(seconds * fps);

/** Deterministic pseudo-random in [0,1) - use instead of Math.random() in scenes. */
export const seeded = (n: number) => {
  const x = Math.sin(n * 12.9898) * 43758.5453;
  return x - Math.floor(x);
};
