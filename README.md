# Personal site

A reading-first personal site: black ink on warm paper, one serif, and an ink-wash
painting behind each page. Static, with no JavaScript sent to readers.

Built with [Astro](https://astro.build). Posts are Markdown files. It deploys to
Cloudflare as static files.

## Run it

Needs Node 22.23.4 or newer.

```sh
npm install
npm run dev        # http://localhost:4321, reloads as you edit
npm run build      # writes the site to dist/
npm run preview    # serves dist/ to check a build
```

## Write a post

Add a Markdown file to `src/content/posts/`. Its file name becomes the address:
`the-birthday-problem-slowly.md` is served at `/writing/the-birthday-problem-slowly/`.

~~~markdown
---
title: The birthday problem, slowly
date: 2026-10-08
dek: Twenty-three people, and why the intuitive answer is so far off.   # optional
draft: true                                                             # optional; drafts only show in `npm run dev`
ink:                                                                    # optional; see art/README.md
  image: ../../assets/ink/birthday.webp
---

Text, with *emphasis* and [links](https://example.com).

Maths inline like $p/n$, or on its own line:

$$
P(\text{no shared birthday}) = \prod_{k=0}^{n-1} \frac{365-k}{365}
$$

A footnote.[^1]

```python
print("code blocks are highlighted in greyscale")
```

[^1]: Footnotes collect at the end of the post, each with a link back.
~~~

Maths becomes SVG when the site builds, so readers' browsers load no maths script or
fonts. Code is highlighted with weight and italics instead of colour.

The four posts and two projects in `src/content/` are placeholders written for the
design. Delete them once you have your own.

## Edit everything else

| What | Where |
| --- | --- |
| Name, navigation, footer links, landing caption | `src/site.ts` |
| Projects | `src/content/projects/*.md` (order, language and status, links, a line or two) |
| About, CV | `src/pages/about.astro`, `src/pages/cv.astro`; put a PDF at `public/cv.pdf` |
| Landing page | `src/pages/index.astro` (Daniel plans to redesign this) |
| Colours, type, spacing | the variables at the top of `src/styles/site.css` |
| Paintings | `art/` and `src/assets/ink/` |

## How the page works

- **The painting** is fixed to the window behind the text and blended so its white
  disappears into the paper (`.ink` in `site.css`).
- **The clearing**: a feathered sheet of paper travels behind the text column, so the
  painting is muted where the words are and at full strength where they aren't
  (`.col::before`). `--veil` sets how much it hides; keep it at 0.85 or more so grey
  text stays readable.
- **The fade**: on posts only, the painting fades to a fifth of its strength over the
  first screen and a half of scrolling. It uses CSS scroll-driven animation; browsers
  without it show the painting still. It is off for readers who ask their system for
  less motion.
- Light theme only, by choice.

## Deploy to Cloudflare

Once, on your machine:

```sh
npx wrangler login
npm run deploy     # builds, then uploads dist/ as a Worker with static assets
```

Or connect the repository in the Cloudflare dashboard (Workers & Pages → Create →
import a repository) with build command `npm run build` and deploy command
`npx wrangler deploy`; every push then redeploys.

Before the first deploy, set `site` in `astro.config.mjs` to your domain. RSS and
canonical links use it.

## Work from your phone

- **Ask Claude:** in the Claude app's Code tab, pick this repository and describe the
  change ("paint the art for the fog post", "fix the footer on phones"). Claude edits,
  builds and opens a pull request. `CLAUDE.md` tells it the design rules.
- **Write a post yourself:** on github.com, open `src/content/posts/`, choose Add file,
  and copy the front matter from an existing post. Set `draft: true` until it's ready.
- **Review, then publish:** read the pull request, and merge it when it looks right.
  Once Cloudflare is connected, merging to `main` publishes the site.

## Still to do

- [ ] Your domain in `astro.config.mjs`
- [ ] Real links in `src/site.ts`
- [ ] About and CV text
- [ ] Your posts and projects; delete the placeholders
- [ ] A painting per post (`art/README.md`)
- [ ] The landing redesign
