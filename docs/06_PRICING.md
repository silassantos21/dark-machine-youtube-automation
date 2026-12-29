# Estimativa de Investimento e Precificação — Dark Machine — Sistema Automatizado de Canal Lo-Fi 24/7 no YouTube com IA

> ⚠️ **Documento de uso interno** — apoia a decisão de quanto cobrar do cliente. Não confundir com [05_COST_ANALYSIS.md](05_COST_ANALYSIS.md), que trata do custo *operacional* (infra/APIs) do projeto já pronto.

## Resumo

| Item | Valor |
|------|-------|
| Horas totais estimadas | **244.0h** |
| Complexidade do projeto | **alta** (multiplicador 1.30x) |
| Valor/hora aplicado | R$ 80.00 (USD 14.04) |
| **Preço sugerido** | **R$ 22838.40 – R$ 29182.40** |

**Justificativa da complexidade:** O projeto combina múltiplas integrações de APIs externas críticas (YouTube Data API com OAuth2 complexo, Replicate para geração musical e visual, Anthropic), orquestração assíncrona de workers de longa duração (geração de vídeos de horas via FFmpeg), 4 agentes de IA com responsabilidades distintas e encadeadas, gerenciamento de arquivos grandes (vídeos 2-5GB) com storage temporário em nuvem, e um pipeline onde uma falha em qualquer etapa interrompe a operação 24/7. A gestão de quotas de API, refresh tokens OAuth2 persistentes e resiliência do sistema automatizado elevam significativamente o risco técnico. Não existem componentes triviais — cada parte exige expertise especializada.

---

## Horas por Fase

| # | Fase | Dias | Horas |
|---|------|------|-------|
| 1 | Fase 1 — Fundação e Infraestrutura | 12 | 48.0h |
| 2 | Fase 2 — Pipeline de Geração de Conteúdo | 18 | 72.0h |
| 3 | Fase 3 — Dashboard e Analytics | 14 | 56.0h |
| 4 | Fase 4 — Agente de Direção Musical e Otimizações | 10 | 40.0h |
| 5 | Fase 5 — Testes, QA e Go-Live | 8 | 28.0h |
| | **Total** | **62** | **244.0h** |

---

## Detalhamento do Cálculo

| Etapa | Valor (BRL) | Valor (USD) |
|-------|-------------|-------------|
| Subtotal (244.0h × R$ 80.00/h) | R$ 19520.00 | USD 3424.56 |
| Buffer de complexidade/risco (1.30x) | R$ 5856.00 | USD 1027.37 |
| **Preço recomendado** | **R$ 25376.00** | **USD 4451.93** |
| Faixa sugerida (−10% / +15%) | R$ 22838.40 – R$ 29182.40 | — |

---

## Marcos de Pagamento Sugeridos

- 40% na assinatura (antes de iniciar Fase 1 — Fundação e Infraestrutura)
- 30% na entrega de Fase 3 — Dashboard e Analytics
- 30% na entrega final (Fase 5 — Testes, QA e Go-Live)

---

## Evoluções Futuras

Este projeto tem 8 funcionalidade(s) futura(s) mapeada(s) (ver `future_features`), não incluídas nesta estimativa. Cobre horas adicionais separadamente se o cliente solicitar.

---

## Como Ajustar Este Valor

Esta é uma estimativa de apoio, não um preço final. Para recalcular com outro valor/hora:

- **CLI:** `python main.py run --hourly-rate <valor>`
- **API:** envie o campo `hourly_rate_brl` na requisição `POST /projects`
- Padrão atual: R$ 80.00/hora (configurável em `.env` via `DEFAULT_HOURLY_RATE_BRL`)
