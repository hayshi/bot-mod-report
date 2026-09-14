import { Hono } from 'hono';
import type { TaskRequest, TaskResponse } from '@devvit/web/server';
import { publishWeeklyPodcastReport } from '../podcasts/publisher';

export const scheduler = new Hono();

scheduler.post('/weekly-podcast-report', async (c) => {
  await c.req.json<TaskRequest>();
  console.info(`Starting weekly podcast report at ${new Date().toISOString()}`);
  const result = await publishWeeklyPodcastReport();

  return c.json<TaskResponse>(
    { status: result.success ? 'ok' : 'error' },
    result.success ? 200 : 500
  );
});
