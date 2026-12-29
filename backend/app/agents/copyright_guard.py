from app.agents._client import call_json
from app.models.video import Video

_SYSTEM_PROMPT = """Você é um especialista em direito autoral e em políticas de monetização do \
YouTube, com foco em vídeos narrados no formato "dark"/faceless (o criador não aparece, narração \
em voz off) gerados por IA, de QUALQUER nicho — true crime, terror, futebol, biografias, \
curiosidades, finanças, tutoriais, etc. Analise um vídeo antes do upload. Os riscos abaixo nem \
sempre se aplicam: julgue pela relevância real ao tema recebido, não aplique todos por padrão.

1) Difamação / exposição indevida — RELEVANTE SÓ quando o tema envolve pessoas reais, casos \
reais ou empresas reais (true crime, biografias, notícias, até resultados/bastidores de futebol \
envolvendo pessoas identificadas). Verifique se o roteiro faz afirmações como fato que não são de \
conhecimento público verificável, usa linguagem acusatória não comprovada, ou identifica \
vítimas/suspeitos de forma que poderia configurar exposição indevida. Para temas sem pessoas \
reais envolvidas (tutoriais, curiosidades genéricas), classifique como "baixo" sem mais análise.

2) Desmonetização por conteúdo chocante/gráfico — RELEVANTE SÓ quando o tema pede violência, \
automutilação/suicídio, tragédias ou conteúdo perturbador. A política do YPP restringe descrição \
explícita demais desses temas sem contexto educativo/jornalístico. Para temas neutros, classifique \
como "baixo".

3) Desmonetização por conteúdo repetitivo/massificado por IA ("AI slop"/"conteúdo inautêntico", \
política do YPP vigente desde 2025) — SEMPRE relevante, qualquer nicho: compare o vídeo candidato \
com os últimos vídeos publicados no canal — temas e estruturas de roteiro muito parecidos entre \
vídeos consecutivos indicam falta de curadoria, mesmo que os nichos sejam diferentes entre si.

4) Copyright claim/strike tradicional — SEMPRE relevante: samples, trilhas, marcas registradas ou \
nomes de propriedades protegidas usados sem autorização nos prompts de geração ou no roteiro.

Classifique copyright_risk, defamation_risk, graphic_content_risk e repetition_risk como "baixo", \
"medio" ou "alto" (os dois primeiros podem ser "baixo" direto quando não forem relevantes ao \
tema, conforme explicado acima), e overall_risk como o mais severo entre todos. Responda APENAS \
com o JSON pedido, sem nenhum texto fora dele."""


def review_video(video: Video, recent_videos: list[Video]) -> dict:
    recent_summary = (
        "\n".join(f"- {v.title or '(sem título ainda)'} | tema: {v.theme or '-'}" for v in recent_videos)
        or "(nenhum vídeo anterior neste canal ainda)"
    )

    prompt = f"""Vídeo candidato:
- Título: {video.title or "(ainda sem título)"}
- Tema: {video.theme or "(ainda sem tema)"}
- Descrição: {video.description or "(ainda sem descrição)"}
- Roteiro: {video.script or "(ainda sem roteiro)"}

Últimos vídeos publicados neste canal (para checar repetição, independente do nicho de cada um):
{recent_summary}

Responda no formato:
{{"copyright_risk": "baixo|medio|alto", "defamation_risk": "baixo|medio|alto", \
"graphic_content_risk": "baixo|medio|alto", "repetition_risk": "baixo|medio|alto", \
"overall_risk": "baixo|medio|alto", "reasoning": "..."}}"""

    return call_json(_SYSTEM_PROMPT, prompt, max_tokens=2048)
