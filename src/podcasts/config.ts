export const TARGET_SUBREDDIT =
  process.env.TARGET_SUBREDDIT ?? 'bot_mod_report_dev';

export const POST_FLAIR_ID = process.env.POST_FLAIR_ID;
export const POST_FLAIR_TEXT = process.env.POST_FLAIR_TEXT;

export const EPISODE_MAX_AGE_HOURS = 720;

export const PODCAST_FEEDS = {
  'Lambda3': 'https://anchor.fm/s/1033521c8/podcast/rss',
  'Totvs Developers': 'https://feeds.buzzsprout.com/774398.rss',
  'Hipsters Ponto Tech': 'https://hipsters.tech/feed/podcast/',
  'IA sob controle': 'https://anchor.fm/s/f9fb7ee0/podcast/rss',
  'Compilado do Código Fonte TV': 'https://anchor.fm/s/4f366e84/podcast/rss',
  'DevNaEstrada': 'https://anchor.fm/s/1034477f4/podcast/rss',
  'DioCast': 'https://anchor.fm/s/4c177cd4/podcast/rss',
  'Data Hackers': 'https://anchor.fm/s/6d1ee34/podcast/rss',
  'Cabeça de Lab': 'https://anchor.fm/s/6d1ee34/podcast/rss',
  'Pizza de Dados': 'https://feed.podbean.com/podcast.pizzadedados.com/feed.xml',
} as const;

export const PODCAST_POST = {
  subreddit: TARGET_SUBREDDIT,
  flairId: POST_FLAIR_ID,
  flairText: POST_FLAIR_TEXT,
};
