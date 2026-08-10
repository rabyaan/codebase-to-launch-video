import { Config } from "@remotion/cli/config";

// PNG frames avoid the chroma smearing that makes 1px UI borders and small type
// look soft after encoding.
Config.setVideoImageFormat("png");
Config.setOverwriteOutput(true);
Config.setEntryPoint("src/index.ts");

// UI reconstructions live and die on type rendering, and subpixel antialiasing
// differs between the studio and a headless render. Pinning the renderer keeps
// stills used for fidelity diffing comparable to the final frames.
Config.setChromiumOpenGlRenderer("angle");
