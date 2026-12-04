// @ts-check
import { defineConfig } from 'astro/config';
import { unified } from '@astrojs/markdown-remark';
import remarkMath from 'remark-math';
import rehypeMathjax from 'rehype-mathjax/svg';
import inkTheme from './src/styles/code-theme.json' with { type: 'json' };

export default defineConfig({
  // TODO: set to the real domain before deploying (used by RSS and canonical links).
  site: 'https://example.com',
  markdown: {
    processor: unified({
      // $x$ and $$x$$ become SVG at build time: no maths script or fonts reach the reader.
      remarkPlugins: [remarkMath],
      rehypePlugins: [rehypeMathjax],
      remarkRehype: {
        footnoteLabel: 'Notes',
        footnoteBackContent: 'Back',
        footnoteBackLabel: (i) => `Back to the text of note ${i + 1}`,
      },
    }),
    // Greyscale code: weight and italics instead of colour.
    shikiConfig: { theme: /** @type {any} */ (inkTheme) },
  },
});
