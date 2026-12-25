import type { NextConfig } from "next";
import path from "path";
import { fileURLToPath } from "url";

const configDir = path.dirname(fileURLToPath(import.meta.url));

const nextConfig: NextConfig = {
  // Configure only a trusted mirror of this build's _next/static files.
  assetPrefix: process.env.STATIC_CDN_URL || undefined,
  images: { formats: ["image/webp"] },
  /* config options here */
  output: "standalone",
  reactCompiler: true,
  outputFileTracingRoot: configDir,
};

export default nextConfig;
