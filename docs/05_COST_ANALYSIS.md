# Análise de Custo-Benefício — Dark Machine — Sistema Automatizado de Canal Lo-Fi 24/7 no YouTube com IA

## Resumo Financeiro

| Categoria | Mensal (USD) | Mensal (BRL) |
|-----------|-------------|-------------|
| Infraestrutura | $30.00 | R$ 171.00 |
| APIs Externas | $37.00 | R$ 210.90 |
| **Total Mensal** | **$67.00** | **R$ 381.90** |
| **Setup Inicial** | **$0.00** | **R$ 0.00** |

⚠️ **Este projeto requer planos pagos** desde o início. Veja os itens sem free tier acima.

> **Atualizado em 04/08/2026:** a Suno AI (linha de $30/mês) saiu do orçamento — não tem API pública self-service, então não é uma opção viável de compra. O provedor musical real é o MusicGen (Meta) via Replicate, mais barato (pay-per-use, ~$0.13/geração) que a assinatura Premier da Suno. Ver [00_OVERVIEW.md](00_OVERVIEW.md) e [SPRINTS.md](../SPRINTS.md).

---

## Infraestrutura & Hosting

| Serviço/Item | Mensal (USD) | Setup (USD) | Free Tier | Observações |
|--------------|-------------|------------|-----------|-------------|
| Vercel (frontend Next.js) | $0.00 | $0.00 | ✅ Sim | Plano Hobby gratuito suporta projetos pessoais. Pro ($20/mês) necessário para uso comercial ou múltiplos colaboradores. |
| Railway (backend FastAPI + Celery workers) | $20.00 | $0.00 | ✅ Sim | Trial de $5 créditos. Workers de background precisam de plano pago. Estimativa: 2 serviços (API + Worker) × ~$10/mês cada. |
| Upstash Redis (fila Celery + cache) | $0.00 | $0.00 | ✅ Sim | Plano gratuito: 10.000 comandos/dia, 256MB. Suficiente para 1-2 canais. Plano Pay-as-you-go ~$0.2/100K comandos além do free. |
| Cloudflare R2 (armazenamento de vídeos temporários) | $5.00 | $0.00 | ✅ Sim | 10GB grátis/mês. Vídeos de 3h em 1080p = ~3-4GB cada. Para 10 vídeos/mês: ~30-40GB = ~$0.45/mês além do free. Estimativa conservadora com margem. |
| PostgreSQL (Railway ou Neon.tech) | $5.00 | $0.00 | ✅ Sim | Neon.tech oferece 3GB grátis, ideal para iniciar. Railway PostgreSQL no plano pago já incluído no custo do Railway acima. |

## APIs & Serviços Externos

| Serviço/Item | Mensal (USD) | Setup (USD) | Free Tier | Observações |
|--------------|-------------|------------|-----------|-------------|
| Replicate API — MusicGen (geração musical) | $12.00 | $0.00 | ❌ Não | Pay-per-use. Modelo lofi (`justmalhar/musicgen-lofi-gaming`) ≈ $0.13/geração. ~90 gerações/mês (2-3 uploads/dia) = ~$12/mês. Pesos MIT/Apache 2.0 (Meta); versão hospedada treinada com dados licenciados (Shutterstock, Pond5). |
| Replicate API — geração de visuais/backgrounds | $15.00 | $0.00 | ❌ Não | Pay-per-use. Geração de imagem animada (AnimateDiff): ~$0.05-0.10/geração. 150 gerações/mês para variedade de backgrounds = ~$15/mês. Possível reduzir reutilizando backgrounds. |
| Claude claude-sonnet-4-6 API (Anthropic) — agentes de IA | $10.00 | $0.00 | ❌ Não | claude-sonnet-4-6: $3/MTok input, $15/MTok output. 4 agentes rodando diariamente com ~500 tokens médios = estimativa conservadora de $10/mês para canal ativo. |
| YouTube Data API v3 (upload e analytics) | $0.00 | $0.00 | ✅ Sim | Gratuita com 10.000 unidades/dia. Upload = 1.600 unidades, analytics = 1 unidade. Para 5 uploads/dia = 8.000 unidades. Dentro do free tier. Mais canais podem exigir quota ampliada (solicitação gratuita ao Google). |
| Google Cloud Platform (OAuth + APIs) | $0.00 | $0.00 | ✅ Sim | Uso das YouTube APIs é gratuito dentro das quotas. Apenas billing ativado para solicitações de quota ampliada, sem custo se não exceder limites. |
| Sentry (monitoramento de erros) | $0.00 | $0.00 | ✅ Sim | Plano Developer gratuito: 5.000 erros/mês, 1 usuário. Suficiente para MVP e operação inicial. |
| UptimeRobot (monitoramento de disponibilidade) | $0.00 | $0.00 | ✅ Sim | Plano gratuito: 50 monitores com verificação a cada 5 minutos. Mais que suficiente para alertas de downtime. |

## Ferramentas de Desenvolvimento

| Serviço/Item | Mensal (USD) | Setup (USD) | Free Tier | Observações |
|--------------|-------------|------------|-----------|-------------|
| Horas de desenvolvimento (244h × taxa de mercado) | $0.00 | $0.00 | ❌ Não | Custo de desenvolvimento é separado dos custos operacionais. Estimativa de mercado BR: R$80-150/h para dev sênior. |

---

## Análise de ROI

Um canal Lo-Fi no YouTube Partner Program (YPP) monetizado gera em média $3-8 CPM para audiência global, com canais estabelecidos reportando $500-3.000/mês. O custo operacional de $67/mês é coberto com apenas ~8.000-22.000 views mensais monetizados — alcançável em 3-6 meses de canal ativo. O ponto de break-even ocorre quando o canal atinge YPP (1.000 inscritos + 4.000h watch time). Após isso, a margem líquida cresce linearmente com as views enquanto os custos permanecem quase fixos. Canais de referência como 'Lofi Girl' superam 1 bilhão de views e faturam estimados $10K-50K/mês apenas em AdSense.

---

## Notas sobre Escalabilidade de Custos

- Preços baseados em uso inicial (MVP/early stage)
- Custos aumentam com volume de usuários e dados
- Reavalie a stack se atingir 10k+ usuários ativos
- Considere contratos anuais para economias de 20-40%
