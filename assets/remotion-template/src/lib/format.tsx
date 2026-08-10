import React, { createContext, useContext } from "react";

/**
 * Vertical and square are recomposed rather than cropped, so a scene needs to know
 * which format it is rendering into in order to pick its camera framing and caption
 * placement. Kept separate from Video.tsx so scenes can read the format without
 * importing the composition that renders them.
 */
export type Format = "16x9" | "9x16" | "1x1";

const FormatCtx = createContext<Format>("16x9");

export const useFormat = () => useContext(FormatCtx);
export const FormatProvider = FormatCtx.Provider;
