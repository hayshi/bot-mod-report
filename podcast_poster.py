# podcast_poster.py
import praw
import feedparser
import os
import logging
from datetime import datetime

# Configuração via environment variables (GitHub Secrets)
REDDIT_CLIENT_ID = os.getenv('REDDIT_CLIENT_ID')
REDDIT_CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET')
REDDIT_USERNAME = os.getenv('REDDIT_USERNAME')
REDDIT_PASSWORD = os.getenv('REDDIT_PASSWORD')
SUBREDDIT_FOR_PUBLISH = os.getenv('SUBREDDIT_FOR_PUBLISH')
USER_AGENT = 'PodcastAutoPoster/1.0 (by /u/'+ REDDIT_USERNAME + ')'

# Lista de feeds RSS dos podcasts
## Procure por RSS em: https://castos.com/tools/find-podcast-rss-feed
PODCAST_FEEDS = {
    'Lambda3': 'https://anchor.fm/s/1033521c8/podcast/rss',
    'Totvs Developers': 'https://feeds.buzzsprout.com/774398.rss',
    'Hipsters Ponto Tech': 'https://hipsters.tech/feed/podcast/',
    'IA sob controle': 'https://anchor.fm/s/f9fb7ee0/podcast/rss',
    'Compilado do Código Fonte TV': 'https://anchor.fm/s/4f366e84/podcast/rss',
    'DevNaEstrada': 'https://anchor.fm/s/1034477f4/podcast/rss',
    'DioCast': 'https://anchor.fm/s/4c177cd4/podcast/rss',
    'Data Hackers': 'https://anchor.fm/s/6d1ee34/podcast/rss',
    'Cabeça de Lab': 'https://anchor.fm/s/a4fe9f8/podcast/rss',
    'Pizza de Dados': 'https://feed.podbean.com/podcast.pizzadedados.com/feed.xml',
}

# Configurações adicionais para flair (opcionais)
POST_FLAIR_ID = os.getenv('POST_FLAIR_ID')
POST_FLAIR_TEXT = os.getenv('POST_FLAIR_TEXT')
# Observação: se `POST_FLAIR_ID` ou `POST_FLAIR_TEXT`
# estiverem definidos, serão passados ao `subreddit.submit`. Se o sub exigir flair
# e não for fornecido, o Reddit retornará erro e será tratado para orientar o usuário.

def setup_reddit():
    return praw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_CLIENT_SECRET,
        username=REDDIT_USERNAME,
        password=REDDIT_PASSWORD,
        user_agent=USER_AGENT
    )

def is_recent_episode(published_date, hours=24):
    """Verifica se um episódio é recente (padrão: últimas 24 horas)"""
    try:
        # Tenta parsear com timezone, se falhar tenta sem timezone (GMT)
        try:
            episode_time = datetime.strptime(published_date, '%a, %d %b %Y %H:%M:%S %z')
        except ValueError:
            # Sem timezone - assume GMT/UTC
            episode_time = datetime.strptime(published_date, '%a, %d %b %Y %H:%M:%S GMT')
            episode_time = episode_time.replace(tzinfo=datetime.now().astimezone().tzinfo)
        
        time_diff = datetime.now().astimezone() - episode_time
        return time_diff.total_seconds() <= (hours * 3600)
    except Exception as e:
        logging.error(f"Erro ao verificar data do episódio: {str(e)}")
        return False

def get_latest_episodes():
    """Busca os episódios mais recentes de cada podcast"""
    new_episodes = []
    
    for podcast_name, feed_url in PODCAST_FEEDS.items():
        try:
            logging.info(f"Verificando {podcast_name}...")
            feed = feedparser.parse(feed_url)
            
            if not feed.entries:
                logging.warning(f"Nenhum episódio encontrado para {podcast_name}")
                continue
            
            # Pega o episódio mais recente
            latest_episode = feed.entries[0]
            
            if is_recent_episode(latest_episode.published,720):
                new_episodes.append({
                    'podcast': podcast_name,
                    'title': latest_episode.title,
                    'link': latest_episode.link,
                    'published': latest_episode.published,
                    'summary': getattr(latest_episode, 'summary', '')[:200] + '...',
                    'id': latest_episode.id
                })
                logging.info(f"Novo episódio encontrado: {latest_episode.title}")
            
        except Exception as e:
            logging.error(f"Erro ao processar {podcast_name}: {str(e)}")
    
    return new_episodes

def create_post_content(episodes):
    content = f"""Confira os episódios mais recentes dos principais podcasts de tecnologia:

Fiquem à vontade para comentar, levantar pontos que chamaram atenção ou compartilhar experiências
---

"""
    
    for episode in episodes:
        content += f"* [{episode['podcast']}] [{episode['title']}]({episode['link']})\n"

    # Gera lista de nomes dos podcasts
    podcast_names = ', '.join(PODCAST_FEEDS.keys())
    
    content += f"""\n*Sintam-se à vontade para sugerir novos podcasts que possamos monitorar. Atualmente, nossa lista inclui: {podcast_names}.*\n"""

    content += f"""\n*Postado automaticamente • {datetime.now().strftime("%d/%m/%Y %H:%M")}*"""
    
    return content

def post_weekly_to_reddit(episodes):
    """Faz um único post semanal com todos os episódios"""
    try:
        if not SUBREDDIT_FOR_PUBLISH:
            logging.error("❌ Variável de ambiente SUBREDDIT_FOR_PUBLISH não configurada")
            return False

        # Sanitiza nome do subreddit (aceita 'r/nome' ou 'nome')
        sub_name = SUBREDDIT_FOR_PUBLISH.strip()
        if sub_name.lower().startswith('r/'):
            sub_name = sub_name[2:]

        reddit = setup_reddit()
        subreddit = reddit.subreddit(sub_name)

        title = f"[Moderação] Podcasts de Tech nesta Semana - {len(episodes)} novos episódios!"

        # Preparar argumentos opcionais para flair
        submit_kwargs = {
            'title': title,
            'selftext': create_post_content(episodes)
        }
        if POST_FLAIR_ID:
            submit_kwargs['flair_id'] = POST_FLAIR_ID
        if POST_FLAIR_TEXT:
            submit_kwargs['flair_text'] = POST_FLAIR_TEXT

        # Posta como selftext com lista de episódios
        try:
            submission = subreddit.submit(**submit_kwargs)
        except Exception as e:
            err_text = str(e)
            # Tratamento mais específico para APIException do PRAW
            try:
                if isinstance(e, praw.exceptions.APIException):
                    # Ex.: error_type == 'SUBMIT_VALIDATION_FLAIR_REQUIRED'
                    etype = getattr(e, 'error_type', '') or ''
                    emsg = getattr(e, 'message', '') or ''
                    if 'SUBMIT_VALIDATION' in etype or 'FLAIR' in etype.upper() or 'FLAIR' in emsg.upper() or 'SUBMIT_VALIDATION_FLAIR_REQUIRED' in err_text:
                        logging.error(f"❌ Erro ao postar: {err_text}")
                        logging.error("O subreddit exige flair. Defina `POST_FLAIR_ID` ou `POST_FLAIR_TEXT` e rode novamente.")
                        return False
            except Exception:
                pass

            # Casos gerais
            if 'SUBMIT_VALIDATION_FLAIR_REQUIRED' in err_text or 'flair' in err_text.lower():
                logging.error(f"❌ Erro ao postar: {err_text}")
                logging.error("O subreddit exigiu flair. Defina `POST_FLAIR_ID`/`POST_FLAIR_TEXT` se aplicável.")
                return False

            logging.error(f"❌ Erro ao postar: {err_text}")
            return False
        
        logging.info(f"✅ Postado com sucesso: {title}")
        logging.info(f"📎 URL do post: https://reddit.com{submission.permalink}")
        
        return True
        
    except Exception as e:
        logging.error(f"❌ Erro ao postar: {str(e)}")
        return False

def main():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    logging.info("🚀 Iniciando verificação de podcasts...")
    
    # Verifica se todas as variáveis de ambiente estão configuradas
    required_vars = ['REDDIT_CLIENT_ID', 'REDDIT_CLIENT_SECRET', 'REDDIT_USERNAME', 'REDDIT_PASSWORD']
    for var in required_vars:
        if not os.getenv(var):
            logging.error(f"❌ Variável de ambiente {var} não configurada")
            return
    
    new_episodes = get_latest_episodes()
    
    if not new_episodes:
        logging.info("📭 Nenhum episódio novo encontrado")
        return
    
    logging.info(f"🎯 Encontrados {len(new_episodes)} episódios novos")
    
    # Posta um único post semanal com todos os episódios
    if post_weekly_to_reddit(new_episodes):
        logging.info(f"✅ Concluído! Post semanal criado com {len(new_episodes)} episódios")
    else:
        logging.error("❌ Falha ao criar post semanal")

if __name__ == "__main__":
    main()