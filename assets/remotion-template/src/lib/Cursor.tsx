import React from "react";
import { useCurrentFrame, interpolate } from "remotion";
import { EASE, seg } from "./motion";

export type CursorKey = {
  frame: number;
  x: number;
  y: number;
  /** Renders a click ripple at this keyframe. */
  click?: boolean;
};

/**
 * The cursor is narration, not decoration. It should appear shortly before an
 * interaction the viewer needs to attribute to a user, pause on the target so the
 * eye can land there ahead of the click, then leave. A cursor that lingers on
 * screen for the whole video stops carrying meaning and starts adding noise, so
 * this fades out once past the last keyframe.
 */
export const Cursor: React.FC<{
  keys: CursorKey[];
  scale?: number;
  fadeFrames?: number;
}> = ({ keys, scale = 1, fadeFrames = 6 }) => {
  const frame = useCurrentFrame();
  if (keys.length === 0) return null;
  const times = keys.map((k) => k.frame);
  const first = times[0];
  const last = times[times.length - 1];

  const at = (axis: "x" | "y") =>
    keys.length === 1
      ? keys[0][axis]
      : interpolate(frame, times, keys.map((k) => k[axis]), {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: EASE.inOut,
        });

  const appear = seg(frame, first - fadeFrames, first);
  const leave = 1 - seg(frame, last + 8, last + 8 + fadeFrames);
  const opacity = Math.min(appear, leave);
  if (opacity <= 0.001) return null;

  const clicks = keys.filter((k) => k.click);

  return (
    <>
      {clicks.map((c, i) => {
        const p = seg(frame, c.frame, c.frame + 12);
        if (p <= 0 || p >= 1) return null;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: c.x,
              top: c.y,
              width: 12 + 52 * p,
              height: 12 + 52 * p,
              marginLeft: -(6 + 26 * p),
              marginTop: -(6 + 26 * p),
              borderRadius: "50%",
              border: "2px solid rgba(0,0,0,0.28)",
              opacity: 1 - p,
              pointerEvents: "none",
            }}
          />
        );
      })}
      <svg
        width={24 * scale}
        height={24 * scale}
        viewBox="0 0 24 24"
        style={{
          position: "absolute",
          left: at("x"),
          top: at("y"),
          opacity,
          filter: "drop-shadow(0 2px 4px rgba(0,0,0,0.32))",
          pointerEvents: "none",
        }}
      >
        <path d="M5 2.5 L5 19 L9.4 15 L12.2 21.5 L15 20.2 L12.2 14 L18 13.6 Z"
              fill="#fff" stroke="#111" strokeWidth={1.4} strokeLinejoin="round" />
      </svg>
    </>
  );
};
