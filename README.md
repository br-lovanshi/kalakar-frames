# Kalakar Frames website

Astro 5 static site + Sveltia CMS. Live: https://br-lovanshi.github.io/kalakar-frames/

## Add photos, reels, projects, downloads (no code)
1. Open https://br-lovanshi.github.io/kalakar-frames/admin/
2. Sign in with GitHub (use "Sign in with token" and a fine-grained token that has Contents: read & write on this repo).
3. Pick a section, press New, upload, fill the fields, press Publish.
4. GitHub Actions rebuilds the site; it is live in about 2 minutes.

Reels: export 720p H.264 MP4 under 15 MB, or paste a YouTube / Instagram link instead.
Photos: JPG about 1600 px on the long side. The site makes all smaller sizes itself.

## Local
npm install && npm run dev  (http://localhost:4321)
Master brief: MASTER_PROMPT.md. One-time media import: tools/import_content.py.
