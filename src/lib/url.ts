/** Prefix a site path with the deploy base (e.g. /kalakar-frames on GitHub Pages). External URLs pass through. */
export const u = (p = "/") => (p.startsWith("/") && !p.startsWith("//") ? import.meta.env.BASE_URL.replace(/\/$/, "") + p : p);
