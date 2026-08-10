import React from "react";
import { AbsoluteFill, Sequence, useCurrentFrame } from "remotion";
import { SceneDef } from "./config";
import { byId, scenes } from "./scenes/registry";
import { Format, FormatProvider } from "./lib/format";
import { seg, EASE } from "./lib/motion";
import "./tokens.css";

/**
 * Cuts are scene sequences, not trims of one another. A short demo is not the launch
 * film with the ends chopped off - it opens on the hero moment, because a 15-second
 * viewer never reaches a slow build.
 *
 * Resolved by function rather than a top-level constant: the scene list lives in
 * another module, and reading it while modules are still evaluating is exactly how
 * the "cannot access before initialization" class of bug happens.
 */
export type CutName = "main" | "short" | "clip" | "loop";

export const cutScenes = (cut: CutName): SceneDef[] => {
  switch (cut) {
    case "short":
      return scenes.filter((s) => s.role !== "context");
    case "clip":
    case "loop":
      return scenes.filter((s) => s.role === "hero").slice(0, 1);
    case "main":
    default:
      return scenes;
  }
};

export const cutDuration = (cut: CutName) =>
  cutScenes(cut).reduce((n, s) => n + s.durationInFrames, 0) || 1;

const TRANSITION_FRAMES = 10;

/** Applies the scene's entry treatment. Transitions live inside each scene's own
 *  frame budget so the timeline arithmetic stays trivially predictable. */
const SceneSlot: React.FC<{ def: SceneDef }> = ({ def }) => {
  const frame = useCurrentFrame();
  const t = seg(frame, 0, TRANSITION_FRAMES, EASE.out);
  const kind = def.transitionIn ?? "cut";
  const style: React.CSSProperties =
    kind === "fade"
      ? { opacity: t }
      : kind === "slide"
      ? { transform: `translateX(${(1 - t) * 100}%)` }
      : kind === "scale"
      ? { opacity: t, transform: `scale(${0.96 + 0.04 * t})` }
      : {};
  const Comp = def.component;
  return (
    <AbsoluteFill style={style}>
      <Comp />
    </AbsoluteFill>
  );
};

export const Film: React.FC<{ cut?: CutName; format?: Format }> = ({
  cut = "main",
  format = "16x9",
}) => {
  let at = 0;
  return (
    <FormatProvider value={format}>
      <AbsoluteFill style={{ backgroundColor: "var(--bg)" }}>
        {cutScenes(cut).map((def) => {
          const from = at;
          at += def.durationInFrames;
          return (
            <Sequence key={def.id} from={from} durationInFrames={def.durationInFrames} name={def.id}>
              <SceneSlot def={def} />
            </Sequence>
          );
        })}
      </AbsoluteFill>
    </FormatProvider>
  );
};
