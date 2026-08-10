import { SceneDef } from "../config";
import { DashboardScene } from "./DashboardScene";

export { FPS, REFERENCE } from "../config";
export type { SceneDef, SceneRole, TransitionIn } from "../config";

export const scenes: SceneDef[] = [
  {
    id: "dashboard",
    component: DashboardScene,
    durationInFrames: 120,
    stillFrame: 90,
    role: "hero",
    transitionIn: "fade",
    state: "dashboard-initial",
  },
];

export const byId = (id: string) => {
  const s = scenes.find((x) => x.id === id);
  if (!s) throw new Error(`unknown scene "${id}" - check scenes/registry.ts`);
  return s;
};
