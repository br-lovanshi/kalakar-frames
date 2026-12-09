# Master prompt: Kalakar Frames website (v1, 9 Dec 2026)

Build the portfolio website for **Kalakar Frames** (videography, reels and photography for local businesses, Vastrapur, Ahmedabad; Instagram @kalakar.frame).
It must feel like a premium film studio site: moving, cinematic, never a static template. It must rank on Google for local searches
("videographer Ahmedabad", "reels for restaurants Ahmedabad", "food photographer Ahmedabad") and the owner must be able to add photos, reels,
projects and downloads **without touching code**.

## Stack (fixed)
- **Astro 5** static site (best-in-class SEO: zero-JS HTML by default, islands only where motion is needed), content collections with Zod schemas,
  `astro:assets` for responsive AVIF/WebP images, `@astrojs/sitemap`, View Transitions (`ClientRouter`) for app-like page changes.
- **Motion:** GSAP + ScrollTrigger and Lenis smooth scroll; CSS scroll-driven effects; a WebGL-free canvas hero so it stays fast on phones.
- **No-code content:** **Sveltia CMS** at `/admin` (Git-based, Decap-compatible). Owner signs in with a GitHub token, uploads a photo / reel / project,
  presses Publish → commit → GitHub Actions rebuilds → live in ~2 minutes. No server, no database, no monthly cost.
- **Hosting:** GitHub Pages (`<username>.github.io`) via the official `withastro/action` workflow.
- Fonts self-hosted with Fontsource: **Fraunces 800** (headlines, never italic) + **Plus Jakarta Sans** (body).
- Google Flow / AI video: not needed for v1. Every frame on the site is real Kalakar footage; AI b-roll can be added later as an optional hero clip.

## Brand rules
Light theme only (cream `#FFF8EC`, ink `#1C1A2E`, marigold `#E8902A`, honey `#F0B04A`, rust `#A8570A`). Marigold-lens logo (12 petals). No italic or
cursive type, no prices, no invented clients, testimonials or numbers. Pitch concepts are labelled "concept", never "client".

## Pages
1. **Home**: kinetic hero (headline letters rise, the marigold lens turns with scroll, a live reel wall drifts behind), showreel strip, "what we make"
   services, selected work with parallax, photo marquee, process (Talk, Plan, Shoot, Deliver), CTA band (DM SHOOT / WhatsApp).
2. **Reels** (`/reels`): vertical cards; a reel plays muted when it enters view; tap opens a full-screen player with sound; filter by category.
3. **Photographs** (`/photographs`): masonry gallery, blur-up loading, filter by project, keyboard + swipe lightbox.
4. **Work** (`/work`, `/work/<slug>`): project cards with hover video/photo reveal; each case page = cover, brief, what we made, gallery, reels.
5. **Contact** (`/contact`): WhatsApp-first form (builds a pre-filled WhatsApp message, no backend), call, email, Instagram, map, hours.
6. **For photographers** (`/resources`): LUTs / presets / raw footage packs / guides. Each item is "free download" (link) or "request access"
   (pre-filled WhatsApp/email request). Owner adds the Drive link from the CMS.

## SEO
Per-page title + description, canonical, Open Graph + Twitter cards, JSON-LD (`ProfessionalService` with Vastrapur address, phone, sameAs Instagram;
`ImageGallery`, `VideoObject`, `CreativeWork` on case pages), sitemap.xml, robots.txt, semantic headings, descriptive alt text, image width/height
(no layout shift), lazy media, preloaded hero font, < 100 KB JS on first load.

## Content model (CMS collections)
- `photos`: image, title/alt, project, tags, featured, order.
- `reels`: video file (≤ 15 MB mp4, 720p) or YouTube/Instagram link, poster, title, category, featured, order.
- `work`: title, client, category, year, concept flag, summary, cover, gallery, reels, body.
- `resources`: title, type (LUT / preset / raw footage / guide), cover, description, access (free / request), link.
- `settings`: hero text, phone, WhatsApp, email, address, Instagram, hours.

## Done means
`npm run build` passes, every page checked in a browser at desktop and phone width, Lighthouse-style basics (no console errors, images sized,
titles unique), the CMS opens at `/admin`, and a deploy workflow is ready so one `git push` publishes the site.
