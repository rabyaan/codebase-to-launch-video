import React from "react";
import { useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { EASE } from "./motion";

export type CameraKey = {
  frame: number;
  /** Focal point in interior coordinates. Defaults to the interior centre. */
  x?: number;
  y?: number;
  /** Multiplier on top of the fit. 1 = the fit itself. 1.08 = an 8% push. */
  scale?: number;
};

/**
 * Frames the reconstructed UI without altering it.
 *
 * The interior renders at its authored reference size and the camera scales and
 * translates it, so a push never reflows the layout or resizes type - which is what
 * would happen if you animated the interior's own width. The fidelity you validated
 * survives the move.
 *
 * The composition size comes from useVideoConfig() rather than a prop, because a
 * caller who forgets to pass it gets an interior sitting unscaled inside the frame
 * with dead margins - which looks like a broken layout rather than a missing prop.
 *
 * fit:
 *   "cover"   fills the frame and crops the overflow. Full-bleed, reads as software.
 *   "contain" shows the whole interior. Any area around it is the stage background,
 *             so give --stage a value distinct from --bg or the margins read as a bug.
 */
export const Camera: React.FC<{
  interior: { width: number; height: number };
  keys: CameraKey[];
  children: React.ReactNode;
  fit?: "cover" | "contain";
  /** Treats the interior as a card on the stage: radius, shadow, clipped overflow.
   *  Useful for vertical formats where the interface cannot fill a tall frame. */
  card?: boolean;
}> = ({ interior, keys, children, fit = "cover", card = false }) => {
  const frame = useCurrentFrame();
  const { width: fw, height: fh } = useVideoConfig();

  const k = keys.length ? keys : [{ frame: 0, scale: 1 }];
  const times = k.map((p) => p.frame);
  const pick = (get: (p: CameraKey) => number) =>
    k.length === 1
      ? get(k[0])
      : interpolate(frame, times, k.map(get), {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: EASE.inOut,
        });

  const scale = pick((p) => p.scale ?? 1);
  const cx = pick((p) => p.x ?? interior.width / 2);
  const cy = pick((p) => p.y ?? interior.height / 2);

  const ratios = [fw / interior.width, fh / interior.height];
  const base = fit === "cover" ? Math.max(...ratios) : Math.min(...ratios);
  const total = base * scale;

  // Translate so the focal point lands at the centre of the frame.
  const dx = (interior.width / 2 - cx) * total;
  const dy = (interior.height / 2 - cy) * total;

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        overflow: "hidden",
        background: "var(--stage, var(--bg))",
      }}
    >
      <div
        style={{
          width: interior.width,
          height: interior.height,
          flex: "none",
          transform: `translate(${dx}px, ${dy}px) scale(${total})`,
          transformOrigin: "center center",
          borderRadius: card ? 14 / total : undefined,
          overflow: card ? "hidden" : undefined,
          boxShadow: card ? `0 ${8 / total}px ${40 / total}px rgba(16,16,24,0.18)` : undefined,
        }}
      >
        {children}
      </div>
    </div>
  );
};
