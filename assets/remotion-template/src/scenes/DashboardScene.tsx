import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { Camera } from "../lib/Camera";
import { Cursor } from "../lib/Cursor";
import { EASE, enter, seg, stagger } from "../lib/motion";
import { REFERENCE } from "../config";
import { useFormat } from "../lib/format";
import { kpis, rows, series } from "../fixtures/demo-data";

/**
 * REPLACE THIS with your reconstruction of a real product state.
 *
 * It exists to show the shape a scene takes:
 *   - the interior is authored at REFERENCE size, so a still diffs 1:1 against
 *     the reference capture;
 *   - every value comes from tokens.css, never a hardcoded hex;
 *   - motion is derived from `frame` only, so frames render identically in any order;
 *   - the Camera frames the UI instead of the UI resizing itself;
 *   - the vertical format gets its own framing rather than a crop of 16:9.
 */

const Interior: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div
      style={{
        width: REFERENCE.width,
        height: REFERENCE.height,
        display: "flex",
        background: "var(--bg)",
        fontFamily: "var(--font-sans)",
        color: "var(--text)",
      }}
    >
      <aside
        style={{
          width: 232,
          flex: "none",
          borderRight: "1px solid var(--border)",
          background: "var(--surface-2)",
          padding: 20,
        }}
      >
        <div style={{ fontWeight: 650, fontSize: 15, marginBottom: 26 }}>Acme Analytics</div>
        {["Overview", "Revenue", "Customers", "Reports"].map((item, i) => (
          <div
            key={item}
            style={{
              padding: "9px 12px",
              marginBottom: 4,
              borderRadius: "var(--radius-sm)",
              fontSize: 13.5,
              color: i === 0 ? "var(--text)" : "var(--text-muted)",
              background: i === 0 ? "var(--surface)" : "transparent",
              boxShadow: i === 0 ? "var(--shadow-sm)" : undefined,
            }}
          >
            {item}
          </div>
        ))}
      </aside>

      <main style={{ flex: 1, padding: 32, minWidth: 0 }}>
        <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <h1 style={{ fontSize: 21, fontWeight: 640, margin: 0, letterSpacing: -0.2 }}>Overview</h1>
          <div
            id="filter-trigger"
            style={{
              border: "1px solid var(--border)",
              borderRadius: "var(--radius-sm)",
              padding: "7px 13px",
              fontSize: 13,
              color: "var(--text-muted)",
              background: "var(--surface)",
            }}
          >
            Last 7 days
          </div>
        </header>

        <div style={{ display: "flex", gap: 16, marginTop: 24 }}>
          {kpis.map((k, i) => {
            const e = enter(frame, fps, stagger(i, 4));
            return (
              <div
                key={k.label}
                style={{
                  flex: 1,
                  border: "1px solid var(--border)",
                  borderRadius: "var(--radius)",
                  background: "var(--surface)",
                  padding: 18,
                  boxShadow: "var(--shadow-sm)",
                  opacity: e,
                  transform: `translateY(${(1 - e) * 12}px)`,
                }}
              >
                <div style={{ fontSize: 12.5, color: "var(--text-muted)" }}>{k.label}</div>
                <div style={{ fontSize: 26, fontWeight: 660, marginTop: 6, letterSpacing: -0.5 }}>
                  {k.value}
                </div>
                <div style={{ fontSize: 12.5, marginTop: 4, color: "var(--success)" }}>{k.delta}</div>
              </div>
            );
          })}
        </div>

        <div
          style={{
            marginTop: 20,
            border: "1px solid var(--border)",
            borderRadius: "var(--radius)",
            background: "var(--surface)",
            padding: 20,
            boxShadow: "var(--shadow-sm)",
          }}
        >
          <div style={{ fontSize: 13.5, fontWeight: 600, marginBottom: 16 }}>Revenue by day</div>
          <div style={{ display: "flex", alignItems: "flex-end", gap: 14, height: 170 }}>
            {series.map((d, i) => {
              const grow = seg(frame, 24 + stagger(i, 3), 58 + stagger(i, 3), EASE.out);
              const max = Math.max(...series.map((x) => x.value));
              return (
                <div key={d.label} style={{ flex: 1, textAlign: "center" }}>
                  <div
                    style={{
                      height: (d.value / max) * 150 * grow,
                      background: i === series.length - 1 ? "var(--primary)" : "var(--surface-2)",
                      border: "1px solid var(--border)",
                      borderRadius: "var(--radius-sm) var(--radius-sm) 2px 2px",
                    }}
                  />
                  <div style={{ fontSize: 11.5, color: "var(--text-muted)", marginTop: 8 }}>
                    {d.label}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div style={{ marginTop: 20, opacity: seg(frame, 46, 66) }}>
          {rows.map((r, i) => (
            <div
              key={r.name}
              style={{
                display: "flex",
                justifyContent: "space-between",
                fontSize: 13,
                padding: "11px 4px",
                borderBottom: "1px solid var(--border)",
                opacity: seg(frame, 46 + stagger(i, 3), 62 + stagger(i, 3)),
              }}
            >
              <span style={{ fontWeight: 550, flex: 1 }}>{r.name}</span>
              <span style={{ color: "var(--text-muted)", flex: 1 }}>{r.plan}</span>
              <span style={{ flex: 1, textAlign: "right" }}>{r.mrr}</span>
              <span
                style={{
                  flex: 1,
                  textAlign: "right",
                  color: r.status === "At risk" ? "var(--warning)" : "var(--text-muted)",
                }}
              >
                {r.status}
              </span>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
};

export const DashboardScene: React.FC = () => {
  const format = useFormat();

  const vertical = format === "9x16";

  /**
   * Both formats present the interface as a card on the stage rather than bleeding it
   * to the edges. Cover-fitting a 16:10 interface into 16:9 crops ~60px vertically
   * before the camera moves at all, and once a push is added the sidebar and header
   * start disappearing - cropping away the navigation a viewer needs to read the
   * screen. An inset card keeps the whole interface legible and gives the push
   * somewhere to travel.
   *
   * Vertical is a harder case: a 16:10 dashboard cannot fill a 9:16 frame at a
   * readable scale, since cropping hard enough to fill it would show about a third of
   * the width. This frames the content column as a band, large enough to read on a
   * phone. When vertical really matters, author a stacked interior for it instead of
   * solving it with the camera - see references/delivery.md.
   */
  const cameraKeys = vertical
    ? [
        // Sized so the visible width equals the content column (interior x 258-1410)
        // exactly, instead of a tighter crop that slices the KPI cards in half.
        { frame: 0, x: 834, y: 420, scale: 1.22 },
        { frame: 110, x: 834, y: 470, scale: 1.25 },
      ]
    : [
        { frame: 0, scale: 0.94 },
        { frame: 110, x: 820, y: 420, scale: 1.0 },
      ];

  return (
    <AbsoluteFill style={{ background: "var(--stage, var(--bg))" }}>
      <Camera
        interior={REFERENCE}
        keys={cameraKeys}
        fit="contain"
        card
      >
        <Interior />
        <Cursor
          keys={[
            { frame: 62, x: 1180, y: 96 },
            { frame: 78, x: 1305, y: 118 },
            { frame: 86, x: 1305, y: 118, click: true },
          ]}
        />
      </Camera>
    </AbsoluteFill>
  );
};
