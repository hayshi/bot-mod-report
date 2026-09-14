import { XMLParser } from 'fast-xml-parser';
import { reddit } from '@devvit/web/server';
import {
  EPISODE_MAX_AGE_HOURS,
  PODCAST_FEEDS,
  PODCAST_POST,
} from './config';

type XmlObject = Record<string, unknown>;

type Episode = {
  podcast: string;
  title: string;
  link: string;
};

const xmlParser = new XMLParser({
  ignoreAttributes: false,
  attributeNamePrefix: '@_',
  trimValues: true,
});

const asObject = (value: unknown): XmlObject | undefined =>
  typeof value === 'object' && value !== null && !Array.isArray(value)
    ? (value as XmlObject)
    : undefined;

const asArray = (value: unknown): unknown[] =>
  Array.isArray(value) ? value : value === undefined ? [] : [value];

const textValue = (value: unknown): string | undefined =>
  typeof value === 'string' || typeof value === 'number'
    ? String(value).trim()
    : undefined;

const field = (item: XmlObject, name: string): string | undefined =>
  textValue(item[name]);

function entryLink(item: XmlObject): string | undefined {
  const directLink = field(item, 'link');
  if (directLink) return directLink;

  for (const link of asArray(item.link)) {
    const attributes = asObject(link);
    const href = attributes && textValue(attributes['@_href']);
    if (href) return href;
  }

  return undefined;
}

function isRecentEpisode(date: string): boolean {
  const publishedAt = Date.parse(date);
  return !Number.isNaN(publishedAt) && Date.now() - publishedAt <= EPISODE_MAX_AGE_HOURS * 60 * 60 * 1000;
}

function parseEpisodes(podcast: string, xml: string): Episode[] {
  const document = asObject(xmlParser.parse(xml));
  const rss = document && asObject(document.rss);
  const channel = rss && asObject(rss.channel);
  const atomFeed = document && asObject(document.feed);

  return asArray(channel?.item ?? atomFeed?.entry).flatMap((entry) => {
    const item = asObject(entry);
    if (!item) return [];

    const title = field(item, 'title');
    const link = entryLink(item);
    const published = field(item, 'pubDate') ?? field(item, 'published') ?? field(item, 'updated');
    return title && link && published && isRecentEpisode(published)
      ? [{ podcast, title, link }]
      : [];
  });
}

async function fetchPodcastEpisodes(podcast: string, feedUrl: string): Promise<Episode[]> {
  console.info(`Checking podcast feed: ${podcast}`);
  const response = await fetch(feedUrl);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return parseEpisodes(podcast, await response.text());
}

async function getRecentEpisodes(): Promise<Episode[]> {
  const feeds = Object.entries(PODCAST_FEEDS);
  const results = await Promise.allSettled(
    feeds.map(([podcast, feedUrl]) => fetchPodcastEpisodes(podcast, feedUrl))
  );
  const episodes: Episode[] = [];
  let failedFeeds = 0;

  for (const [index, result] of results.entries()) {
    if (result.status === 'fulfilled') {
      episodes.push(...result.value);
    } else {
      failedFeeds += 1;
      console.error(`Could not read podcast feed ${feeds[index]?.[0]}`, result.reason);
    }
  }

  console.info(`Podcast scan complete: ${episodes.length} recent episode(s), ${failedFeeds} failed feed(s).`);
  return episodes;
}

function postBody(episodes: Episode[]): string {
  const episodeList = episodes.map((episode) => `* [${episode.podcast}] [${episode.title}](${episode.link})`).join('\n');
  const podcastNames = Object.keys(PODCAST_FEEDS).join(', ');
  const postedAt = new Intl.DateTimeFormat('pt-BR', { dateStyle: 'short', timeStyle: 'short', timeZone: 'America/Sao_Paulo' }).format(new Date());

  return `Confira os episódios mais recentes dos principais podcasts de tecnologia:

Fiquem à vontade para comentar, levantar pontos que chamaram atenção ou compartilhar experiências.

---

${episodeList}

*Sintam-se à vontade para sugerir novos podcasts que possamos monitorar. Atualmente, nossa lista inclui: ${podcastNames}.*

*Postado automaticamente • ${postedAt}*`;
}

export async function publishWeeklyPodcastReport() {
  const episodes = await getRecentEpisodes();
  if (episodes.length === 0) {
    console.info('No recent podcast episodes found; no post will be created.');
    return { success: true, posted: false } as const;
  }

  const title = `[Moderação] Podcasts de Tech nesta Semana - ${episodes.length} novos episódios!`;
  try {
    const post = await reddit.submitPost({
      subredditName: PODCAST_POST.subreddit,
      title,
      text: postBody(episodes),
      ...(PODCAST_POST.flairId ? { flairId: PODCAST_POST.flairId } : {}),
      ...(PODCAST_POST.flairText ? { flairText: PODCAST_POST.flairText } : {}),
    });
    console.info(`Podcast report submitted: ${post.url}`);
    return { success: true, posted: true } as const;
  } catch (error: unknown) {
    console.error('Failed to submit podcast report', error);
    return { success: false, posted: false, error: String(error) } as const;
  }
}
