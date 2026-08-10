import type { ComponentType } from "react";

/**
 * Values every scene needs, in a module that imports nothing else.
 *
 * This exists to keep the import graph acyclic. Scenes need the reference size,
 * the registry needs the scenes, and the composition needs the registry - so if
 * scenes imported the reference size *from* the registry, the graph would form a
 * cycle and any top-level use of the scene list would throw
 * "Cannot access 'scenes' before initialization" at bundle evaluation.
 */

export const FPS = 30;

/**
 * The viewport the reference screenshots were captured at. Scene interiors are
 * authored at exactly this size and then scaled by the Camera, which is what makes
 * `remotion still Scene-<id>` directly comparable to
 * validation/reference/<id>.png. Change this and every reference needs recapturing.
 */
export const REFERENCE = { width: 1440, height: 900 };

export type SceneRole = "hero" | "supporting" | "context";
export type TransitionIn = "cut" | "fade" | "slide" | "scale";

export type SceneDef = {
  id: string;
  component: ComponentType<any>;
  durationInFrames: number;
  /** Frame to grab for fidelity diffing: the settled state, never mid-animation. */
  stillFrame: number;
  role: SceneRole;
  transitionIn?: TransitionIn;
  /** Which reconstructed UI state this scene corresponds to, for traceability. */
  state?: string;
};
