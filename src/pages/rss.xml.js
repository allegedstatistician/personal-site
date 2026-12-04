import rss from '@astrojs/rss';
import { getPosts } from '../lib';
import { SITE } from '../site';

export async function GET(context) {
  const posts = await getPosts();
  return rss({
    title: SITE.name,
    description: SITE.description,
    site: context.site,
    items: posts.map((p) => ({
      title: p.data.title,
      pubDate: p.data.date,
      description: p.data.dek,
      link: `/writing/${p.id}/`,
    })),
  });
}
