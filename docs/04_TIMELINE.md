# Cronograma do Projeto — Dark Machine — Sistema Automatizado de Canal Lo-Fi 24/7 no YouTube com IA

## Resumo

| # | Fase | Duração |
|---|------|---------|
| 1 | Fase 1 — Fundação e Infraestrutura | 12 dias |
| 2 | Fase 2 — Pipeline de Geração de Conteúdo | 18 dias |
| 3 | Fase 3 — Dashboard e Analytics | 14 dias |
| 4 | Fase 4 — Agente de Direção Musical e Otimizações | 10 dias |
| 5 | Fase 5 — Testes, QA e Go-Live | 8 dias |
| | **Total** | **62 dias (8.9 semanas)** |

---

## Detalhamento das Fases

### Fase 1: Fase 1 — Fundação e Infraestrutura (12 dias)

#### Tarefas

- [ ] Setup do repositório monorepo com estrutura frontend/backend/workers
- [ ] Configuração do ambiente Docker para desenvolvimento local (PostgreSQL, Redis, Celery)
- [ ] Deploy inicial no Railway (backend + Redis) e Vercel (frontend)
- [ ] Configuração do projeto no Google Cloud Console e ativação de YouTube Data API v3 e Analytics API
- [ ] Implementação do fluxo OAuth2 Google com NextAuth.js para autorização do canal YouTube
- [ ] Schema do banco de dados: tabelas videos, channels, tasks, metrics, analytics_snapshots
- [ ] Configuração do Cloudflare R2 para armazenamento temporário de vídeos
- [ ] Setup do Sentry e Flower para monitoramento

#### Entregáveis

- Ambiente de desenvolvimento 100% funcional com Docker Compose
- Autenticação OAuth2 Google operacional com refresh token persistente
- Schema PostgreSQL com todas as tabelas e migrations via Alembic
- Pipeline CI/CD GitHub Actions com deploy automático

---

### Fase 2: Fase 2 — Pipeline de Geração de Conteúdo (18 dias)

#### Tarefas

- [ ] Integração com Suno AI API: geração de músicas com parâmetros configuráveis (BPM, mood, duração)
- [ ] Integração com Replicate API para geração de imagens/GIFs de background temáticos
- [ ] Implementação do worker FFmpeg: combinar áudio (1h-8h em loop) + visual animado em MP4
- [ ] Sistema de fila Celery com 4 etapas encadeadas: Gerar Música → Gerar Visual → Montar Vídeo → Upload
- [ ] Integração com YouTube Data API v3 para upload de vídeos com metadados completos
- [ ] Implementação do CopyrightGuardAgent como step obrigatório pré-upload
- [ ] Implementação do SEOOptimizationAgent para geração automática de título/descrição/tags
- [ ] Sistema de retry automático para falhas de API com backoff exponencial
- [ ] Armazenamento de logs detalhados de cada task no PostgreSQL

#### Entregáveis

- Pipeline end-to-end funcional: da geração musical ao upload no YouTube
- Worker FFmpeg gerando vídeos de até 8h com loop de visual
- Agentes CopyrightGuard e SEOOptimization integrados ao pipeline
- Sistema de retry e logs de erros operacional

---

### Fase 3: Fase 3 — Dashboard e Analytics (14 dias)

#### Tarefas

- [ ] Implementação do coletor de métricas: Celery Beat rodando a cada 6h para buscar YouTube Analytics
- [ ] Criação das rotas de API para exposição de métricas ao frontend
- [ ] Dashboard principal: cards de KPIs (views totais, watch time, inscritos, receita estimada)
- [ ] Gráficos de performance temporal com Recharts: views/dia, watch time/semana
- [ ] Tabela de vídeos com status (gerado, publicado, performance, erros) e ações
- [ ] Implementação do AnalyticsInsightAgent com relatório diário exibido no dashboard
- [ ] Fila de produção: interface para configurar próximos uploads (estilo, horário, frequência)
- [ ] Sistema de notificações in-app para alertas de copyright, erros de upload e marcos de inscritos
- [ ] Painel de configuração do canal: credenciais, limites de upload, preferências de estilo

#### Entregáveis

- Dashboard completo com todos os KPIs e gráficos de analytics
- Relatório diário do AnalyticsInsightAgent visível no dashboard
- Interface de controle da fila de produção funcional
- Sistema de notificações e alertas operacional

---

### Fase 4: Fase 4 — Agente de Direção Musical e Otimizações (10 dias)

#### Tarefas

- [ ] Implementação do MusicDirectorAgent com análise histórica de performance
- [ ] Sistema de A/B testing de thumbnails geradas (2 variações por vídeo, metrificar CTR)
- [ ] Agendador inteligente: analisar melhores horários de publicação para o nicho Lo-Fi
- [ ] Implementação de suporte a múltiplos canais no dashboard
- [ ] Otimização da geração de vídeos longos: chunking de áudio para evitar timeout de memória
- [ ] Rate limiting das APIs externas para respeitar quotas (YouTube: 10.000 unidades/dia)
- [ ] Testes de carga na pipeline com geração simultânea de 3 vídeos
- [ ] Documentação técnica do sistema e guia de operação para o usuário

#### Entregáveis

- MusicDirectorAgent integrado ao ciclo de geração
- Sistema de agendamento inteligente de uploads operacional
- Suporte a pelo menos 3 canais simultâneos
- Documentação completa de uso e troubleshooting

---

### Fase 5: Fase 5 — Testes, QA e Go-Live (8 dias)

#### Tarefas

- [ ] Testes end-to-end da pipeline completa: 5 ciclos de geração e upload reais
- [ ] Verificação dos limites de quota da YouTube Data API em uso real
- [ ] Teste de resiliência: simular falhas em cada etapa e verificar recuperação automática
- [ ] Revisão de segurança: proteção de tokens OAuth, API keys no Railway/Vercel env vars
- [ ] Configuração do UptimeRobot para alertas de downtime dos workers
- [ ] Onboarding do usuário: walkthrough guiado de configuração do primeiro canal
- [ ] Deploy final em produção com checklist de validação

#### Entregáveis

- Relatório de testes com cobertura de cenários críticos
- Sistema em produção com primeiro canal configurado e gerando conteúdo
- Monitoramento 24/7 ativo com alertas configurados
- Guia de onboarding em português para o usuário final

---

## Premissas

- Acesso à Suno AI API (ainda em beta/waitlist em alguns planos) confirmado antes do início
- Canal YouTube do cliente já criado e conta Google Cloud com billing ativado
- Quota padrão da YouTube Data API v3 (10.000 unidades/dia) suficiente para até 5 uploads/dia; uploads mais frequentes exigem solicitação de quota ampliada ao Google
- Vídeos gerados pela Suno AI são livres de copyright por padrão nos planos pagos — verificar termos de uso comercial
- Um desenvolvedor fullstack sênior dedicado ao projeto com disponibilidade de 30-35h semanais
- Cloudflare R2 com espaço suficiente para armazenar vídeos temporários (estimativa: 2-5GB por vídeo de 3h)
