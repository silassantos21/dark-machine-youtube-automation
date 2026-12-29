# Arquitetura do Sistema — Dark Machine — Sistema Automatizado de Canal Lo-Fi 24/7 no YouTube com IA

## Visão Geral

O frontend Next.js oferece um dashboard de controle onde o usuário configura estilos musicais, frequência de upload e visualiza analytics. Ao disparar uma produção (manual ou agendada), o backend FastAPI enfileira uma sequência de tarefas Celery: (1) chamada ao Replicate (modelo MusicGen) para gerar a música, (2) chamada ao Replicate para gerar o visual animado, (3) FFmpeg monta o vídeo longo combinando os dois, (4) o arquivo é enviado ao Cloudflare R2 e então (5) uploadado ao YouTube via YouTube Data API com metadados gerados por Claude. A YouTube Analytics API coleta métricas periodicamente e as armazena no PostgreSQL. O agente de análise Claude roda diariamente interpretando os dados e gerando relatórios com sugestões de melhoria exibidos no dashboard.

> Nota (04/08/2026): a arquitetura original previa Suno AI para a música. Nem Suno nem Udio têm API pública, então o Replicate (MusicGen) é o provedor musical primário — não um fallback. Ver risco correspondente em [00_OVERVIEW.md](00_OVERVIEW.md).

## Diagrama de Arquitetura

```
USUÁRIO → Dashboard Next.js (Vercel) → API FastAPI (Railway) → Fila Celery/Redis → Workers paralelos: [Worker Música: Replicate API (MusicGen)] + [Worker Visual: Replicate API] → Worker Montagem: FFmpeg combina MP4 → Cloudflare R2 (storage temporário) → Worker Upload: YouTube Data API v3 → Canal YouTube 24/7. Pipeline paralela de Analytics: YouTube Analytics API → Coleta agendada (Celery Beat) → PostgreSQL → Agente Claude (análise diária) → Dashboard (gráficos Recharts + relatório de IA). Monitoramento: todos os workers reportam status ao Sentry + Flower UI.
```

## Componentes Principais

| Camada | Tecnologia Principal | Complementos |
|--------|---------------------|-------------|
| Frontend | `Next.js 14 + TypeScript` | `Tailwind CSS`, `shadcn/ui`, `Recharts`, `Framer Motion` |
| Backend | `FastAPI (Python 3.12)` | `Celery`, `SQLAlchemy`, `Pydantic v2`, `FFmpeg-python` |
| Banco de Dados | `PostgreSQL 16` | `SQLAlchemy ORM`, `Alembic (migrations)` |
| Autenticação | `NextAuth.js v5` | `JWT`, `OAuth2 Google (obrigatório para YouTube API)` |
| Cache | `Redis (Upstash)` | `Celery Broker`, `React Query` |
| Infraestrutura | `Railway (backend + workers) + Vercel (frontend)` | `GitHub Actions CI/CD`, `Docker`, `Cloudflare R2 (armazenamento de vídeos temporários)` |
| Monitoramento | `Sentry` | `Flower (Celery monitoring)`, `Vercel Analytics`, `UptimeRobot` |
| IA / ML | `Claude claude-sonnet-4-6 API (análise e otimização)` | `Replicate API (MusicGen para música + geração de visuais)`, `LangChain` |

## Decisões Arquiteturais

As decisões foram baseadas no briefing do projeto e nas referências fornecidas.
Consulte [02_TECH_STACK.md](02_TECH_STACK.md) para justificativas detalhadas de cada escolha.

## Padrões de Projeto Recomendados

- **Frontend:** Component-driven development com Server Components (Next.js App Router)
- **Backend:** Clean Architecture (Domain → Application → Infrastructure)
- **API:** REST com versionamento (`/api/v1/`) ou tRPC para type-safety full-stack
- **Estado:** Zustand (client state) + React Query / TanStack Query (server state)
- **Testes:** Vitest (unit) + Playwright (E2E)
