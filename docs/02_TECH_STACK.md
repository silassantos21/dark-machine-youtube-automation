# Stack Tecnológica — Dark Machine — Sistema Automatizado de Canal Lo-Fi 24/7 no YouTube com IA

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

---

## Frontend

**Tecnologia Principal:** `Next.js 14 + TypeScript`

**Complementos:**
- `Tailwind CSS`
- `shadcn/ui`
- `Recharts`
- `Framer Motion`

**Justificativa:** Next.js garante SSR para dashboards com dados em tempo real e SEO adequado. Recharts é ideal para os gráficos de analytics de views e watch time. shadcn/ui entrega componentes profissionais para tabelas de fila de produção e cards de métricas.

## Backend

**Tecnologia Principal:** `FastAPI (Python 3.12)`

**Complementos:**
- `Celery`
- `SQLAlchemy`
- `Pydantic v2`
- `FFmpeg-python`
- `yt-dlp`

**Justificativa:** Python é a linguagem com melhor ecossistema para manipulação de áudio/vídeo (FFmpeg-python, moviepy) e integração com APIs de geração musical. Celery gerencia a fila de tarefas assíncronas de geração e upload que podem levar minutos a horas.

## Banco de Dados

**Tecnologia Principal:** `PostgreSQL 16`

**Complementos:**
- `SQLAlchemy ORM`
- `Alembic (migrations)`

**Justificativa:** PostgreSQL armazena o histórico completo de vídeos gerados, métricas coletadas da YouTube Analytics API, logs de tarefas e configurações de cada canal. Estrutura relacional é ideal para queries de analytics e relatórios de performance.

## Autenticação & Autorização

**Tecnologia Principal:** `NextAuth.js v5`

**Complementos:**
- `JWT`
- `OAuth2 Google (obrigatório para YouTube API)`

**Justificativa:** OAuth2 Google é mandatório para autenticar com a YouTube Data API v3 e YouTube Analytics API. NextAuth gerencia esse fluxo nativamente, armazenando tokens de refresh para uploads não-interativos.

## Cache & Sessão

**Tecnologia Principal:** `Redis (Upstash)`

**Complementos:**
- `Celery Broker`
- `React Query`

**Justificativa:** Redis atua como broker do Celery para a fila de geração/upload de vídeos e armazena cache das métricas do YouTube (que têm delay de atualização), evitando chamadas repetidas à API com limites de quota.

## Infraestrutura & Deploy

**Tecnologia Principal:** `Railway (backend + workers) + Vercel (frontend)`

**Complementos:**
- `GitHub Actions CI/CD`
- `Docker`
- `Cloudflare R2 (armazenamento de vídeos temporários)`

**Justificativa:** Railway suporta workers Celery persistentes e processos de background de longa duração, essencial para geração de vídeos de horas. Cloudflare R2 armazena os arquivos de vídeo gerados (podem ter gigabytes) antes do upload ao YouTube, com custo muito baixo de egress.

## Monitoramento & Observabilidade

**Tecnologia Principal:** `Sentry`

**Complementos:**
- `Flower (Celery monitoring)`
- `Vercel Analytics`
- `UptimeRobot`

**Justificativa:** Sentry captura erros críticos na pipeline de geração e upload. Flower monitora a fila de tarefas Celery em tempo real. UptimeRobot alerta se os workers pararem — essencial para um sistema que deve rodar 24/7.

## IA / Machine Learning

**Tecnologia Principal:** `Claude claude-sonnet-4-6 API (análise e otimização)`

**Complementos:**
- `Replicate API (MusicGen — geração musical)`
- `Replicate API (geração de visuais)`
- `LangChain`

**Justificativa:** Claude é usado para análise de métricas, geração de títulos/descrições/tags otimizadas para SEO no YouTube e recomendações estratégicas. O Replicate executa o MusicGen (Meta, pesos MIT/Apache 2.0) para gerar as músicas Lo-Fi com parâmetros configuráveis — Suno AI e Udio não têm API pública (ago/2026), então o Replicate cobre tanto a geração musical quanto os modelos de imagens animadas para os backgrounds visuais, sob uma única conta/SDK.

