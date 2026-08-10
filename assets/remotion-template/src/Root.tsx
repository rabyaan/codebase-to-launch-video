import React from "react";
import { Composition } from "remotion";
import { FPS, REFERENCE } from "./config";
import { scenes } from "./scenes/registry";
import { cutDuration, Film } from "./Video";

export const Root: React.FC = () => (
  <>
    {/**
     * One composition per reconstructed state, rendered at the reference viewport.
     * This is what makes the fidelity loop a single command:
     *   npx remotion still Scene-dashboard validation/rendered/dashboard-initial.png --frame=90
     * then compare_fidelity.py against validation/reference/dashboard-initial.png.
     * These also double as feature-clip sources.
     */}
    {scenes.map((s) => (
      <Composition
        key={s.id}
        id={`Scene-${s.id}`}
        component={s.component as React.FC}
        durationInFrames={s.durationInFrames}
        fps={FPS}
        width={REFERENCE.width}
        height={REFERENCE.height}
      />
    ))}

    <Composition
      id="Launch16x9"
      component={Film}
      durationInFrames={cutDuration("main")}
      fps={FPS}
      width={1920}
      height={1080}
      defaultProps={{ cut: "main" as const, format: "16x9" as const }}
    />
    <Composition
      id="LaunchVertical"
      component={Film}
      durationInFrames={cutDuration("main")}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ cut: "main" as const, format: "9x16" as const }}
    />
    <Composition
      id="LaunchSquare"
      component={Film}
      durationInFrames={cutDuration("main")}
      fps={FPS}
      width={1080}
      height={1080}
      defaultProps={{ cut: "main" as const, format: "1x1" as const }}
    />
    <Composition
      id="DemoShort"
      component={Film}
      durationInFrames={cutDuration("short")}
      fps={FPS}
      width={1920}
      height={1080}
      defaultProps={{ cut: "short" as const, format: "16x9" as const }}
    />
    <Composition
      id="HeroLoop"
      component={Film}
      durationInFrames={cutDuration("loop")}
      fps={FPS}
      width={1920}
      height={1080}
      defaultProps={{ cut: "loop" as const, format: "16x9" as const }}
    />
  </>
);
