// @ts-check
import { defineConfig } from "astro/config";
import sitemap from "@astrojs/sitemap";

// SITE_URL is set by the GitHub Actions workflow (https://<username>.github.io).
export default defineConfig({
  site: process.env.SITE_URL || "https://br-lovanshi.github.io",
  base: process.env.BASE_PATH || "/",
  trailingSlash: "ignore",
  prefetch: { prefetchAll: true, defaultStrategy: "viewport" },
  integrations: [sitemap({ filter: (page) => !page.includes("/admin") })],
  image: { responsiveStyles: true },
  build: { inlineStylesheets: "auto" },
});
