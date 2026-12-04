import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// One Markdown file per post. The file name becomes the URL: /writing/<file-name>/
const posts = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/posts' }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      date: z.coerce.date(),
      dek: z.string().optional(), // one line under the title
      draft: z.boolean().default(false), // drafts build locally but are left off the site
      ink: z
        .object({
          image: image(), // grayscale ink on white; see art/README.md
          position: z.string().default('100% 30%'), // which part of the painting fills the window
        })
        .optional(),
    }),
});

const projects = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/projects' }),
  schema: z.object({
    name: z.string(),
    meta: z.string(), // e.g. "Rust · active"
    order: z.number(), // smaller comes first
    href: z.string().default('#'),
    links: z.array(z.object({ label: z.string(), href: z.string() })).default([]),
  }),
});

export const collections = { posts, projects };
