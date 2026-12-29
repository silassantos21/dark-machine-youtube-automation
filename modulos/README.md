# Módulos

Cada subpasta aqui dentro é **um vídeo/tema específico** do modo "dark" já desenvolvido (roteiro, prompts visuais, thumbnail, SEO), pronto para ser conferido e depois usado para alimentar o backend — sem precisar rodar os agentes de IA do pipeline de novo.

## Convenção

- Uma subpasta por vídeo, nome em kebab-case descrevendo o tema específico (ex: `modulos/o-sapo-que-queria-voar/`).
- Dentro de cada subpasta, um arquivo `modulo.json` seguindo o schema abaixo (template pronto em [`_template/modulo.json`](_template/modulo.json)).
- `notas.md` é opcional, para qualquer anotação de estilo/referência que não caiba no JSON.

## Schema de `modulo.json`

Os nomes de campo espelham o que o backend já usa (`Video`/`Scene` em `backend/app/models/`), para que o conteúdo possa ser copiado direto para lá depois, sem precisar rodar o `ScriptWriterAgent`/`VisualDirectorAgent`/`SEOOptimizationAgent` de novo:

| Campo | Vem de | Descrição |
|---|---|---|
| `theme` | `Video.theme` | O tema específico deste vídeo (não o nicho geral) |
| `niche` | — (novo, só para contexto) | Nicho detectado (ex: "infantil", "true crime", "futebol") |
| `title` | `Video.title` | Título do vídeo |
| `script` | `Video.script` | Roteiro completo, markdown, com os 4 blocos (gancho → desenvolvimento → ponto culminante → encerramento com CTA) |
| `scenes[].narration_text` | `Scene.narration_text` | Texto exato a ser narrado nessa cena (PT-BR) |
| `scenes[].visual_prompt` | `Scene.visual_prompt` | Prompt de imagem em inglês, 16:9, sem texto, sem rostos reais identificáveis, já no estilo visual escolhido para este vídeo |
| `thumbnail_prompt` | `Video.thumbnail_prompt` | Prompt da imagem de thumbnail |
| `music_prompt` | `Video.music_prompt` | Estilo da trilha de fundo instrumental sugerida, ou `null` se não quiser trilha |
| `seo.title` / `seo.description` / `seo.tags` | `SEOOptimizationAgent` | Metadados otimizados para o YouTube |
| `style_notes` | — (novo, só para contexto) | Direção de arte/estilo visual consistente usado em todas as cenas deste vídeo, e qualquer outra nota relevante |

Ver [`docs/PIPELINE_SUMMARY.md`](../docs/PIPELINE_SUMMARY.md) para o detalhe de como cada um desses campos é usado no pipeline real.
