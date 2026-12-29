# SPRINTS.md — Rastreamento de Desenvolvimento — Dark Machine

> Documento vivo de execução. [docs/04_TIMELINE.md](docs/04_TIMELINE.md) é a estimativa original (congelada); este arquivo é atualizado conforme o desenvolvimento avança — marque os checkboxes, ajuste status e registre desvios na seção final.

## Como usar

- Cada Sprint corresponde a uma Fase do cronograma original.
- Marque `[x]` conforme cada tarefa é concluída. Um sprint só fecha quando todos os itens de **Definição de Pronto** estiverem satisfeitos, não só as tarefas.
- Se uma tarefa mudar de escopo, não apague o histórico: risque com `~~texto~~` e anote o motivo em "Registro de Decisões" no final do arquivo.
- Status possíveis por sprint: 🔲 Não iniciado · 🔶 Em andamento · ✅ Concluído · ⛔ Bloqueado

## Pré-requisitos externos (bloqueios conhecidos)

Nenhum código depende disso para começar, mas os itens abaixo bloqueiam tarefas específicas quando chegar a hora — vale providenciar com antecedência:

- [x] Projeto no Google Cloud Console com YouTube Data API v3 + YouTube Analytics API ativadas (bloqueia Sprint 1)
- [x] Chave de API da Anthropic (bloqueia os 4 agentes, usado a partir do Sprint 2)
- [x] ~~Conta Suno AI em plano comercial/Premier~~ — não é mais necessário, Suno não tem API pública; provedor musical definido é o MusicGen via Replicate (ver Registro de Decisões, 04/08/2026)
- [x] Conta Replicate (token gerado, falta preencher no `.env`)
- [x] Bucket Cloudflare R2 (credenciais geradas, falta preencher no `.env`)
- [ ] Conta Railway e conta Vercel para deploy (bloqueia Sprint 1)
- [ ] Canal do YouTube já criado, com billing ativado no projeto GCP associado (premissa do cronograma original)

---

## Sprint 1 — Fundação e Infraestrutura

`12 dias · 48h` · Status: 🔲 Não iniciado

### Tarefas

- [x] Setup do repositório monorepo com estrutura frontend/backend/workers
- [x] Configuração do ambiente Docker para desenvolvimento local (PostgreSQL, Redis, Celery)
- [ ] Deploy inicial no Railway (backend + Redis) e Vercel (frontend)
- [x] Configuração do projeto no Google Cloud Console e ativação de YouTube Data API v3 e Analytics API
- [x] Implementação do fluxo OAuth2 Google com NextAuth.js para autorização do canal YouTube (scopes + `access_type=offline` + persistência do refresh token via `POST /api/v1/channels/connect`)
- [x] Schema do banco de dados: tabelas `videos`, `channels`, `tasks`, `metrics`, `analytics_snapshots`
- [ ] Configuração do Cloudflare R2 para armazenamento temporário de vídeos — credenciais obtidas, falta a integração no código (troca do `storage_url` local pela URL do R2 em `assemble_video_task`)
- [ ] Setup do Sentry e Flower para monitoramento

### Definição de Pronto

- [x] Ambiente de desenvolvimento 100% funcional com Docker Compose
- [x] Autenticação OAuth2 Google operacional com refresh token persistente
- [x] Schema PostgreSQL com todas as tabelas e migrations via Alembic
- [ ] Pipeline CI/CD GitHub Actions com deploy automático

---

## Sprint 2 — Pipeline de Geração de Conteúdo

`18 dias · 72h` · Status: 🔲 Não iniciado

### Tarefas

- [x] ~~Integração com Suno AI API~~ — descartado, sem API pública. Integração real com MusicGen via Replicate (`meta/musicgen`, versão fixa — não é modelo oficial, precisa de `owner/model:hash`) — **validada ao vivo com crédito real** (ver Registro de Decisões, 11/08/2026)
- [x] Integração com Replicate API para geração de imagens/backgrounds — FLUX Schnell (still) + loop "Ken Burns" via FFmpeg no lugar de vídeo gerado direto por IA (mais barato e confiável) — **validada ao vivo**
- [x] Implementação do worker FFmpeg: combinar áudio + visual animado em MP4, com loop (`-stream_loop`) até a duração alvo — validado com 1h real
- [x] Sistema de fila Celery com estágios encadeados: Gerar Música → Gerar Visual → Montar Vídeo → SEO → Copyright (upload fica de fora até aprovação explícita de publicar de verdade)
- [ ] Integração com YouTube Data API v3 para upload de vídeos com metadados completos
- [x] Implementação do `CopyrightGuardAgent` como step obrigatório pré-upload (checagem de similaridade com os últimos N vídeos validada em teste real — bloqueou um vídeo repetido corretamente)
- [x] Implementação do `SEOOptimizationAgent` para geração automática de título/descrição/tags
- [x] Sistema de retry automático para falhas de API com backoff exponencial
- [x] Armazenamento de logs detalhados de cada task no PostgreSQL
- [x] Upload do vídeo final para o Cloudflare R2 (armazena a key do objeto em `video.storage_url`, bucket privado — sem URL pública)

### Definição de Pronto

- [x] Pipeline end-to-end funcional: da geração musical até o vídeo final no R2 — validado com infraestrutura real (falta só o upload no YouTube, ver tarefa acima)
- [x] Worker FFmpeg gerando vídeos longos com loop de visual — validado com 1h real (mecanismo idêntico pra 8h, ver Registro de Decisões)
- [x] Agentes CopyrightGuard e SEOOptimization integrados ao pipeline
- [x] Sistema de retry e logs de erros operacional (incluindo correção do bug de status travado — ver Registro de Decisões)

---

## Sprint 3 — Dashboard e Analytics

`14 dias · 56h` · Status: 🔲 Não iniciado

### Tarefas

- [ ] Implementação do coletor de métricas: Celery Beat rodando a cada 6h para buscar YouTube Analytics
- [ ] Criação das rotas de API para exposição de métricas ao frontend
- [ ] Dashboard principal: cards de KPIs (views totais, watch time, inscritos, receita estimada)
- [ ] Gráficos de performance temporal com Recharts: views/dia, watch time/semana
- [ ] Tabela de vídeos com status (gerado, publicado, performance, erros) e ações
- [ ] Implementação do `AnalyticsInsightAgent` com relatório diário exibido no dashboard
- [ ] Fila de produção: interface para configurar próximos uploads (estilo, horário, frequência)
- [ ] Sistema de notificações in-app para alertas de copyright, erros de upload e marcos de inscritos
- [ ] Painel de configuração do canal: credenciais, limites de upload, preferências de estilo

### Definição de Pronto

- [ ] Dashboard completo com todos os KPIs e gráficos de analytics
- [ ] Relatório diário do AnalyticsInsightAgent visível no dashboard
- [ ] Interface de controle da fila de produção funcional
- [ ] Sistema de notificações e alertas operacional

---

## Sprint 4 — Direção Musical e Otimizações

`10 dias · 40h` · Status: 🔲 Não iniciado

### Tarefas

- [ ] Implementação do `MusicDirectorAgent` com análise histórica de performance
- [ ] Sistema de A/B testing de thumbnails geradas (2 variações por vídeo, metrificar CTR)
- [ ] Agendador inteligente: analisar melhores horários de publicação para o nicho Lo-Fi
- [ ] Implementação de suporte a múltiplos canais no dashboard
- [ ] Otimização da geração de vídeos longos: chunking de áudio para evitar timeout de memória
- [ ] Rate limiting das APIs externas para respeitar quotas (YouTube: 10.000 unidades/dia)
- [ ] Testes de carga na pipeline com geração simultânea de 3 vídeos
- [ ] Documentação técnica do sistema e guia de operação para o usuário

### Definição de Pronto

- [ ] MusicDirectorAgent integrado ao ciclo de geração
- [ ] Sistema de agendamento inteligente de uploads operacional
- [ ] Suporte a pelo menos 3 canais simultâneos
- [ ] Documentação completa de uso e troubleshooting

---

## Sprint 5 — Testes, QA e Go-Live

`8 dias · 28h` · Status: 🔲 Não iniciado

### Tarefas

- [ ] Testes end-to-end da pipeline completa: 5 ciclos de geração e upload reais
- [ ] Verificação dos limites de quota da YouTube Data API em uso real
- [ ] Teste de resiliência: simular falhas em cada etapa e verificar recuperação automática
- [ ] Revisão de segurança: proteção de tokens OAuth, API keys no Railway/Vercel env vars
- [ ] Configuração do UptimeRobot para alertas de downtime dos workers
- [ ] Onboarding do usuário: walkthrough guiado de configuração do primeiro canal
- [ ] Deploy final em produção com checklist de validação

### Definição de Pronto

- [ ] Relatório de testes com cobertura de cenários críticos
- [ ] Sistema em produção com primeiro canal configurado e gerando conteúdo
- [ ] Monitoramento 24/7 ativo com alertas configurados
- [ ] Guia de onboarding em português para o usuário final

---

## Registro de Decisões

_(Anotar aqui mudanças de escopo, mitigações de risco aplicadas em código, ou desvios em relação ao [docs/04_TIMELINE.md](docs/04_TIMELINE.md) original.)_

- **03/08/2026** — `CopyrightGuardAgent` teve seu escopo ampliado para também checar risco de desmonetização por conteúdo repetitivo/IA (política YPP pós set/2025). Ver risco correspondente em [docs/00_OVERVIEW.md](docs/00_OVERVIEW.md).
- **04/08/2026** — Projeto dedicado criado no Google Cloud, APIs do YouTube ativadas, cliente OAuth (Web application) configurado com app em modo Testing (conta do usuário como test user, evitando expiração do refresh token em 7 dias). Chave Anthropic e credenciais Google salvas no `.env` local. Início do scaffolding do Sprint 1.
- **04/08/2026** — Scaffolding do Sprint 1 concluído: monorepo (`frontend/` Next.js 14 + `backend/` FastAPI), `docker-compose.yml` com Postgres/Redis/worker Celery, schema inicial via Alembic (`channels`, `videos`, `tasks`, `metrics`, `analytics_snapshots`), e fluxo de login Google no NextAuth com os escopos do YouTube (`youtube.upload`, `youtube.readonly`, `yt-analytics.readonly`) e `access_type=offline` para obter refresh token. Removido o antigo diretório `src/` (stub vazio, substituído por `frontend/`/`backend/`).
- **04/08/2026** — Persistência do refresh token implementada antes do primeiro teste local: novo endpoint `POST /api/v1/channels/connect` no backend (upsert em `channels` por `google_account_email`, campo novo adicionado via migration `0002`), protegido por um segredo compartilhado (`INTERNAL_API_KEY`) verificado via header — sem isso, qualquer request anônimo poderia gravar um refresh_token arbitrário e ganhar acesso de upload ao canal. O callback `jwt` do NextAuth chama esse endpoint assim que recebe um `refresh_token` do Google, sem bloquear o login em caso de falha (só loga o erro).
- **04/08/2026** — Decisão final: MusicGen (Meta) via Replicate é o provedor musical do projeto, não mais um fallback temporário. Confirmado também que o Udio não é alternativa viável — fechou acordos de licenciamento com UMG/Warner e migrou para uma plataforma de streaming fechada, sem API nem exportação. Planejamento atualizado em cascata: [docs/00_OVERVIEW.md](docs/00_OVERVIEW.md) (funcionalidades, MVP, riscos, custo mensal), [docs/01_ARCHITECTURE.md](docs/01_ARCHITECTURE.md) e [docs/02_TECH_STACK.md](docs/02_TECH_STACK.md) (Suno AI → Replicate/MusicGen no pipeline e na tabela de stack), [docs/03_AI_AGENTS.md](docs/03_AI_AGENTS.md) (`MusicDirectorAgent` gera prompts pro MusicGen), [docs/05_COST_ANALYSIS.md](docs/05_COST_ANALYSIS.md) (custo mensal caiu de USD 85 para USD 67 — MusicGen pay-per-use é mais barato que a assinatura Premier da Suno) e [CLAUDE.md](../CLAUDE.md). Próximo passo: implementar a integração real com o Replicate (MusicGen + visual) e o Cloudflare R2, substituindo os stubs do Sprint 2.
- **04/08/2026** — Confirmado: a Suno AI não tem API pública self-service (apenas formulário de interesse para um programa de parceiros iniciais, sem data de lançamento). Isso valida o risco já documentado em [docs/00_OVERVIEW.md](docs/00_OVERVIEW.md) ("Indisponibilidade da Suno AI API... fallback para Udio API ou MusicGen"). Decisão: a etapa de geração musical do Sprint 2 começa com stub (FFmpeg gerando um tom de teste) até definirmos entre esperar aprovação da Suno, usar revendedor terceirizado, ou trocar para Udio/MusicGen — a assinatura da função (`generate_music`) foi desenhada pra trocar a implementação sem mexer no resto da pipeline.
- **04/08/2026** — Sprint 2 iniciado com o que dá pra testar sem contas novas: fila Celery de 5 estágios (`generate_music` → `generate_visual` → `assemble_video` → `seo_metadata` → `copyright_check`), com retry automático (3 tentativas, backoff exponencial) e log de cada execução em `TaskRecord`. Música e visual usam stub via FFmpeg (tom senoidal / testsrc) no lugar de Suno/Replicate; a montagem final já é real. `SEOOptimizationAgent` e `CopyrightGuardAgent` chamam o Claude de verdade. Upload real ao YouTube ficou de fora de propósito — só é acionado com aprovação explícita. Endpoints novos: `POST /api/v1/videos/produce?channel_id=` e `GET /api/v1/videos/{id}`, ambos atrás do `INTERNAL_API_KEY`.
- **04/08/2026** — Dois bugs encontrados e corrigidos durante o primeiro teste da pipeline: (1) SQLAlchemy gravava o *nome* dos enums Python (`"PENDING"`) em vez do *valor* (`"pending"`) esperado pelo tipo enum do Postgres — corrigido com um `pg_enum()` helper (`values_callable`) aplicado em `Video.status`, `Video.copyright_risk` e `TaskRecord.status`; (2) o truque de prefill do assistant pra forçar JSON não é suportado pelo `claude-sonnet-4-6` — trocado por parsing tolerante que remove cercas de markdown se vierem.
- **04/08/2026** — Pipeline testada ponta a ponta com sucesso: os 5 estágios rodaram, o `SEOOptimizationAgent` gerou título/descrição reais em português, e o `CopyrightGuardAgent` classificou corretamente um segundo vídeo de teste (prompt idêntico ao primeiro, de propósito) como risco **alto** de repetição, bloqueando a pipeline — validação real da mitigação anti-"AI slop" documentada em [docs/00_OVERVIEW.md](docs/00_OVERVIEW.md).
- **04/08/2026** — Credenciais de Replicate e Cloudflare R2 obtidas pelo usuário. Suno AI encerrada como opção — não entra mais no `.env.example` nem em nenhum pré-requisito. `.env.example` ganhou `REPLICATE_API_TOKEN` e o bloco `R2_*` (`R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME`, `R2_ENDPOINT_URL`). Assim que o `.env` local estiver preenchido, o próximo passo é implementar a chamada real ao MusicGen/Replicate (música e visual) e o upload do vídeo montado para o R2, substituindo os stubs do Sprint 2.
- **04/08/2026** — Credenciais de Replicate e R2 validadas ao vivo (token autentica, HTTP 200) e implementação real feita: `app/services/music_generation.py` (MusicGen via Replicate), `app/services/visual_generation.py` (FLUX Schnell + loop Ken Burns via FFmpeg, mais barato/confiável que vídeo gerado direto por IA), `app/services/storage.py` (upload pro R2 via boto3), `app/services/replicate_client.py` (client compartilhado). `pipeline.py` atualizado pra passar os prompts reais do vídeo e fazer upload pro R2 na montagem.
- **04/08/2026** — Dois bugs achados e corrigidos no primeiro teste real: (1) `meta/musicgen` não é um "modelo oficial" da Replicate (`is_official: false`) — chamar só com `"meta/musicgen"` (sem versão) dá 404; corrigido fixando a versão (`meta/musicgen:671ac645...`, obtida direto de `GET /v1/models/meta/musicgen`, não de busca — resultados de busca tinham hash possivelmente corrompido). FLUX Schnell é oficial, não precisou de fix. (2) Quando uma task da pipeline esgota as 3 tentativas de retry, o `TaskRecord` registrava a falha mas o `Video.status` nunca era atualizado — o vídeo ficava preso no estágio em que falhou pra sempre, sem sinal nenhum de que a pipeline morreu ali. Corrigido com um `on_failure` hook numa `PipelineTask` base class que marca `Video.status = FAILED` quando uma task falha definitivamente.
- **04/08/2026** — Teste real bloqueado por falta de crédito na conta Replicate (`402 Payment Required — Insufficient credit`, e o 429 de rate-limit anterior era sintoma do mesmo problema: sem cartão cadastrado, a Replicate reduz o rate limit E bloqueia crédito). Não é bug de código — confirmado que a referência do modelo resolve certo agora (sem 404) e que o `on_failure` funciona (vídeo marcado `failed` corretamente em vez de travar). Usuário vai cadastrar cartão em replicate.com/account/billing antes do próximo teste.
- **04/08/2026** — Teste local ponta a ponta confirmado: `docker compose up` (Postgres/Redis), backend e frontend rodando, login Google com `canalloprofiloprofi@gmail.com` (test user) completou os 3 escopos do YouTube, e o refresh token foi persistido em `channels` (id 1, `is_active=true`). Portas remapeadas nesta máquina por conflito com outros projetos locais: Postgres `5435` (era 5432), Redis `6381` (era 6379), backend `8010` (era 8000) — só afeta host, containers continuam se falando pelas portas padrão internamente. Fluxo de autenticação do Sprint 1 encerrado.
- **11/08/2026** — Crédito adicionado na conta Replicate (US$10). Primeiro teste após o crédito (`video_id=6`) avançou além do bloqueio de billing — música gerou com sucesso — mas a etapa de visual falhou 4x seguidas com `The read operation timed out`. Causa raiz: por padrão o SDK Python da Replicate segura uma única conexão HTTP bloqueada por até 60s esperando o resultado (header `Prefer: wait`, mecanismo "blocking run"); em cold start do modelo (fila/boot do worker), a resposta pode não chegar nesse intervalo e a conexão estoura — não tem relação com crédito, quota ou o código da aplicação. Corrigido em `music_generation.py` e `visual_generation.py` passando `wait=False` no `client.run()`, o que faz o SDK criar a predição e fazer polling por GETs curtos (`client.poll_interval`, 0.5s) em vez de segurar uma conexão longa — tolera qualquer duração de cold start.
- **11/08/2026** — Análise de qualidade do vídeo 7 (usuário percebeu música "no talo" e fundo sem mobilidade no final): confirmado tecnicamente via `ffprobe`/`loudnorm`/frames extraídos. Áudio: MusicGen normaliza pra ~-14 LUFS com true peak em +0.16 dBTP (estourando o teto digital) e LRA de só 3.3 LU — nível/compressão de faixa comercial, não de trilha ambiente. Visual: o incremento do zoompan em `visual_generation.py` era fixo (`0.0008`/frame), atingindo o teto de zoom (1.15x) em ~6.25s de um clipe de 30s e travando parado pelos 24s restantes (frames em 10s/20s/29s idênticos). Dois fixes aplicados: (1) `video_assembly.py` ganhou filtro `loudnorm=I=-20:TP=-1.5:LRA=11` na montagem final; (2) `visual_generation.py` passou a calcular o incremento do zoom como `0.15 / (duration_seconds * fps)`, espalhando o "Ken Burns" pela duração inteira em vez de um valor fixo. Validado em `video_id=8`: áudio final mediu -20.2 LUFS / -4.9 dBTP (dentro do alvo), e o zoom agora progride visivelmente do frame 0 ao frame 29 sem congelar.
- **11/08/2026** — Pipeline real ponta a ponta validada com sucesso pela primeira vez (`video_id=7`): MusicGen gerou áudio, FLUX Schnell + loop Ken Burns gerou o visual, FFmpeg montou o vídeo final, upload ao R2 confirmado (`videos/7/final.mp4`, 1.955.398 bytes, verificado via `head_object`), `SEOOptimizationAgent` gerou título/descrição reais em português. O `CopyrightGuardAgent` classificou o vídeo como risco alto e a pipeline terminou em `status=failed` — comportamento **correto e esperado**, não uma falha: os vídeos de teste anteriores reusaram o mesmo prompt padrão (`music_prompt`/`visual_prompt` não foram passados explicitamente ao disparar a produção), e o agente detectou a repetição corretamente, validando de novo a mitigação anti-"AI slop"/YPP em condição real. Para produção de vídeos que devem passar pelo copyright check, será necessário variar os prompts a cada disparo — isso é esperado, é o `MusicDirectorAgent` (Sprint 4) quem assume essa responsabilidade depois. Sprint 2 tecnicamente completo exceto o upload real ao YouTube (deixado de fora de propósito, aguardando aprovação explícita para ativar).
- **11/08/2026** — Implementado suporte a vídeos longos: `assemble_video()` (`video_assembly.py`) agora recebe `target_duration_seconds` e usa `-stream_loop -1` no FFmpeg pra repetir o áudio/visual curto (30s) até preencher a duração alvo (1h-8h), em vez de só combinar os dois trechos curtos com `-shortest`. `Video.duration_seconds` (coluna já existente, antes não usada) guarda esse alvo; `POST /videos/produce` ganhou o parâmetro opcional `duration_seconds` (padrão 3600 = 1h). Testado com `video_id=9` (5 min, validação rápida): duração final bateu exatamente (300.07s).
- **11/08/2026** — Teste do loop de 5 min (`video_id=9`) revelou um corte visual seco a cada 30s: o zoom "Ken Burns" ia só pra frente (1.0→1.15) e voltava abruptamente pro início a cada repetição — confirmado comparando frames em 29.9s/30.1s (zoom bem diferente entre os dois). Corrigido em `visual_generation.py`: a expressão do zoompan deixou de acumular (`zoom+incremento`) e passou a ser uma função direta do frame de saída (`on`), formando um triângulo 1.0→1.15→1.0 que termina exatamente onde começou. Revalidado com `video_id=10`: frames em 29.9s/30.1s agora praticamente idênticos, loop sem costura perceptível.
- **11/08/2026** — Duração longa validada com um vídeo real de 1h (`video_id=11`): duração final bateu exatamente (3600.07s), arquivo de ~487MB, upload ao R2 confirmado via `head_object`. Montagem completa (música + visual + loop + upload) levou ~5 min. Não foi testado literalmente até 8h nesta sessão (renderizar + subir um arquivo de ~3,9GB levaria bem mais tempo só para essa validação) — mas o mecanismo (`-stream_loop -1` + `-t target_duration_seconds`) é o mesmo pra qualquer duração, só escala linearmente em tempo de render/upload e tamanho de arquivo. Considerado validado o suficiente pra fechar a Definição de Pronto do Sprint 2; um teste real de 8h fica como item de QA do Sprint 5, não como bloqueio aqui.
- **12/08/2026** — Pesquisa sobre canais Lo-Fi 24/7 reais (Lofi Girl, Chillhop Music, The Jazz Hop Café, etc.) pra validar as escolhas técnicas do projeto: (1) still+zoom é a técnica de "nível de entrada" do gênero — canais de referência usam animação com movimento interno contínuo (chuva, partículas, luz), não zoom puro sobre imagem congelada; (2) identidade visual única e consistente (personagem ou "mundo" fixo) é a norma forte entre canais de sucesso, não variação de tema por vídeo — reforça a necessidade de calibrar o `CopyrightGuardAgent` pra distinguir variação de detalhe (bom) de repetição literal (slop); (3) nosso alvo de -20 LUFS está bem alinhado com a única fonte especializada em masterização ambient encontrada (-22 a -16 LUFS), mais conservador que o -14 LUFS "genérico" de streaming, pensado pra música em primeiro plano; (4) o fator decisivo pra loop imperceptível é movimento interno rico, não duração — sugestão de gerar múltiplas variações musicais por vídeo em vez de repetir uma única faixa de 30s por horas.
- **12/08/2026** — Usuário reportou que os fixes anteriores (crossfade qsin + reordenar scroll/crop) não resolveram nada perceptível — "o vídeo está horrível", chuva continuava subindo, transição continuava ruim. Pedido explícito de diagnóstico mais rigoroso (não mais teoria/testes sintéticos), reformulação com pesquisa de referência real, e arquitetura de "agentes especializados" em mixagem/edição com diretriz de qualidade. Retrabalho completo:
  - **Pesquisa de referência** (canais Lo-Fi/Rain/Study reais): percussão deve ficar subordinada à melodia (não é só volume — attack/transiente mais suave); EQ "warmth over clarity" (highpass ~90Hz, lowpass ~12-15kHz, dip em ~2-4kHz onde vive o "snap" do snare E a presença do piano); sidechain kick→pads pra groove, não pra silenciar bateria; canais reais tocam **playlists de faixas distintas normalizadas em LUFS**, não um clipe único esticado; e — achado mais importante — modelos de IA generativa erram fisicamente movimento de queda por causa de *data augmentation* com vídeo invertido no treino (fenômeno documentado, ex. VideoPhy-2), então a recomendação explícita da pesquisa foi usar overlay procedural determinístico em vez de depender do modelo pra "chuva caindo certo".
  - **Causa raiz real da chuva "subindo"**: NÃO era (só) a direção do meu overlay — isolei o efeito gerando um clipe só com zoom (sem overlay nenhum) e confirmei visualmente que as gotas que a própria FLUX desenha na still (`"gotas de chuva escorrendo pelo vidro"`) derivam pra cima conforme o Ken Burns dá zoom, porque o zoom radia a partir do centro do quadro e essas gotas ficam na metade de cima da imagem. `BASE_VISUAL_PROMPT` reescrito pra não pedir gotas desenhadas (janela "embaçada por umidade" em vez de "gotas escorrendo") — a chuva animada passa a vir só do overlay procedural, que é a fonte de movimento confiável.
  - **Overlay de chuva reforçado**: textura com `boxblur` vertical bem mais forte (traços alongados de verdade, não bolhas redondas — pesquisa confirmou que o "traço" visual de chuva vem do motion blur da queda, não do formato da gota), velocidade aumentada (`0.0015`→`0.004`) já que agora é a única fonte de chuva animada.
  - **Geração musical redesenhada** (`music_generation.py`): trocado concat/crossfade de 3 clipes *independentes* por **continuação real** do MusicGen (`continuation=True` + `input_audio`) — cada segmento é gerado condicionado no fim do anterior, produzindo evolução melódica genuína em vez de 3 ideias musicais desconectadas disfarçadas por crossfade. Confirmado empiricamente que a saída da continuação é só o áudio novo (não duplica o contexto).
  - **Bug real encontrado e corrigido na costura do loop**: a primeira tentativa de "costurar" o fim do áudio de volta no início (crossfade cabeça↔cauda) devolvia um arquivo mais curto que o esperado — depurado a fundo e descoberto que derivar duas pontas (cabeça e cauda) do MESMO `-i` de origem dentro de um único `filter_complex` faz o FFmpeg encerrar a decodificação assim que o ramo mais curto termina, cortando o fornecimento pro outro ramo *sem erro nenhum no log* (silenciosamente truncado). Corrigido gerando cabeça/meio/cauda como arquivos físicos separados antes do crossfade — validado matematicamente (86.75s exatos, batendo com `duração_core − crossfade_seam`).
  - **Novo serviço `app/services/audio_mixing.py`**: cadeia de EQ/dinâmica (highpass 90Hz, lowpass 13kHz, dip -4dB em 3kHz, compressor com attack rápido) aplicada em cima da música já costurada, baseada nos números da pesquisa — não é possível isolar "só a bateria" sem stems separados, então a estratégia é masterização do mix completo, não mixagem por instrumento.
  - **`BASE_MUSIC_PROMPT` reescrito**: passou a pedir explicitamente "bateria extremamente sutil... sem kick ou snare marcados... piano e cordas como elemento principal", em vez de só mencionar "piano suave" de passagem.
  - Validado em `video_id=19`: todas as tasks tiveram sucesso técnico (com 2 retries automáticos por erro transitório de rede do SDK Replicate, não relacionado ao código), áudio final bateu 86.75s exatos (loop costurado corretamente), imagem sem gotas desenhadas pela FLUX.
  - **Honestidade sobre a verificação**: consegui confirmar objetivamente (matemática exata de duração) que o loop de áudio agora costura sem corte seco. Pra direção da chuva, um teste de correlação de pixel numa região do céu do vídeo real não teve sinal suficiente pra confirmar/negar direção com confiança (o overlay em opacidade baixa se perde no ruído da cena complexa) — a validação forte que tenho é o teste isolado (textura sozinha, sem cena) mostrando deslocamento inequívoco pra baixo, mais a remoção da causa raiz comprovada (gotas estáticas da FLUX + zoom). Pedido ao usuário confirmar visualmente o resultado final, já que não tenho como perceber isso com a mesma confiança que uma pessoa assistindo.
- **12/08/2026** — Dois ajustes de qualidade pedidos pelo usuário após ouvir/ver o vídeo 16: (1) transição entre as 3 variações musicais soando "muito seca"; (2) chuva do overlay parecendo subir em vez de cair. Pesquisa rápida sobre crossfade de faixas ambiente confirmou 2-3s (3-4 batidas) com curva `qsin` (aproxima equal-power, evita afundo de volume que a curva linear padrão causa entre clipes independentes) — implementado em `music_generation.py` (`_crossfade_audio`, substituindo o antigo `_concat_audio` por cópia de stream), com `CROSSFADE_SECONDS = 3 batidas × 60/80 BPM = 2.25s` e aparo de silêncio residual das pontas de cada clipe (`silenceremove`) antes de cruzar. Validado com `video_id=17`: áudio final bateu exatamente 85.5s (3×30s − 2×2.25s de sobreposição), sem erro. Sobre a chuva: causa raiz encontrada foi ordem errada de filtros em `visual_generation.py` — o `crop` (pra 720px) acontecia ANTES do `scroll`, fazendo o scroll dar voltas rápidas só dentro do pedaço já cortado (720px) em vez da textura inteira (1440px), o que provavelmente lia como movimento errático/"subindo". Corrigido invertendo a ordem (`scroll` antes do `crop`) e reduzindo a velocidade (`vertical=0.02`→`0.0015`, ciclo completo passou de ~1.4s pra ~22s). Direção confirmada objetivamente num teste isolado com uma barra de marcação: com `vertical` positivo a barra foi do topo (y≈100) pro fundo (y≈1200) do canvas em 1s, comprovando que o valor positivo move o conteúdo pra baixo.
- **12/08/2026** — Implementado overlay de movimento sutil (chuva) sobre a still, complementando o zoom (`visual_generation.py`), pra aproximar do padrão de "movimento interno contínuo" dos canais Lo-Fi de referência (ver pesquisa acima) sem pagar por vídeo gerado por IA. Processo de tentativa/correção testado manualmente antes de integrar: (1ª tentativa) blend `screen` direto entre a still e um ruído `format=gray` desaturou a imagem inteira — `format=gray` força conversão de formato compartilhada, perdendo a cor do fundo; (2ª tentativa) blend `screen` sem forçar gray corrigiu a cor mas introduziu um forte viés de matiz roxo — blend `all_mode` opera por plano, e "screen" nos planos de crominância (U/V) não faz sentido matemático (foi pensado pra RGB); (3ª tentativa, funcional) trocado por `alphamerge` (ruído vira canal alfa de uma camada branca) + `overlay`, que compõe corretamente sem tocar na cor do fundo fora das gotas — confirmado sem distorção de cor. Também identificado que gerar o ruído via `geq` a cada frame o reamostra aleatoriamente (parece estática de TV, sem sensação de queda); corrigido gerando UMA textura estática (`_generate_rain_texture`, `-frames:v 1`) e aplicando `scroll=vertical=0.02` sobre ela para animação real. Movimento real confirmado objetivamente (não só por inspeção visual): diff de pixel entre frames com scroll ativo ficou ~19x maior que o controle sem scroll (YAVG 7.18 vs 0.37). Validado dentro da pipeline real (`video_id=15`): zoom, chuva e cor combinados corretamente no vídeo final, sem os defeitos das tentativas anteriores.
- **12/08/2026** — Implementadas múltiplas variações musicais por vídeo (`music_generation.py`): em vez de gerar 1 clipe de 30s e repeti-lo por 1h-8h, `generate_music()` agora gera `NUM_VARIATIONS=3` clipes com o mesmo prompt (cada chamada ao MusicGen já usa seed aleatório por padrão, então as 3 saem naturalmente diferentes) e concatena via FFmpeg (`_concat_audio`, demuxer `concat`) numa faixa-ciclo de ~90s — é esse ciclo, não um clipe isolado, que o `video_assembly.py` repete em loop até a duração final. Custo extra é pequeno (3x a chamada de música, ainda frações de centavo). Validado com `video_id=14` (200s alvo): os 3 clipes de 30s geraram certo, o ciclo concatenado bateu exatamente 90s, e o vídeo final bateu exatamente 200.07s — todas as 5 tasks tiveram sucesso técnico (o `status=failed` final foi só o copyright check barrando por prompt idêntico ao padrão, esperado nesse teste).
- **12/08/2026** — `CopyrightGuardAgent` recalibrado pra distinguir "identidade de marca fixa intencional" de "repetição sem curadoria" (a pesquisa de canais reais mostrou que manter uma identidade fixa é a norma, não um sinal de AI slop). `_SYSTEM_PROMPT` passou a incluir `BASE_MUSIC_PROMPT`/`BASE_VISUAL_PROMPT` como contexto explícito, instruindo o agente a julgar pela variação de *detalhes secundários* dentro da identidade fixa (hora da noite, intensidade da chuva, estação, elemento sonoro), não pela identidade em si. Validado sem gastar crédito de geração, chamando `review_video()` direto com dois testes: (1) prompt idêntico ao padrão + histórico real do canal (contaminado por vídeos de teste idênticos de hoje) → continuou `alto`, corretamente; (2) mesmo candidato variado + histórico *simulado* saudável (5 vídeos com variação real de estação/hora/intensidade) → caiu pra `medio`, com o agente reconhecendo curadoria real. Confirma que a recalibração funciona; o histórico real do canal só vai deixar de bloquear depois que os passos 3 e 4 (variação real de prompt entre vídeos) estiverem implementados.
- **12/08/2026** — Identidade visual/sonora fixa do canal definida com o usuário: cidade à noite com chuva, sem personagem, só ambiente. Criado `app/core/channel_identity.py` centralizando `BASE_MUSIC_PROMPT`/`BASE_VISUAL_PROMPT` (usados como fallback em `pipeline.py`, substituindo os literais soltos que existiam antes). Primeiro teste com o prompt visual mais descritivo revelou dois problemas reais: (1) apareceu uma pessoa no meio da cena, contrariando a decisão de "só ambiente"; (2) letreiros tentando renderizar texto saíram ilegíveis/embaralhados ("PLEAMRIAE", "CHARTIAL" etc.) — artefato clássico de modelo de difusão com texto. Confirmado via schema real da API (`GET /v1/models/black-forest-labs/flux-schnell`) que o FLUX Schnell não tem parâmetro de `negative_prompt` — o único jeito de evitar isso é reforçar no prompt positivo. `BASE_VISUAL_PROMPT` ajustado pra explicitar "rua vazia sem nenhuma pessoa" e "sem letreiros ou textos visíveis", trocando "luzes de neon" por "luzes coloridas em bokeh desfocado" (o bokeh também ajuda a evitar que o modelo tente renderizar texto legível). Revalidado: imagem sem pessoa, sem texto, com chuva na janela e reflexos claramente visíveis.
- **11/08/2026** — Avaliada a troca do visual de "imagem estática + zoom" para vídeo/GIF gerado por IA em loop (pergunta do usuário após ver o resultado). Decisão: manter a abordagem atual. Motivo: modelos de vídeo no Replicate custam ~10x-100x mais que o FLUX Schnell usado hoje (US$0,05-0,50+ por poucos segundos vs. US$0,003 por imagem), e clipes curtos de IA em loop tendem a mostrar um corte visível no ponto de repetição (exigiria crossfade pra disfarçar). Com o fix do zoom proporcional à duração (ver entrada anterior), a abordagem atual já cobre bem o visual por uma fração do custo — é como boa parte dos canais Lo-Fi reais também fazem. Fica como possível opção premium/A-B test para o Sprint 4, não como prioridade. Sprint 2 encerrado tecnicamente nesta data, exceto o upload real ao YouTube.
