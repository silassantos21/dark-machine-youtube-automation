# Dark Machine — Gerador Automatizado de Vídeos "Dark" Narrados para YouTube com IA

Plataforma de automação completa para transformar um tema dado pelo usuário em um vídeo narrado completo e publicá-lo no YouTube: roteiro dividido em cenas, imagem de referência e narração por cena, trilha de fundo ambiente opcional, thumbnail e metadados de SEO, tudo gerado por IA, enquanto um dashboard centralizado exibe analytics de performance em tempo real.

> Projeto renomeado de `lofi-machine-youtube-automation` para `dark-machine-youtube-automation` em 29/12/2026, acompanhando o pivot de canal de música Lo-Fi para vídeos "dark" narrados — ver nota em [CLAUDE.md](CLAUDE.md).

## Pré-requisitos

- Node.js 20+
- Python 3.12+
- Docker + Docker Compose

## Variáveis de Ambiente

```bash
cp .env.example .env
# Edite .env com suas chaves (Google OAuth, Anthropic, etc.)
```

O frontend lê um subconjunto dessas variáveis do próprio diretório (`frontend/.env.local`), já que o Next.js não carrega `.env` de fora da sua pasta:

```bash
grep -E '^(NEXTAUTH_SECRET|NEXTAUTH_URL|GOOGLE_CLIENT_ID|GOOGLE_CLIENT_SECRET)=' .env > frontend/.env.local
```

## Subindo o ambiente local

```bash
# 1. Infra (Postgres + Redis + worker Celery)
docker compose up -d postgres redis

# 2. Backend
cd backend
pip install -r requirements.txt
alembic upgrade head        # aplica o schema (channels, videos, tasks, metrics, analytics_snapshots)
uvicorn app.main:app --reload   # http://localhost:8000/health

# 3. Frontend (em outro terminal)
cd frontend
npm install
npm run dev                 # http://localhost:3000
```

Alternativamente, `docker compose up` sobe Postgres, Redis, a API e o worker Celery juntos (o frontend continua rodando fora do Compose, via `npm run dev`).

## Documentação

| Documento | Descrição |
|-----------|-----------|
| [docs/00_OVERVIEW.md](docs/00_OVERVIEW.md) | Visão geral e escopo |
| [docs/01_ARCHITECTURE.md](docs/01_ARCHITECTURE.md) | Arquitetura técnica |
| [docs/02_TECH_STACK.md](docs/02_TECH_STACK.md) | Stack e justificativas |
| [docs/03_AI_AGENTS.md](docs/03_AI_AGENTS.md) | Agentes de IA para desenvolvimento |
| [docs/04_TIMELINE.md](docs/04_TIMELINE.md) | Cronograma detalhado |
| [docs/05_COST_ANALYSIS.md](docs/05_COST_ANALYSIS.md) | Análise de custos operacionais |
| [docs/06_PRICING.md](docs/06_PRICING.md) | Estimativa de investimento e precificação (uso interno) |

---

_Gerado por [ProspecMan](https://github.com/prospec-man) em 03/08/2026 18:50_
