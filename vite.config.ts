import { defineConfig } from "vite";

// The app is static: index.html and one bundle. The example coverage in
// fixtures/example is imported with `?raw`, so it ships inside the bundle.
// `base: "./"` lets the same build work on GitHub Pages under
// /sorocov-web/ and locally.
export default defineConfig({
  root: "web",
  base: "./",
  build: { outDir: "../dist", emptyOutDir: true },
});
