import { Hono } from 'hono';
import { publishWeeklyPodcastReport } from '../podcasts/publisher';

export const api = new Hono();

// Manual test endpoint for the configured weekly podcast report.
api.get('/test/weekly-podcast-report', async (c) => {
  const result = await publishWeeklyPodcastReport();

  return c.json(
    { status: result.success ? 'ok' : 'error', error: result.error ?? null },
    result.success ? 200 : 500
  );
});
