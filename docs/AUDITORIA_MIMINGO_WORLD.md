# Auditoria técnica — Dark Machine multi-canal + Mimingo World

> Auditoria de leitura, sem alterações de código. Taxonomia usada: **FATO** (confirmado no código), **DOC** (só documentado, não implementado), **HIPÓTESE** (a validar), **RECOMENDAÇÃO**.

## 1. Resumo executivo

- A base atual (FastAPI/Celery/Postgres/R2) sustenta multi-canal sem mudança de schema — `Video.channel_id` já existe. **FATO**
- O maior risco técnico do Mimingo World não é arquitetural, é de **geração de imagem**: FLUX não garante contagem exata de objetos numa cena. Isso é o problema real a resolver antes de qualquer outra decisão. **FATO**
- A proposta original empacota 5 mudanças grandes de uma vez (multi-canal, renderer plugável, biblioteca de assets, multilíngue, budget gating). Recomendação central deste relatório: **validar 1 peça isolada (Remotion resolvendo a contagem) antes de formalizar qualquer estrutura de pastas nova.**
- Não existe hoje nenhum mecanismo de bloqueio de gasto — crítico para o orçamento zero do piloto. **FATO**

## 2. Diagnóstico da arquitetura atual

- Backend: FastAPI + Celery (`chain()` fixo de tasks) + Postgres + Alembic. Sem fila de prioridade, sem abstração de estratégia de renderização. **FATO**
- Pipeline (`backend/app/tasks/pipeline.py`): roteiro → aprovação humana → narração (TTS) → visual por cena (FLUX + Ken Burns/FFmpeg) → música opcional → montagem (FFmpeg) → thumbnail → SEO → checagem de risco. Upload ao YouTube não encadeado. **FATO**
- `Channel` (model) já guarda `style_preferences` (JSON) por canal, além de dados operacionais de OAuth/YouTube. **FATO**
- Frontend: Next.js, dashboard mínimo, sem UI de módulos/canais ainda. **FATO**
- Zero testes automatizados no projeto (só os das dependências de terceiros). **FATO**

## 3. Inventário de funcionalidades existentes

| Funcionalidade | Estado |
|---|---|
| Roteiro + cenas a partir de tema livre, agnóstico de nicho | FATO (implementado e testado) |
| Checkpoint de aprovação antes das etapas pagas | FATO |
| Narração por cena via TTS (Replicate) | FATO (implementado, **não validado ao vivo**) |
| Visual por cena via FLUX + Ken Burns | FATO (implementado e testado) |
| Trilha de fundo opcional (MusicGen) | FATO (implementado, não validado ao vivo) |
| Montagem final + thumbnail + SEO + checagem de risco | FATO |
| Upload automático ao YouTube | DOC (mencionado, não encadeado no código) |
| Persistência de tags de SEO | DOC (agente gera, nada salva — não existe campo no model) |
| Bloqueio de chamadas pagas por orçamento | Inexistente — gap confirmado, não é nem DOC |
| Renderer alternativo (Remotion/React) | Inexistente |
| Config de canal como arquivo versionado (`channel.yaml`) | Inexistente |

## 4. Matriz de reaproveitamento para o Mimingo World

| Componente atual | Reaproveitável? |
|---|---|
| `Channel`/`Video`/`Scene` (models) | Sim, direto — já suportam múltiplos canais e cenas por vídeo |
| Checkpoint de aprovação de roteiro | Sim, direto — mesmo princípio de custo zero antes de aprovar |
| Pipeline Celery (fases) | Parcial — a sequência de fases serve, mas a fase "visual por cena" precisa de um branch condicional (FLUX vs. Remotion) que não existe |
| `visual_generation.py` (FLUX + Ken Burns) | Não, para cenas com contagem exata — mantém valor para os outros canais/temas |
| Schema `modulos/modulo.json` | Parcial — precisa de campos novos (idioma, objetos educativos estruturados) antes de uso real |
| Agentes de roteiro/SEO/copyright | Sim, com ajuste de tom pedagógico — já são agnósticos de nicho |

## 5. Lacunas técnicas

1. Nenhum gate de orçamento antes de chamadas pagas (Replicate). **FATO**
2. Nenhuma abstração de renderer — introduzir Remotion exige um contrato novo backend↔Node, hoje inexistente. **FATO**
3. TTS configurado em inglês (`am_adam`) com roteiro em português — inconsistência já conhecida, ainda não corrigida. **FATO**
4. `modulo.json` não representa idioma/faixa de áudio nem objetos educativos como dado estruturado (só texto livre em `visual_prompt`) — o próprio rascunho do episódio 1 já reconhece essa limitação nas `style_notes`. **FATO**
5. Sem persistência de tags de SEO. **FATO**
6. Sem testes de nenhum tipo — relevante assim que entrar lógica determinística (contagem de objetos). **FATO**

## 6. Avaliação de compatibilidade com o Mimingo World

Compatível na camada de dados e de processo (canal → vídeo → cenas → aprovação). **Incompatível hoje** na camada de renderização visual: o pipeline atual não tem como garantir "exatamente 5 pinhas" nem reaproveitar um personagem com consistência visual entre cenas — FLUX gera de novo a cada chamada, sem memória de personagem. Esse é o ponto que decide se o episódio 1 sai do papel, não a estrutura de pastas.

## 7. Proposta incremental de arquitetura

Em vez da estrutura completa (`canais/`, `renderers/`) de uma vez, em 2 passos:

**Passo 1 — provar a peça de risco, isolada.** Um protótipo Remotion standalone (fora do backend, sem Celery, sem banco) que recebe uma contagem (1 a 5) e renderiza a cena com exatamente aquele número de pinhas usando os personagens reais do Mimingo Books. Se isso não convencer visualmente, nada mais da proposta importa.

**Passo 2 — só então formalizar a estrutura**, e de forma mínima:
```
canais/mimingo-world/CHARACTER_BIBLE.md   # conteúdo editorial, revisão humana via PR
modulos/mimingo-world-ep001/modulo.json   # schema v2, com objetos educativos estruturados
renderers/remotion/                        # só o necessário pro episódio 1
```
Sem criar `_template` de canal nem contrato genérico de "renderer plugável" ainda — isso é prematuro com um canal só e zero pipeline validada.

## 8. Alternativas gratuitas e custos

- Planejamento (roteiro, prompts) via Claude/ChatGPT: custo já pago pela assinatura, não por chamada de API nesta fase. **FATO**
- Remotion: tier gratuito para indivíduos/empresas até 3 pessoas — aplicável aqui. **HIPÓTESE a confirmar nos termos atuais da Remotion antes de depender disso.**
- TTS/imagem gerados por IA: têm custo de API se usados — para orçamento zero, a alternativa é narração humana própria + assets fixos (ilustrações já existentes do Mimingo Books), não geração por IA a cada cena. **RECOMENDAÇÃO**

## 9. Riscos e limitações

- Dublagem automática do YouTube para conteúdo infantil ("Made for Kids") não tem disponibilidade confirmada — não presumir. **HIPÓTESE, já sinalizada corretamente no planejamento original.**
- FLUX (ou qualquer gerador de imagem por prompt) não é confiável para contagem exata — risco direto para o conceito pedagógico do episódio 1. **FATO, mitigação = Remotion.**
- Sem gate de orçamento, qualquer execução acidental da pipeline atual sobre um vídeo do Mimingo World gera custo real mesmo com "orçamento zero" decidido. **FATO, risco operacional imediato.**

## 10. Estimativa preliminar de esforço (qualitativa)

| Item | Esforço |
|---|---|
| Protótipo Remotion isolado (contagem de pinhas) | Pequeno |
| Gate de orçamento por canal (`budget_cents` + checagem nas 3 tasks pagas) | Pequeno |
| Schema v2 do `modulo.json` (idioma, objetos estruturados) | Pequeno/médio |
| Contrato backend↔Remotion dentro da pipeline Celery | Médio |
| Biblioteca de assets articulados (rigging 2D) | Médio/grande — é o item mais subestimado da proposta original |

## 11. Estratégia de testes

Não testar geração de IA (não determinística). Testar o que é determinístico: a lógica de contagem/posicionamento de objetos no componente Remotion, e o gate de orçamento (nenhuma chamada paga deve passar quando `budget_cents == 0`). Isso cobre os dois pontos onde um bug é silencioso e caro.

## 12. Ordem recomendada de implementação

1. Protótipo Remotion isolado com 1 personagem e contagem 1–5.
2. Gate de orçamento (pequeno, desacoplado de tudo o resto, vale fazer já).
3. Validar visualmente o protótipo com os assets reais do Mimingo Books.
4. Só então: schema v2 do módulo + estrutura `canais/` mínima.
5. Integrar Remotion na pipeline Celery como um branch condicional por canal.
6. Decisão de internacionalização (en-US/dublagem) — não bloqueia os passos 1–5.

## 13. Decisões que precisam da aprovação de Silas

- Confirmar que o protótipo Remotion roda **fora** do backend por enquanto (sem tocar na pipeline existente).
- Confirmar narrador: voz própria/humana nesta fase (zero custo) em vez de TTS pago.
- Confirmar que a estrutura de pastas completa (`canais/`, `renderers/` genérico) só é criada depois do protótipo aprovado visualmente — não antes.
