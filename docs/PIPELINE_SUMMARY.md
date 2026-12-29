# Resumo Técnico da Pipeline — Dark Machine

> Este documento descreve como o pipeline de geração de vídeo funciona **hoje**, no backend (`backend/app/`). É material de referência para quem for ajudar a planejar conteúdo (roteiro, visual, SEO) sem acesso direto ao código — por exemplo, um assistente de IA externo (ChatGPT) usado para desenvolver o conteúdo de cada tema antes de ele entrar na pipeline real.

## 1. O que é um vídeo "dark" neste projeto

"Dark" é um **formato**, não um gênero: vídeo narrado em voz off, sem o criador aparecer em câmera, onde o visual é apoio (imagens estáticas com leve movimento de câmera), nunca o foco. O **tema é livre** — true crime, terror, futebol, biografias, curiosidades, finanças, tutoriais, infantil, o que for. Cada vídeo tem seu próprio tema e, portanto, seu próprio nicho, tom e estilo visual — não existe uma identidade fixa de canal.

## 2. Modelo de dados por vídeo

- **Video**: `theme`, `title`, `description`, `script` (roteiro completo em markdown), `thumbnail_prompt`, `thumbnail_filename`, `music_prompt` (ver sentinela abaixo), `storage_url` (key no R2, bucket privado), `duration_seconds`, `copyright_risk`/`copyright_notes`, `status`.
- **Scene** (um por bloco narrativo, em ordem): `narration_text`, `visual_prompt`, `duration_seconds`, `image_filename`, `audio_filename`, `clip_filename`.
- **`music_prompt` tem 3 estados**: `None` = sem trilha de fundo; `""` (string vazia) = quer trilha, mas deixa a IA escolher o estilo pelo nicho detectado no tema; qualquer outro texto = prompt explícito do usuário, nunca sobrescrito pela pipeline.

## 3. Etapas da pipeline (`backend/app/tasks/pipeline.py`)

1. **Roteiro** (`generate_script_task`) — `ScriptWriterAgent` (Claude) identifica o nicho a partir do tema e escreve o roteiro completo em 4 blocos (gancho → desenvolvimento → ponto culminante → encerramento com CTA), dividido em 8–16 cenas, cada uma com `narration_text` (PT-BR) e um `visual_prompt` bruto (inglês). Também sugere `suggested_music_prompt` (estilo de trilha coerente com o nicho).
2. **Direção visual** (mesma task) — `VisualDirectorAgent` (Claude) recebe os `visual_prompt` brutos e o tema, escolhe **um** estilo visual coerente (paleta, tipo de render, "sensação de mundo") e aplica a todas as cenas, reforçando: sem texto na imagem, sem rostos reais identificáveis, 16:9. Gera também o `thumbnail_prompt`.
3. **Checkpoint de aprovação** — depois dessas duas etapas (que usam só a API da Claude, custo baixo), o vídeo entra em `AWAITING_SCRIPT_APPROVAL` e **a pipeline para**. As etapas seguintes custam dinheiro de verdade (TTS, geração de imagem, música) e só rodam quando alguém chamar `POST /videos/{id}/approve-script` — existe justamente para poder revisar/corrigir o roteiro antes de gastar nas etapas pagas.
4. **Narração por cena** (`generate_scene_narration_task`) — TTS via Replicate (modelo Kokoro-82M, um fork comunitário, **ainda não validado ao vivo** — se não funcionar, a alternativa é `lucataco/xtts-v2`, mais caro mas maduro). ⚠️ *Observação para quem for revisar roteiros*: a voz configurada hoje (`am_adam`) é em **inglês americano**, mas o roteiro é escrito em português — isso é uma inconsistência conhecida do setup atual, ainda não corrigida.
5. **Visual por cena** (`generate_scene_visuals_task`) — imagem estática via FLUX (`black-forest-labs/flux-schnell`, 16:9) para cada cena, depois animada com zoom lento constante ("Ken Burns", zoom até 1.1x) via FFmpeg, **na duração exata do áudio de narração daquela cena** (por isso a narração roda antes do visual).
6. **Trilha de fundo** (`generate_background_music_task`) — opcional (MusicGen via Replicate), só roda se `music_prompt` estiver preenchido.
7. **Montagem** (`assemble_video_task`) — cada cena: fade in/out curto (0.4s, imagem e áudio) juntando clipe mudo + narração; depois concatenação sequencial de todas as cenas (ffmpeg concat demuxer); se houver trilha, ela é misturada por baixo da narração a -22dB com loudnorm final. Upload do resultado final para Cloudflare R2 (bucket privado).
8. **Thumbnail** (`generate_thumbnail_task`) — imagem estática única via FLUX a partir do `thumbnail_prompt`, sem animação.
9. **SEO** (`generate_seo_metadata_task`) — `SEOOptimizationAgent` (Claude) gera título, descrição (150+ palavras, sem spoiler do clímax) e 10–15 tags adaptados ao nicho. ⚠️ *Gap conhecido*: as `tags` geradas não são persistidas hoje — só `title` e `description` são salvos no Video (não existe campo de tags no model ainda).
10. **Checagem de risco** (`copyright_check_task`) — `CopyrightGuardAgent` (Claude) avalia 4 dimensões: difamação (só relevante com pessoas/casos reais), conteúdo chocante/gráfico (só relevante com violência/tragédia), repetição (sempre relevante — compara com os últimos vídeos do canal, mesmo que de nichos diferentes), copyright tradicional (sempre relevante). Risco geral "alto" marca o vídeo como `FAILED` para revisão manual; caso contrário vai para `UPLOADING` (o upload real ao YouTube ainda não está encadeado — é feito manualmente por enquanto).

## 4. Decisões de design relevantes (e por quê)

- **Agnóstico de nicho por design**: os 4 agentes de IA (roteiro, visual, SEO, copyright) explicitamente não assumem terror/true crime como padrão — cada um identifica o nicho a partir do tema recebido e adapta tom/estilo/regras de risco a ele. Regras como difamação e conteúdo chocante só entram em jogo quando o tema realmente as torna relevantes.
- **Ken Burns em vez de vídeo gerado**: imagem estática + zoom lento é muito mais barato que gerar vídeo real por cena, e funciona bem para o ritmo de um vídeo narrado.
- **Fade em vez de crossfade real** entre cenas: mais simples e robusto de acertar via FFmpeg do que um `xfade` encadeado entre N clipes de duração variável; o efeito percebido (transição suave) é equivalente para este formato.
- **Checkpoint de aprovação do roteiro**: as duas primeiras etapas (roteiro + direção visual) usam só a API da Claude (custo baixo, ~US$0,05–0,10/vídeo); as etapas seguintes (TTS, FLUX por cena, MusicGen) custam mais e rodam várias vezes sobre conteúdo gerado. Por isso a pipeline trava esperando aprovação explícita antes de gastar nessas etapas — evita pagar de novo por testes que seriam descartados.

## 5. O que ainda NÃO existe

- Upload automático ao YouTube (fica travado em `UPLOADING`, aguardando ação manual).
- Persistência das tags de SEO geradas.
- Validação ao vivo do TTS (Kokoro-82M) e correção do idioma da voz.
- Qualquer edição de vídeo além de corte sequencial de cenas (sem efeitos de transição além do fade, sem texto/legendas na tela).
