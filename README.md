# Bot Mod Report

Aplicativo Devvit que consulta feeds RSS de podcasts de tecnologia e publica um
relatório semanal no subreddit configurado.

## Funcionamento

O Devvit executa a tarefa `weekly_podcast_report` definida no `devvit.json`. A expressão
cron atual, `0 0 * * 3`, agenda a publicação para toda quarta-feira à meia-noite
(confirme o fuso horário aplicado pela plataforma antes do lançamento).

Quando a tarefa roda, o endpoint interno
`/internal/scheduler/weekly-podcast-report` consulta os feeds RSS, seleciona os
episódios publicados nos últimos 30 dias e chama `reddit.submitPost()` para criar
um post de texto no subreddit configurado.

Não há menus nem formulários de moderação: o aplicativo é exclusivamente um
agendador de posts.

## Configuração

| Variável | Padrão | Uso |
| --- | --- | --- |
| `TARGET_SUBREDDIT` | `bot_mod_report_dev` | Subreddit de destino, sem `r/`. |
| `POST_FLAIR_ID` | — | ID da flair de post, se o subreddit a exigir. |
| `POST_FLAIR_TEXT` | — | Texto da flair de post, se necessário. |

Para alterar dia ou horário, edite `scheduler.tasks.weekly_podcast_report.cron` em
`devvit.json`.

## Desenvolvimento

```bash
npm install
npm run dev
```

Use `GET /api/test/weekly-podcast-report` para consultar os feeds e publicar
imediatamente o relatório no ambiente de desenvolvimento. O app precisa da
permissão HTTP para os domínios dos feeds, já declarados no `devvit.json`.

Para revisar o relatório mensal sem publicar, use
`GET /api/preview/monthly-moderation-report`. Esse endpoint consulta o log de
moderação e retorna o título, o Markdown e a quantidade de ações encontradas;
ele nunca chama a API de publicação.

O agendamento mensal está temporariamente desativado até a validação do
relatório. Depois da aprovação, adicione novamente em `devvit.json`:

```json
"monthly_moderation_report": {
  "endpoint": "/internal/scheduler/monthly-moderation-report",
  "cron": "0 21 * * *"
}
```

## Verificações e deploy

```bash
npm run type-check
npm run lint
npm run deploy
```

O app precisa da permissão `reddit` e a conta do aplicativo precisa poder criar
posts no subreddit de destino.

## Fetch Domains

This app fetches podcast RSS feeds from the following domains:

| Domain                 | Why it is needed                                                                                                                                                     |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `anchor.fm`            | Hosts RSS feeds for several podcasts monitored by the app, including Lambda3, IA sob controle, Compilado do Código Fonte TV, DevNaEstrada, DioCast and Data Hackers. |
| `feeds.buzzsprout.com` | Hosts the RSS feed for the Totvs Developers podcast, which is monitored by the app.                                                                                  |
| `hipsters.tech`        | Hosts the RSS feed for the Hipsters Ponto Tech podcast, which is monitored by the app.                                                                               |
| `feed.podbean.com`     | Hosts the RSS feed for the Pizza de Dados podcast, which is monitored by the app.                                                                                    |