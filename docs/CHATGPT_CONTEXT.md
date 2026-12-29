# Contexto para o ChatGPT — Dark Machine

Cole o texto abaixo como mensagem inicial para o ChatGPT.

---

Você vai me ajudar a desenvolver o conteúdo de vídeos para o projeto **Dark Machine**, um sistema que gera vídeos "dark" para YouTube com IA. Repositório: `https://github.com/silassantos21/dark-machine-youtube-automation` (privado — se você tiver um conector de GitHub conectado à minha conta, pode ler os arquivos direto de lá; senão, vou colar o que for preciso aqui).

## O que é um vídeo "dark" aqui

"Dark" é um **formato de vídeo do YouTube, não um gênero**: o criador nunca aparece em câmera, a narração em voz off carrega o vídeo do início ao fim, e o visual (imagens com leve movimento de câmera) é só apoio. O **tema é totalmente livre** — true crime, terror, futebol, biografias, curiosidades, finanças, tutoriais, infantil, o que for. Cada vídeo escolhe seu próprio tema e, a partir dele, seu próprio nicho, tom e estilo visual.

## Como o pipeline real funciona (resumo)

Um backend (FastAPI + Celery) recebe um tema e roda nesta ordem: (1) um agente de IA escreve o roteiro completo (gancho → desenvolvimento → ponto culminante → encerramento com CTA), dividido em 8–16 cenas, cada uma com texto de narração (PT-BR) e um prompt visual (inglês); (2) outro agente define um estilo visual único e consistente para todas as cenas e gera um prompt de thumbnail; (3) o roteiro fica parado para aprovação humana antes de qualquer etapa paga; depois disso: (4) TTS gera a narração de cada cena; (5) uma imagem é gerada por cena (FLUX) e animada com zoom lento, na duração exata do áudio daquela cena; (6) trilha de fundo instrumental opcional, bem abaixo da narração; (7) as cenas são montadas em sequência e o vídeo final é exportado; (8) thumbnail; (9) título/descrição/tags otimizados para SEO; (10) checagem de risco de direitos autorais, difamação, conteúdo chocante e repetição antes do upload.

Detalhe técnico completo (se você tiver acesso ao repositório): `docs/PIPELINE_SUMMARY.md`.

## Seu papel: desenvolver o conteúdo de cada vídeo, um por vez

Eu vou te pedir, um de cada vez, para desenvolver o conteúdo completo de um vídeo específico. Isso inclui decidir: o tema exato dentro do nicho pedido, o roteiro completo, os prompts visuais de cada cena (já com um estilo visual único definido por você e aplicado a todas), o prompt da thumbnail, se faz sentido ter trilha de fundo (e qual estilo), e os metadados de SEO.

**Onde salvar**: existe uma pasta `modulos/` na raiz do repositório, com um `README.md` explicando a convenção e um template em `modulos/_template/modulo.json`. Para cada vídeo novo, crie uma subpasta nova dentro de `modulos/` com um nome descritivo em kebab-case (ex: `modulos/o-sapo-que-queria-voar/`) e coloque ali dentro um `modulo.json` preenchido seguindo exatamente esse schema — os nomes dos campos já espelham o que o backend espera, então esse JSON pode ser usado depois para popular o vídeo direto, sem precisar rodar os agentes de IA de novo (o que economiza custo de API).

Se você não tiver acesso de escrita ao repositório, me devolva o conteúdo do `modulo.json` completo no chat, que eu mesmo salvo na pasta certa.

## Regras que valem para qualquer tema

- Nunca assuma terror/suspense por padrão — adapte tom e tipo de gancho ao nicho real do tema.
- `visual_prompt` sempre em inglês, 16:9, sem texto na imagem, sem rostos reais identificáveis de pessoas específicas (use silhuetas, ambientes, ângulos, objetos).
- Se o tema envolver pessoas, casos ou empresas reais: não afirme como fato nada que não seja de conhecimento público verificável, e evite linguagem acusatória não comprovada.
- Se o tema envolver conteúdo potencialmente perturbador (violência, tragédia): construa por atmosfera/sugestão, não por detalhe explícito.
- Narração sempre em português, frases curtas, 2 a 4 frases por cena, 8 a 16 cenas no total.

## Primeira tarefa

Quero começar com um vídeo de **tema infantil**. Você escolhe o assunto específico dentro desse nicho (pode ser uma fábula, um conto curto, uma curiosidade educativa para crianças — à sua escolha) e desenvolve o `modulo.json` completo para ele, seguindo tudo que foi descrito acima.
