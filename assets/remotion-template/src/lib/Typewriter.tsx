import React from "react";
import { useCurrentFrame } from "remotion";

/**
 * Reveals text by character as a function of frame. Real typing speed is far too
 * slow for video - the viewer has already read the whole prompt and is waiting on
 * the software. 22-35 chars/sec keeps the act of typing legible while getting to
 * the product's response quickly.
 */
export const Typewriter: React.FC<{
  text: string;
  startFrame: number;
  cps?: number;
  fps?: number;
  caret?: boolean;
  /** Keeps the caret after the text finishes, e.g. while awaiting a response. */
  holdCaretUntil?: number;
  style?: React.CSSProperties;
}> = ({ text, startFrame, cps = 28, fps = 30, caret = true, holdCaretUntil, style }) => {
  const frame = useCurrentFrame();
  const elapsed = Math.max(0, frame - startFrame);
  const shown = Math.min(text.length, Math.floor((elapsed / fps) * cps));
  const done = shown >= text.length;
  const endFrame = startFrame + Math.ceil((text.length / cps) * fps);
  const caretActive = caret && frame >= startFrame &&
    (!done || frame < (holdCaretUntil ?? endFrame + 8));
  // Blink from the frame number so every render of frame N is identical.
  const blinkOn = Math.floor(frame / 15) % 2 === 0;

  return (
    <span style={style}>
      {text.slice(0, shown)}
      {caretActive && (
        <span style={{ opacity: done ? (blinkOn ? 1 : 0) : 1 }}>|</span>
      )}
    </span>
  );
};
