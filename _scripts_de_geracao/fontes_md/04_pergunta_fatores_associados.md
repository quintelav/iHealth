# Pergunta de pesquisa — Padrões das imagens de esfregaço que podem determinar a LLA

## A pergunta que o grupo precisa responder

> **Quais são os padrões extraídos das imagens dos esfregaços de sangue no microscópio que podem determinar a
> leucemia linfoblástica aguda (LLA)?**

Para responder, o grupo deve cobrir 5 subperguntas:
1. **O que o hematologista espera ver?** Para cada critério morfológico (tamanho, contorno do núcleo, cromatina, nucléolos, citoplasma), qual direção a literatura espera na LLA? Use o `08_catalogo_de_padroes.csv`.
2. **O que os dados mostram?** Cada padrão separa LLA de normal, e na direção esperada? Célula a célula e, principalmente, **por paciente ou campo**.
3. **O padrão é da doença ou da foto?** Ele vale nos dois laboratórios (C-NMC e Taleqani), ou só separa porque cada laboratório fotografa de um jeito?
4. **O que o modelo de IA do iHealth parece usar?** Quanto da resposta do modelo os padrões explicam? Ele usa a coloração?
5. **O que o hematologista marca?** Nos critérios que as medidas automáticas não alcançam (citoplasma, nucléolos, forma do núcleo), o que os atributos marcados por especialistas mostram? Eles explicam os alarmes falsos do modelo?

**Entrega esperada:** um ranking dos padrões que **(a)** conferem com o esperado pelo hematologista, **(b)** separam LLA
por paciente/campo e **(c)** se mantêm de um laboratório para o outro, com o tamanho da amostra e as ressalvas. Feche com
uma recomendação ao iHealth: o que o modelo deve aprender, o que deve ignorar e que dados coletar.

## As bases para a pergunta

| Base | Uma linha por | Use para |
| :--- | :--- | :--- |
| `08_catalogo_de_padroes.csv` | padrão | **Comece por aqui:** o que cada padrão mede e o que se espera na LLA |
| `07_base_padroes_paciente_campo.csv` | paciente (C-NMC) ou campo de esfregaço (Taleqani) | **Base principal:** é onde a decisão é tomada; tem os padrões do esfregaço e os controles de aquisição |
| `06_base_caracteristicas_celula.csv` | célula | Descrever e visualizar os padrões célula a célula |
| `09_base_atributos_hematologista.csv` | célula | **Atributos marcados por hematologistas** (LeukemiaAttri e WBCAtt): cromatina, forma do núcleo, nucléolo, citoplasma, vacúolos |
| `02_predicoes_teste.csv` | célula de teste e modelo | Comparar os padrões com a resposta do modelo de IA |

Em planilha: `outputs/planilhas/iHealth_planilha_central.xlsx`, com as abas numeradas na ordem deste roteiro
(aba **3. Esperado × observado**; atributos dos hematologistas nas abas 5 e 6; entrega na aba **12. Ranking**).

## Os padrões, por critério do hematologista

| Grupo | Padrões (colunas) | Esperado na LLA |
| :--- | :--- | :--- |
| **Tamanho** | `diametro_px`, `area_px` | Maior (o linfoblasto é maior que o linfócito maduro) |
| **Forma e contorno** | `circularidade`, `solidez`, `reentrancias_contorno`, `profundidade_reentrancia`, `alongamento` | Contorno mais irregular, fendas (sobretudo na LLA L2) |
| **Cromatina** | `heterogeneidade_cromatina`, `textura_fina_cromatina`, `contraste_cromatina`, `fracao_cromatina_escura`, `entropia_cromatina` | Fina e homogênea (menos variação, menos cromatina condensada) |
| **Nucléolos** (aproximação) | `areas_claras_nucleo`, `fracao_areas_claras` | Mais nucléolos visíveis |
| **Esfregaço** (paciente/campo) | `fracao_celulas_grandes`, `fracao_cromatina_homogenea`, `variacao_tamanho_celulas`, `leucocitos_no_campo`, `variacao_tamanho_leucocitos`, `fracao_campo_leucocitos` | Mais células grandes e de cromatina fina; população monótona (células parecidas); mais leucócitos |
| **Coloração** | `brilho_medio`, `roxo_medio`, `vermelho_medio`, `verde_medio`, `azul_medio` | **Não deveria importar** (depende do corante e da câmera) |
| **Controle de aquisição** | `brilho_fundo`, `azul_fundo`, `vermelho_fundo`, `verde_fundo`, `brilho_hemacias`, `largura_imagem_px` | **Não deveria importar** (luz do microscópio, câmera, sessão de fotos) |
| **Marcados por hematologistas** (base 09) | `tamanho_celula`, `cromatina`, `forma_nucleo`, `nucleolo`, `citoplasma`, `basofilia_citoplasma`, `vacuolos` | Maior, cromatina aberta, núcleo irregular, nucléolo visível, citoplasma escasso |
| **Não medidos nas imagens** | razão núcleo/citoplasma, basofilia e vacúolos do citoplasma, tamanho em micrômetros | Ver seções 4 e 5 |

**Não use como padrão:**
- `n_celulas_medidas`: no C-NMC, pacientes com LLA têm mais células (mediana 111 contra 47), um efeito de como a base foi montada;
- `prob_*`, `sinalizada_*`: são respostas do modelo, não padrões da imagem;
- `particao`, `papel`, `fold_cv`, `id_grupo`: são só a organização do treino;
- `tipo_celula`, `diagnostico`, `subtipo_lla`: carregam o próprio alvo.

## O que a equipe já sabe

**Resumo:** os dados **conseguem responder**. Nas imagens medidas, três padrões conferem com o que o hematologista espera,
nos dois laboratórios e por paciente/campo: **células maiores**, **cromatina fina e homogênea** e **população monótona**
(células parecidas entre si). Nos atributos marcados por hematologistas (base 09), o **núcleo irregular** e a **cromatina
aberta** são os sinais mais fortes do linfoblasto, e só os atributos já reconhecem o linfoblasto com AUC 0,93. As medidas
automáticas não captaram o contorno irregular: é uma limitação da medida, não do critério. E há uma armadilha forte: **a cor e
a forma de fotografar separam LLA dentro de um laboratório**, sem nada a ver com a doença.

Análise preliminar feita pela equipe em 2026-10-12. O notebook `04_notebooks/02_fatores_associados.ipynb` reproduz tudo.

---

## 1. Esperado × observado

AUC de cada padrão sozinho, **por paciente (C-NMC, 101) ou campo (Taleqani, 2.921 com células)**. 0,5 = não separa; acima
de 0,5 = maior na LLA; abaixo de 0,5 = menor na LLA (0,24 equivale a 0,76 na direção contrária).

| Padrão | Esperado na LLA | C-NMC | Taleqani | Confere nos 2? |
| :--- | :--- | ---: | ---: | :---: |
| **Diâmetro** | maior | **0,76** | **0,70** | ✅ |
| **Esfregaço: % de células grandes** | maior | **0,78** | 0,60 | ✅ |
| **Esfregaço: variação de tamanho entre células** | menor (população monótona) | **0,12** | **0,21** | ✅ |
| **Textura fina da cromatina** | menor | **0,25** | **0,29** | ✅ |
| **Contraste da cromatina** | menor | 0,34 | **0,24** | ✅ |
| **Heterogeneidade da cromatina** | menor | 0,45 | **0,24** | ✅ |
| Esfregaço: % com cromatina homogênea | maior | 0,58 | **0,71** | ✅ |
| Áreas claras no núcleo (nucléolos) | mais | 0,61 | 0,53 | ✅ fraco |
| Circularidade | menor (contorno irregular) | 0,56 | 0,54 | ❌ |
| Reentrâncias do contorno | mais | 0,41 | 0,45 | ❌ (o contrário) |
| Azul médio da célula | não deveria importar | 0,47 | **0,91** | ⚠️ só no Taleqani |
| Brilho médio da célula | não deveria importar | **0,37** | **0,69** | ⚠️ direção oposta |
| Controle: azul do fundo do campo | não deveria importar | — | **0,74** | ⚠️ atalho |

- **Tamanho:** por paciente, no C-NMC, a % de LLA vai de 29% no quintil de células menores para 80–85% nos dois maiores.
- **População monótona:** é o padrão mais forte por paciente no C-NMC. Na LLA, os blastos são parecidos entre si; no sangue
  normal convivem células diferentes. No Taleqani, os campos benignos têm vários tipos de leucócito (incluindo neutrófilos),
  o que reforça esse efeito.
- **Contorno:** as reentrâncias vão na direção contrária, porque os neutrófilos dos campos benignos têm núcleo segmentado.
  As medidas simples de contorno não capturam o "núcleo clivado" do blasto.
- **Nucléolos:** a aproximação (áreas claras no núcleo) é grosseira e quase não separa.

## 2. Padrão da doença ou da foto?

### 2.1 Atalhos de aquisição encontrados
- **Fotos de 2560×1920 pixels** só existem em campos benignos (39) e de pró-B (7); os outros 3.196 têm 1024×768.
- **Células de pró-B muito mais claras** (brilho mediano 202, contra ~150 nos outros subtipos e nos benignos), com coloração
  rosada e barra de escala diferente nas fotos.
- **O azul do fundo do campo** (plasma, fora das células) separa campos com LLA com AUC 0,74. O fundo não tem nada a ver com a
  doença: indica sessões de fotos diferentes.

### 2.2 O teste que decide: aprender num laboratório e testar no outro
Regressão logística com os padrões padronizados dentro de cada centro (AUC por célula):

| Padrões | Treino Taleqani → teste C-NMC | Treino C-NMC → teste Taleqani |
| :--- | ---: | ---: |
| **Tamanho** | **0,79** | **0,64** |
| Nucléolos (aproximação) | 0,65 | 0,63 |
| Forma e contorno | 0,59 | 0,47 |
| Cromatina | 0,53 | 0,71 |
| **Coloração** | **0,53** | **0,50** |
| Todos juntos | **0,44** (pior que o acaso) | 0,76 |

O tamanho é o padrão que mais atravessa laboratórios. A coloração não se transfere, e misturar tudo pode piorar: o modelo
"aprende" a cor do Taleqani e erra no C-NMC.

## 3. Os padrões explicam a LLA tanto quanto o modelo de IA?

| Padrões (por paciente/campo, teste) | C-NMC | Taleqani |
| :--- | ---: | ---: |
| Tamanho | 0,68 | 0,84 |
| Cromatina | 0,52 | 0,85 |
| Morfologia (sem coloração) | 0,68 | 0,89 |
| Todos | 0,70 | 0,92 |
| **Modelo de imagem (produção)** | **0,957** | **0,999** |

**O que o modelo parece usar** (quanto da resposta do modelo os padrões explicam, R²):

| Padrões | C-NMC | Taleqani |
| :--- | ---: | ---: |
| Tamanho | 38% | 25% |
| Coloração | 7% | **50%** |
| Morfologia (sem coloração) | 41% | 51% |
| Todos | 42% | 66% |

- O modelo enxerga muito mais do que as medidas simples (detalhes do núcleo, nucléolos, textura fina).
- No Taleqani, **a coloração sozinha explica metade da resposta do modelo**: o modelo também usa a "marca" do laboratório.
  Isso ajuda a entender por que ele perde calibração num laboratório novo (ALL-IDB: AUC 0,94, mas nenhum campo sinalizado
  sem recalibrar).

## 4. O que o hematologista marca (base 09)

Para os critérios que as medidas automáticas não alcançam, o pacote traz duas bases públicas com atributos marcados por
hematologistas, célula a célula:

- **LeukemiaAttri** (MICCAI 2024; ITU e Chughtai Lab, Lahore, Paquistão): 10.116 células de esfregaços de 47 pacientes com
  leucemia (19 com LLA), com tipo de célula e 7 atributos. Treino e teste dos autores têm pacientes diferentes.
- **WBCAtt** (NeurIPS 2023): 10.298 leucócitos **normais** do PBC (Barcelona) com 11 atributos, entre eles a relação
  núcleo/citoplasma. Os 607 linfócitos do PBC que o modelo do iHealth avaliou estão ligados à resposta dele.

### 4.1 Linfoblasto × linfócito (LeukemiaAttri)
% de linfoblastos entre as células linfoides (1.702 linfoblastos e 316 linfócitos). A última coluna compara blastos e
linfócitos **do mesmo paciente** (só os 19 com LLA), para tirar a diferença entre pacientes:

| Atributo | Valor | % linfoblastos (todos) | % linfoblastos (só pacientes com LLA) |
| :--- | :--- | ---: | ---: |
| **Cromatina** | aberta (fina) | **100%** (1.342) | **100%** |
| | grosseira | 53% | 73% |
| **Forma do núcleo** | irregular | **98%** (1.615) | **99%** |
| | regular | 31% | 53% |
| **Tamanho** | médio ou grande | **97%** | **98%** |
| | pequeno | 68% | 84% |
| Nucléolo | proeminente | 100% (só 53 células) | 100% |
| Vacúolos | presentes | 100% (só 24 células) | 100% |
| Citoplasma | escasso | 83% | 93% |
| | abundante | 88% | 91% |

- **Nenhum linfócito tem cromatina aberta**, e 93% dos linfoblastos têm núcleo irregular. Só os atributos, numa regressão
  logística, reconhecem o linfoblasto com **AUC 0,93** no teste dos autores (forma do núcleo sozinha: 0,89; tamanho: 0,82).
- **Citoplasma escasso não separa** linfoblasto de linfócito: os dois são células linfoides de pouco citoplasma. A razão
  núcleo/citoplasma separa a linhagem linfoide da mieloide, não o blasto do linfócito.
- **Nucléolo visível é raro** nesta base (3% dos linfoblastos): forte quando aparece, mas pega poucos casos.
- **Contraste com as medidas automáticas (seção 1):** o contorno irregular quase não apareceu nas medidas, mas é o sinal
  mais forte no olho do hematologista. Isso mostra o limite da medida automática, não do critério.

### 4.2 Por que o modelo dá alarme falso em linfócitos normais? (WBCAtt × iHealth)
Dos 607 linfócitos normais do PBC, o modelo em produção sinalizou 84 (14%):

| Atributo do linfócito normal | % sinalizados como LLA |
| :--- | ---: |
| Núcleo redondo | 11% |
| Núcleo entalhado | 22% |
| Núcleo irregular | **39%** |
| Relação núcleo/citoplasma baixa | 2% |
| Relação núcleo/citoplasma alta | 15% |
| Citoplasma azul-arroxeado | 6% |
| Citoplasma azul | 19% |

O modelo erra mais justamente nos linfócitos normais que **parecem blastos** aos olhos do especialista (núcleo irregular,
pouco citoplasma). Ele aprendeu critérios parecidos com os do hematologista, mas também reage à cor do citoplasma.

### 4.3 Ressalvas
- LeukemiaAttri: o paciente foi inferido do nome do arquivo (os autores não documentam). A licença dos dados não está
  declarada no repositório: use só para ensino e pesquisa, sem redistribuir as imagens.
- Os atributos são binários ou de 3 níveis, marcados por olho: há subjetividade entre especialistas.
- WBCAtt só tem células normais: serve para descrever o normal e os alarmes falsos, não para comparar com LLA.

## 5. O que ainda não dá para responder

| Critério do hematologista | Situação | O que seria preciso |
| :--- | :--- | :--- |
| Razão núcleo/citoplasma, basofilia, vacúolos **nas imagens do iHealth** | Só como atributo marcado em outras bases (09); nas imagens do C-NMC e do Taleqani o recorte fica no núcleo | Segmentação de núcleo e citoplasma nas imagens do iHealth |
| Nucléolos medidos na imagem | A aproximação por áreas claras confunde falhas de coloração; marcado por especialista no LeukemiaAttri | Marcação nas imagens do iHealth |
| Tamanho real | As bases não informam micrômetros por pixel | Escala do microscópio (µm/pixel) |
| Paciente no Taleqani | A base não informa; usamos pseudo-pacientes por cor | Mapeamento campo → paciente |
| Idade, sexo, hemograma | Nenhuma base de imagem traz | Dados clínicos do piloto |

---

## 6. Plano de trabalho para o grupo
1. **Leia o catálogo** (`08`) e escreva, com as suas palavras, o que o hematologista espera para cada padrão.
2. **Esperado × observado por paciente/campo** (`07`, ou a aba 3 da planilha central), com intervalo de confiança por bootstrap de
   pacientes ou pseudo-pacientes.
3. **Teste de laboratório:** repita no Taleqani só com fotos de 1024 px e compare os padrões com os controles de aquisição.
   Treine num centro e teste no outro.
4. **Compare com o modelo de IA:** quanto os padrões explicam da decisão do modelo? Em que pacientes o modelo erra, e os
   padrões deles são diferentes?
5. **Atributos do hematologista** (`09` ou abas 5 e 6 da planilha central): confirme os critérios clássicos e compare com as medidas automáticas.
   Quais atributos explicam os alarmes falsos do modelo nos linfócitos normais do PBC?
6. **Ranking final e recomendação** ao iHealth.

## 7. Proposta de entrega
1. **Ranking dos padrões** que determinam a LLA: confere com o esperado? Separa por paciente/campo? Vale nos dois laboratórios?
2. **Lista de atalhos de laboratório** encontrados (cor, fundo, tamanho da foto, número de células), com a evidência.
3. **Comparação com o modelo de IA:** o que ele captura a mais, onde ele pode estar usando atalhos e quais linfócitos
   normais ele confunde com blasto (atributos do WBCAtt).
4. **Recomendação ao iHealth:** padrões que o modelo deve aprender (tamanho, cromatina, população monótona), o que deve
   ignorar (coloração do laboratório) e que dados coletar no piloto (escala em µm, segmentação do citoplasma, revisão de
   hematologista, dados clínicos).
