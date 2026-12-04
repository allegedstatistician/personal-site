# Personal site: notes for Claude

Daniel's reading-first personal site. Astro static build, plain CSS, Markdown posts,
deployed to Cloudflare Workers as static assets. Readers get no JavaScript.
Daniel often works from his phone, so open a pull request for every change rather than
pushing to `main`, and say in the PR what a reader will notice.

## Commands

```sh
npm ci
npm run build      # must pass before any PR; writes dist/
npm run dev        # local preview at :4321
```

Art needs Python with `numpy opencv-python pillow` (see `art/README.md`).

## Design rules (decided; don't change without asking)

- Black ink on warm paper `#f7f6f2`, no accent colour. Light theme only.
- One reading column on the left, Spectral for text, IBM Plex Mono for code. Plain nav
  at the top, links in the footer. Laptop first, but phones must read comfortably.
- One grayscale ink-wash painting per post, fixed to the window behind the page with
  `mix-blend-mode: multiply`. Never put art in an image box.
- The clearing: a feathered paper sheet (`.col::before`) travels with the text, so ink is
  muted under words and full strength elsewhere. Keep `--veil` at 0.85 or above, or the
  grey secondary text (#64625d) drops below 4.5:1 contrast.
- The only motion is the scroll fade, on posts only: the painting fades to 20% over the
  first 150vh. Landing, Writing index and Projects stay still. Off under
  `prefers-reduced-motion`.
- Landing is the Analytical Engine plate with a caption, no lists (Daniel plans to
  redesign it). Writing index lists titles by year with dates on the right, no summaries.
- Avoid anything that looks AI-generated or templated. Reading comfort beats novelty.
- Daniel writes the text. Don't write or rewrite posts unless he asks. The four posts and
  two projects in `src/content/` are placeholders.

## Gotchas

- Markdown goes through `unified()` from `@astrojs/markdown-remark`; Astro 7's default
  processor doesn't run remark/rehype plugins. Maths is SVG at build time (MathJax).
- The code theme is `paper-mono`. Never name it `ink`: Shiki puts the theme name on
  `<pre>` as a class, and `.ink` is the fixed painting.
- The scroll fade is written as longhand properties. Minifiers fold `animation` and
  `animation-timeline` into an invalid shorthand.
- Fonts are self-hosted with @fontsource, Latin subsets only. Keep a post's first load
  around 200 KB.

## Art

- Grayscale ink on pure white, no colour, seal, text or frame.
- Post pieces 2400 × 1780 with the heaviest ink in the right 40%; landing 2400 × 1500.
  Export WebP under 120 KB with `art/export.py` into `src/assets/ink/`.
- `python3 art/landscape.py <seed> out.png large` makes a post piece;
  `python3 art/engine.py <seed> out.png` makes the landing.
- The art direction lives in the "Art guide" tab of the Personal site spec doc on claude.ai.
