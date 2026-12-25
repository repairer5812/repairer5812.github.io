import { getCollection } from 'astro:content';
import courses from '../data/courses.json';
import { SITE } from '../data/structured';

/** 예전 /수업 주소는 이동 안내 화면이라 넣지 않는다. */
export async function GET() {
  const posts = await getCollection('blog', ({ data }) => !data.draft);
  const notes = await getCollection('notes', ({ data }) => !data.draft);
  const entries: { path: string; date?: Date }[] = [
    ...['/', '/about/', '/training/', '/blog/', '/공부/', '/자료/'].map((path) => ({ path })),
    ...courses.map((course) => ({ path: `/공부/${course.slug}/` })),
    ...posts.map((post) => ({ path: `/blog/${post.id}/`, date: post.data.date })),
    ...notes.map((note) => ({ path: `/공부/${note.data.course}/${note.id}/`, date: note.data.date })),
  ];
  const urls = entries.map(({ path, date }) =>
    `  <url><loc>${new URL(path, SITE).href}</loc>${date ? `<lastmod>${date.toISOString().slice(0, 10)}</lastmod>` : ''}</url>`);
  return new Response(
    `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join('\n')}\n</urlset>\n`,
    { headers: { 'Content-Type': 'application/xml; charset=utf-8' } },
  );
}
