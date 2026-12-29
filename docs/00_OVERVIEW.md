# Dark Machine — Sistema Automatizado de Canal Lo-Fi 24/7 no YouTube com IA

> Plataforma de automação completa para criação, publicação e monitoramento de canais de música Lo-Fi no YouTube operando 24/7. O sistema utiliza agentes de IA para gerar músicas, criar visuais animados, montar vídeos e fazer upload automaticamente, enquanto um dashboard centralizado exibe analytics de performance em tempo real.

**Tipo de Projeto:** `saas`
**Gerado em:** 03/08/2026 18:50
**Estimativa Total:** 62 dias (8.9 semanas)
**Custo Mensal Estimado:** USD 67.00 / BRL 381.90 (atualizado em 04/08/2026 — ver nota em [05_COST_ANALYSIS.md](05_COST_ANALYSIS.md))

---

## Problema que Resolve

Criar e manter um canal de Lo-Fi 24/7 no YouTube exige esforço contínuo de composição musical, criação de vídeos, agendamento de uploads e monitoramento de métricas — tarefas repetitivas que consomem dezenas de horas por semana. Sem automação, é impossível competir com canais consolidados que produzem conteúdo ininterruptamente.

## Público-Alvo

Criadores de conteúdo digitais que desejam monetizar canais no YouTube sem aparecer em câmera; investidores em canais de conteúdo passivo; produtores musicais iniciantes que querem presença online automatizada.

## Funcionalidades Principais

- Geração automática de músicas Lo-Fi via MusicGen (Meta, hospedado no Replicate) com parâmetros configuráveis de BPM, mood e subgênero — Suno AI e Udio ficam como upgrade futuro caso abram API pública (nenhum dos dois tem hoje, ago/2026)
- Criação automática de visuais animados em loop (GIF/MP4) temáticos — café, chuva, cidade noturna, floresta
- Montagem automatizada de vídeos longos (1h-8h) combinando áudio gerado + visual em loop via FFmpeg
- Upload automático para YouTube via YouTube Data API v3 com título, descrição e tags otimizados por IA
- Dashboard de analytics em tempo real: views, watch time, receita estimada, CTR e retenção por vídeo
- Agente de otimização que analisa performance e sugere ajustes de título, thumbnail e tags
- Fila de produção configurável: defina frequência de uploads, quantidade de músicas por vídeo e estilo visual
- Sistema de alertas para vídeos com baixa performance ou problemas de copyright

## Diferenciais

- Pipeline completamente hands-off: da geração musical ao upload no YouTube sem intervenção humana
- Dashboard inteligente com agente de IA que interpreta métricas e gera recomendações acionáveis em português
- Sistema de detecção preventiva de copyright antes do upload para evitar strikes no canal
- Gerenciamento multi-canal: controle múltiplos canais de nicho diferentes a partir de uma única interface

## Escopo do MVP (Mínimo Produto Viável)

- [ ] Autenticação OAuth2 Google com autorização do canal YouTube e persistência de tokens
- [ ] Integração com MusicGen (via Replicate) para geração de 1 música Lo-Fi com parâmetros básicos (BPM, mood)
- [ ] Geração de background visual estático (imagem animada simples via Replicate)
- [ ] Worker FFmpeg montando vídeo de 1h combinando áudio em loop + visual
- [ ] Upload automático para YouTube com título e descrição gerados pelo SEOOptimizationAgent
- [ ] Dashboard mínimo: lista de vídeos gerados com status e link do YouTube
- [ ] CopyrightGuardAgent como gate obrigatório pré-upload
- [ ] Coleta básica de métricas (views e watch time) via YouTube Analytics API

## Funcionalidades Futuras (v2+)

- Geração de playlists automáticas temáticas agrupando vídeos por mood ou estação do ano
- Integração com Spotify e SoundCloud para distribuição multi-plataforma do áudio gerado
- Sistema de geração de Shorts automáticos (60s) com clipes das músicas mais populares para crescimento acelerado
- Marketplace de templates visuais: usuário escolhe entre dezenas de estilos de background (cyberpunk, natureza, café japonês)
- Módulo de colaboração: vários criadores gerenciam canais separados na mesma plataforma (modelo SaaS B2B)
- Análise de canais concorrentes: crawling de top canais Lo-Fi para benchmarking automático de estratégia
- Geração de podcasts Lo-Fi com narração de fundo (ASMR) usando ElevenLabs TTS
- Integração com Google AdSense para exibir receita real (não estimada) diretamente no dashboard

## Riscos Identificados

- Risco técnico crítico — Bloqueio de conta YouTube: uploads automatizados em alta frequência podem acionar detecção de bot do YouTube, resultando em suspensão do canal. Mitigação: implementar delays humanizados entre uploads, variar metadados organicamente, não exceder 2-3 uploads/dia no início e seguir rigorosamente os Termos de Serviço do YouTube.
- Risco técnico médio — Copyright da música gerada por IA: plataformas como YouTube usam Content ID que pode flagrar músicas geradas por IA se o modelo foi treinado em dados protegidos. Risco reduzido em relação à Suno AI: os pesos do MusicGen (Meta) são MIT/Apache 2.0, e a versão hospedada no Replicate foi treinada com dados licenciados (Shutterstock, Pond5) — proveniência mais rastreável que a de modelos fechados. Mitigação: manter o `CopyrightGuardAgent` como gate obrigatório e documentar a origem/modelo de cada música mesmo assim.
- Risco de negócio — Mudança nos Termos de Serviço do Replicate ou YouTube: ambas as plataformas podem alterar políticas sobre conteúdo gerado por IA, potencialmente inviabilizando o modelo de negócio. Mitigação: acompanhar newsletters oficiais, manter abstração na integração para substituição rápida de provedor musical (a assinatura `generate_music()` já foi desenhada pra isso).
- Risco técnico médio — Custo de geração de vídeos longos via FFmpeg: montar um vídeo de 8h pode consumir 30-60 minutos de CPU e 4-8GB de RAM, excedendo limites do Railway no plano básico. Mitigação: usar chunking de vídeo (montar em segmentos de 30min e concatenar), monitorar consumo de recursos e fazer upgrade de plano se necessário.
- Risco de negócio — Dependência de quota gratuita da YouTube Data API: o limite de 10.000 unidades/dia bloqueia uploads se outros projetos usam a mesma conta Google Cloud. Mitigação: criar projeto GCP dedicado exclusivamente para este canal, solicitar aumento de quota preventivamente antes de escalar.
- Risco técnico — **[Resolvido em 04/08/2026]** Indisponibilidade de API de geração musical: nem Suno AI nem Udio têm API pública self-service (Udio inclusive migrou para uma plataforma de streaming licenciada fechada, sem exportação). Decisão: MusicGen via Replicate é o provedor musical primário, não um fallback — já integrado e testado (ver [SPRINTS.md](../SPRINTS.md)). Suno permanece como upgrade futuro caso abra API pública.
- Risco de negócio alto — Desmonetização por política de conteúdo repetitivo/massificado por IA do YPP: desde a atualização de set/2025, o YouTube passou a penalizar canais com padrão de "AI slop" — vídeos estruturalmente semelhantes entre si (mesmo visual reciclado, mesma estrutura de faixa, upload em massa sem curadoria). Estima-se que 40%+ dos canais 100% IA perderam elegibilidade de monetização ou tiveram receita suspensa desde então. Mitigação: forçar variação real de visual entre uploads (não só de metadados/BPM), adicionar camada de curadoria/marca visível (thumbnail com toque humano, narração ou personagem consistente), fechar o loop entre `AnalyticsInsightAgent` e a fila de produção para pausar/ajustar o ritmo se a retenção cair, e ampliar o `CopyrightGuardAgent` para também checar similaridade excessiva com os últimos N vídeos do canal antes do upload.

## Resumo das Referências Analisadas

A referência fornecida (youtube.com/live/LTiqKDrjqr4) é um stream ao vivo de canal Lo-Fi no YouTube, confirmando o formato central do projeto: vídeo de longa duração em loop contínuo com música ambiente. Canais líderes do segmento (como Lofi Girl, ChilledCow) operam com streams 24/7 ou uploads de vídeos de 1h a 12h, visuais animados característicos (personagem em janela, café noturno, chuva), títulos padronizados com emojis e chamadas 'to study/relax', e altíssimo watch time médio por sessão (40+ minutos) que favorece os algoritmos de recomendação do YouTube. A análise indica que o diferencial dos canais de sucesso não é apenas a música, mas a consistência visual da marca e a frequência regular de conteúdo — pontos diretamente endereçados pelos agentes MusicDirector e SEOOptimization deste projeto. A monetização via YPP (YouTube Partner Program) é o caminho primário, com potencial adicional de Memberships e Super Thanks conforme o canal cresce.
