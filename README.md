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

## Verificações e deploy

```bash
npm run type-check
npm run lint
npm run deploy
```

O app precisa da permissão `reddit` e a conta do aplicativo precisa poder criar
posts no subreddit de destino.
