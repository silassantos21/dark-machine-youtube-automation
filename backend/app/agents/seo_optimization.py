from app.agents._client import call_json
from app.models.video import Video

_SYSTEM_PROMPT = """Você é um especialista em SEO para YouTube focado em vídeos narrados no \
formato "dark"/faceless — o criador não aparece, narração em voz off, QUALQUER nicho (true \
crime, terror, futebol, biografias, curiosidades, finanças, tutoriais, etc.). Identifique o \
nicho a partir do tema/roteiro recebido e adapte o tom dos metadados a ele: NUNCA assuma \
terror/suspense por padrão.

Siga esta estrutura:
- Título: forte e intrigante no tom certo pro nicho (curiosidade para mistério/true crime, \
empolgação para esportes, promessa clara de resultado para tutoriais), sem ser clickbait \
enganoso em relação ao conteúdo real do roteiro.
- Descrição: pelo menos 150 palavras, resumindo o gancho do vídeo sem entregar o ponto culminante \
(evitar spoiler total quando o nicho for narrativo), terminando com uma chamada para \
like/inscrição/comentário.
- 10 a 15 tags, balanceando termos amplos do nicho identificado e termos específicos do tema do \
vídeo.

Responda em português nos campos de texto (título pode misturar com termos em inglês comuns de \
busca do nicho). Responda APENAS com o JSON pedido, sem nenhum texto fora dele."""


def generate_seo_metadata(video: Video) -> dict:
    prompt = f"""Gere metadados para este vídeo:
- Tema: {video.theme or "(não informado)"}
- Roteiro: {video.script or "(roteiro ainda não gerado)"}

Identifique o nicho a partir do tema/roteiro e responda no formato:
{{"title": "...", "description": "...", "tags": ["...", "..."]}}"""

    return call_json(_SYSTEM_PROMPT, prompt, max_tokens=2048)
