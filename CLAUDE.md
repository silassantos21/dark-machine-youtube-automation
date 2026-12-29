# Dark Machine — Gerador Automatizado de Vídeos "Dark" Narrados para YouTube com IA

## Contexto do Projeto

> **Pivot de 09/12/2026:** o projeto nasceu como um canal de música Lo-Fi 24/7 (loop ambiente sem roteiro). A partir dessa data o foco mudou para vídeos "dark" narrados (terror, mistério, true crime, paranormal): o usuário fornece um tema, e o sistema gera roteiro, referências visuais cena a cena, narração, thumbnail e metadados de SEO. A infraestrutura (FastAPI, Postgres, Celery, OAuth2 YouTube, R2, agentes SEO/Copyright) foi reaproveitada; o núcleo de geração de conteúdo foi substituído. Docs em `docs/` ainda descrevem o produto Lo-Fi original e estão desatualizados — tratar como histórico até serem revisados.

Plataforma de automação completa para transformar um tema dado pelo usuário em um vídeo narrado completo e publicá-lo no YouTube: roteiro dividido em cenas, imagem de referência e narração por cena, trilha de fundo ambiente opcional, thumbnail e metadados de SEO, tudo gerado por IA, enquanto um dashboard centralizado exibe analytics de performance em tempo real.

**Problema:** Produzir vídeos narrados de terror/mistério/true crime de forma consistente exige roteirização, direção de arte, narração e edição — tarefas que consomem horas por vídeo. Sem automação, é difícil manter a cadência de upload que esse gênero exige no YouTube.

**Público-alvo:** Criadores de conteúdo digitais que desejam manter um canal de storytelling dark sem aparecer em câmera nem narrar manualmente; investidores em canais de conteúdo passivo; roteiristas iniciantes que querem testar temas rapidamente antes de produzir.

## Stack Tecnológica

- **Frontend:** Next.js 14 + TypeScript
- **Backend:** FastAPI (Python 3.12)
- **Banco de Dados:** PostgreSQL 16
- **Infraestrutura:** Railway (backend + workers) + Vercel (frontend)

Detalhes completos em [docs/02_TECH_STACK.md](docs/02_TECH_STACK.md).

## Estrutura do Projeto

```
dark-machine-youtube-automation/
├── docs/           # Planejamento e documentação
│   ├── 00_OVERVIEW.md
│   ├── 01_ARCHITECTURE.md
│   ├── 02_TECH_STACK.md
│   ├── 03_AI_AGENTS.md
│   ├── 04_TIMELINE.md
│   ├── 05_COST_ANALYSIS.md
│   └── 06_PRICING.md
├── frontend/       # Next.js 14 + TypeScript — dashboard e OAuth2 (NextAuth)
├── backend/        # FastAPI (Python 3.12) — API, modelos SQLAlchemy, Alembic, workers Celery
├── docker-compose.yml  # Postgres + Redis + worker Celery, para desenvolvimento local
├── SPRINTS.md      # Rastreamento vivo do cronograma (checklist por sprint)
└── CLAUDE.md       # Este arquivo
```

## Funcionalidades Principais

- Geração de roteiro a partir de um tema (hook → desenvolvimento → clímax → encerramento com CTA), dividido em cenas com narração e referência visual próprias
- Narração por cena via TTS (Replicate) e referência visual por cena via FLUX + Ken Burns, montados em sequência via FFmpeg
- Trilha de fundo ambiente ("dark ambient") opcional via MusicGen, mixada bem abaixo da narração
- Geração de thumbnail e metadados de SEO (título, descrição, tags) otimizados por IA para o gênero dark
- Upload automático para YouTube via YouTube Data API v3 (ainda não encadeado na pipeline — ver `app/tasks/pipeline.py`)
- Dashboard de analytics em tempo real: views, watch time, receita estimada, CTR e retenção por vídeo
- Agente de otimização que analisa performance e sugere ajustes de título, thumbnail e tags

## Agentes de IA Disponíveis

- **ScriptWriterAgent** — Gera o roteiro completo a partir do tema, dividido em cenas (narração + visual_prompt bruto)
- **VisualDirectorAgent** — Refina os visual_prompt das cenas para consistência de estilo e gera o prompt de thumbnail
- **SEOOptimizationAgent** — Gerador de metadados otimizados para YouTube, focado no gênero dark
- **AnalyticsInsightAgent** — Analista de performance e gerador de relatórios estratégicos
- **CopyrightGuardAgent** — Verificador preventivo de difamação (casos/pessoas reais), risco de desmonetização por conteúdo chocante, copyright e repetição por conteúdo massificado por IA

Prompts completos (parcialmente desatualizado após o pivot, ver nota no topo deste arquivo) em [docs/03_AI_AGENTS.md](docs/03_AI_AGENTS.md).

## Estimativa

> Valores abaixo são do produto Lo-Fi original e ainda não foram recalculados para o pivot dark (custo de TTS por vídeo entra, custo de geração de visual/música muda de "poucos loops" para "uma geração por cena") — tratar como desatualizado até `docs/05_COST_ANALYSIS.md` e `docs/06_PRICING.md` serem revisados.

- **Total:** 62 dias (8.9 semanas) — 244.0h de desenvolvimento
- **Custo Mensal:** USD 67.00 / BRL 381.90 (atualizado 04/08/2026 — MusicGen via Replicate no lugar de Suno AI, ver [docs/05_COST_ANALYSIS.md](docs/05_COST_ANALYSIS.md))
- **Preço Sugerido:** R$ 22838.40 – R$ 29182.40 (ver [docs/06_PRICING.md](docs/06_PRICING.md))

## Arquitetura

O frontend Next.js oferece um dashboard de controle onde o usuário informa o tema de um vídeo e visualiza analytics. Ao disparar uma produção, o backend FastAPI enfileira uma chain de tarefas Celery (`app/tasks/pipeline.py`): (1) ScriptWriterAgent + VisualDirectorAgent geram roteiro, cenas e thumbnail_prompt (Claude), (2) narração por cena via TTS no Replicate, (3) referência visual por cena via FLUX no Replicate + Ken Burns via FFmpeg (a duração de cada clipe é a duração do áudio de narração correspondente), (4) trilha de fundo opcional via MusicGen, (5) FFmpeg monta as cenas em sequência e mixa a trilha de fundo por baixo, (6) o arquivo final é enviado ao Cloudflare R2, (7) thumbnail é gerada, (8) SEOOptimizationAgent gera título/descrição/tags, (9) CopyrightGuardAgent revisa risco de difamação/conteúdo chocante/copyright/repetição antes do upload (upload ao YouTube ainda não está encadeado — trava em `UPLOADING`, sob aprovação explícita). A YouTube Analytics API coleta métricas periodicamente e as armazena no PostgreSQL. O agente de análise Claude roda diariamente interpretando os dados e gerando relatórios com sugestões de melhoria exibidos no dashboard.
