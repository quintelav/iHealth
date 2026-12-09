# CRISP-DM — iHealth: triagem de leucemia linfoblástica aguda com IA

**Versão inicial · 2026-10-12** · Documento vivo: cada fase termina com o que já foi feito pela equipe do iHealth
e com perguntas em aberto para os alunos do FAP trabalharem.

> O CRISP-DM (*Cross-Industry Standard Process for Data Mining*) organiza um projeto de dados em 6 fases que se
> repetem em ciclo: **Negócio → Dados → Preparação → Modelagem → Avaliação → Implantação**. No iHealth o ciclo
> já rodou 7 vezes (versões v1.1 a v6 do modelo). Este documento registra onde cada fase está.

| Fase | Situação | Onde aparece nos dados |
| :--- | :--- | :--- |
| 1. Entendimento do negócio | ✅ definido · revisar metas | — |
| 2. Entendimento dos dados | ✅ feito pela equipe · **aberto para os alunos** | `01_catalogo_celulas.csv`, `06`, `07`, `08_catalogo_de_padroes.csv` |
| 3. Preparação dos dados | ✅ feito para imagens · **pseudo-pacientes e rótulos de campo ainda são aproximações** | `01_catalogo_celulas.csv`, `originais/` |
| 4. Modelagem | ✅ 7 versões | `03_historico_treino.csv` |
| 5. Avaliação | 🔄 contínua | `02_predicoes_teste.csv`, `04_metricas_por_versao.csv`, `05_auditoria_por_laboratorio.csv` |
| 6. Implantação | 🔄 API em fase de pesquisa (MVP congelado) | — |

---

## 1. Entendimento do negócio

### 1.1 Contexto
A **leucemia linfoblástica aguda (LLA)** é o câncer mais comum na infância. Ela começa na medula óssea, que passa a
produzir linfoblastos (células imaturas) no lugar das células normais, e muitas vezes aparece no sangue periférico.
O diagnóstico começa com o hemograma e a análise do esfregaço de sangue no microscópio, feita por um profissional
treinado. Fora dos grandes centros faltam hematologistas, e a leitura do esfregaço é demorada e depende da experiência
de quem olha.

O **iHealth** recebe fotos de campos de esfregaço de sangue periférico (aumento de 100×). A IA:
1. recorta cada leucócito da foto;
2. dá a cada célula uma **probabilidade de ser um linfoblasto de LLA**;
3. junta as células do paciente (média) e decide se o caso deve ser **sinalizado** para o hematologista.

O sistema **não dá diagnóstico**. Ele prioriza quais lâminas o especialista deve olhar primeiro.

### 1.2 Partes interessadas
| Quem | O que precisa |
| :--- | :--- |
| Paciente | Não ter uma LLA ignorada (falso negativo) e não passar por exames invasivos (mielograma) sem necessidade (falso positivo) |
| Laboratório de análises clínicas | Uma resposta rápida, que funcione com o microscópio e a coloração **do próprio laboratório** |
| Hematologista | Receber lâminas sinalizadas que façam sentido, sem a fila lotada de casos normais |
| Gestão do iHealth | Custo baixo (CPU, sem GPU), conformidade com LGPD e ANVISA, calibração simples em cada laboratório novo |

### 1.3 Objetivo de negócio → objetivo de dados
| Objetivo de negócio | Tradução para dados | Métrica |
| :--- | :--- | :--- |
| Não deixar LLA passar | Sinalizar quase todos os pacientes com LLA | **Sensibilidade ≥ 90%** (o limiar é escolhido para isso no treino) |
| Não lotar o hematologista | Não sinalizar pacientes normais | Especificidade ≥ 80% por paciente |
| Funcionar em qualquer laboratório | Desempenho parecido em hospitais que o modelo nunca viu | Métricas separadas por laboratório; calibração com ≥ 20 controles normais |
| Saber quando não confiar | Avisar quando a célula é diferente das do treino | Detector "fora do domínio" |
| Custo baixo | Inferência em CPU | ≈ 0,9 s por célula sem TTA |

**Por que sensibilidade é a métrica principal?** Os dois erros não custam o mesmo. Um falso negativo (LLA não
sinalizada) atrasa o tratamento de uma doença que evolui em semanas. Um falso positivo custa uma revisão do
hematologista. Por isso o limiar é escolhido para garantir sensibilidade alta, e a especificidade é o que sobra.

### 1.4 A pergunta de análise de dados do FAP
> **Quais são os padrões extraídos das imagens dos esfregaços de sangue no microscópio que podem determinar a leucemia linfoblástica aguda (LLA)?**

- **Alvo:** coluna `lla` de `07_base_padroes_paciente_campo.csv` (uma linha por paciente ou campo).
- **Padrões:** tamanho, contorno, cromatina, nucléolos (aproximação) e cor de cada célula; padrões do esfregaço inteiro (% de células grandes, população monótona, leucócitos no campo); controles da foto (fundo, tamanho da imagem). O `08_catalogo_de_padroes.csv` diz o que o hematologista espera de cada um.
- **Por que importa para o produto:** separa o que o modelo deve aprender (biologia que vale em qualquer
  laboratório) do que é atalho (a "marca" de cada laboratório), que é exatamente o que derruba o modelo num hospital novo.

Subperguntas, colunas e entrega esperada: `04_pergunta_fatores_associados.md`.

### 1.5 Restrições e riscos
- **Regulação:** software que apoia decisão clínica pode ser enquadrado como dispositivo médico (ANVISA, RDC 657/2022).
  Por isso o produto está em **fase de pesquisa**.
- **Licenças:** várias bases são de uso não comercial. Elas servem para pesquisa e ensino, não para um produto comercial.
- **LGPD:** imagens de exames são dados sensíveis de saúde. Este pacote usa **apenas bases públicas anonimizadas**.
- **Mudança de laboratório:** cada laboratório tem microscópio, câmera e corante próprios. O maior risco técnico do
  projeto é o modelo aprender a "cara" dos laboratórios do treino em vez da doença.

### 1.6 Perguntas para os alunos
- Qual é o custo de um falso negativo em comparação com um falso positivo? Dá para expressar isso em dias até o tratamento?
- Se um laboratório novo precisa fotografar 20 lâminas normais para calibrar o sistema, isso é aceitável? Quanto custa?

---

## 2. Entendimento dos dados

### 2.1 Fontes
O modelo aprende com **imagens de células**. Este pacote traz o **catálogo** dessas células, as **medidas** de cada
uma e as **saídas do modelo**. As imagens não vão junto.

| Centro | País | Células | Pacientes/campos | Conteúdo | Papel |
| :--- | :--- | ---: | ---: | :--- | :--- |
| C-NMC 2019 (ISBI) | Índia | 12.528 | 101 pacientes (60 com LLA) | Células já segmentadas sobre fundo preto | Treino e teste interno |
| Taleqani | Irã | 16.431 | 2.921 campos, 90 pseudo-pacientes | Campos de esfregaço com LLA-B (3 subtipos) e benignos; **sem paciente** | Treino e teste interno |
| PBC | Espanha | 607 | — | Linfócitos normais | Teste externo (especificidade) |
| LMU | Alemanha | 5.237 | — | Linfócitos normais e mieloblastos (LMA) | Teste externo ⚠️ contaminado |
| MLL23 | Alemanha | 3.213 | — | Linfócitos normais, reativos e neoplásicos | Teste externo |
| KU-Optofil | Turquia | 4.852 | 276 pacientes | Linfócitos normais e reativos; blastos | Teste externo |
| ALL-IDB | Itália | 751 | 105 campos + 260 células | LLA e normais | Teste externo: **único 3º centro com LLA** |

Total: **43.619 células** de 7 laboratórios.

Para os critérios que as medidas automáticas não alcançam, o pacote traz ainda **atributos marcados por hematologistas**
(`09_base_atributos_hematologista.csv`): LeukemiaAttri (10.116 células de 47 pacientes com leucemia, 19 com LLA, Paquistão)
e WBCAtt (10.298 leucócitos normais do PBC, Barcelona).

### 2.2 O que já se sabe sobre os dados
- **Muitas células por paciente:** no C-NMC, de 5 a 757 células por paciente (mediana 92). Separar treino e teste
  por célula inflaria as métricas, por isso existe `id_grupo`.
- **Sem paciente no Taleqani:** os nomes dos arquivos se repetem entre pacientes. A equipe agrupou os campos por
  cor (k-means) em 90 **pseudo-pacientes**. É uma aproximação: os números do Taleqani podem ser otimistas.
- **Rótulo do campo, não da célula:** no Taleqani e no ALL-IDB1 a célula herda o rótulo do campo. Um campo com LLA pode ter linfócitos normais.
- **Sem dados clínicos:** nenhuma base informa idade, sexo ou hemograma.
- **Atalho de aquisição no C-NMC:** as células com LLA e as normais vieram de fontes/protocolos diferentes. Um
  modelo treinado só no C-NMC aprende parte dessa diferença de aparência (relatórios v3 e v4).
- **Cada laboratório tem outra escala e outra cor.** No C-NMC, uma célula mede ~200 pixels de diâmetro; no Taleqani, ~85.
- **Atalhos de aquisição no Taleqani:** fotos de 2560×1920 só em campos benignos e pró-B; células do pró-B bem mais claras; o azul do fundo do campo separa LLA (AUC 0,74).
- **Campos "benignos" do Taleqani** têm vários tipos de leucócito (neutrófilos, linfócitos), não só linfócitos.
- **No olho do hematologista** (LeukemiaAttri), nenhum linfócito tem cromatina aberta e 93% dos linfoblastos têm núcleo irregular; só os atributos reconhecem o linfoblasto com AUC 0,93.

### 2.3 Perguntas para os alunos (análise exploratória)
1. Quantos pacientes com e sem LLA há no C-NMC? Quantas células cada grupo tem? A proporção de LLA é a mesma contando células e contando pacientes?
2. Como as medidas (tamanho, cromatina, cor) se distribuem em cada centro? Faça boxplots lado a lado.
3. No Taleqani, os subtipos (pré-B precoce, pré-B, pró-B) têm medidas diferentes? Algum subtipo foi fotografado de um jeito diferente?
4. Quantas células por campo o recorte automático encontra? Quantos campos ficaram sem nenhuma célula?
5. Quais centros servem para medir sensibilidade e quais só servem para especificidade?

---

## 3. Preparação dos dados

### 3.1 O que a equipe já fez (pipeline do modelo)
| Etapa | Por quê |
| :--- | :--- |
| Recorte das células: no C-NMC, maior contorno + margem; no Taleqani, mapa "magenta" + Otsu + contorno convexo (`extract_cells`) | Todas as células chegam ao modelo no mesmo formato: célula sobre fundo preto |
| Nos centros externos com fundo (PBC, LMU, MLL23, KU), segmentação do leucócito e fundo pintado de preto | Imitar o formato do C-NMC |
| **Split fixo por paciente** desde a v3 (`originais/manifest_v6.csv`), com 5 folds no treino | Teste honesto e comparável entre versões |
| Pseudo-pacientes no Taleqani (k-means por cor, ~36 campos por grupo) | Evitar que campos do mesmo paciente caiam no treino e no teste |
| Limiares escolhidos nas predições fora da amostra (OOF), nunca no teste | O teste fica limpo para a avaliação final |
| Padrões morfológicos de cada célula, do esfregaço e controles da foto (só para o FAP; o modelo não usa) | Responder à pergunta de pesquisa com tabelas |

### 3.2 O que ainda está em aberto (bom trabalho para os alunos)
- **Padronizar os padrões por centro** (z-score) e discutir se isso é suficiente para comparar laboratórios.
- **Separar padrão da doença de padrão da foto:** refazer as análises do Taleqani só com fotos de 1024 px.
- **Detectar recortes ruins** no Taleqani (fragmentos, hemácias) com `solidez` e `area_px`.
- **Agregar por paciente** de outras formas (mediana, % de células acima do limiar) e comparar.
- Documentar as decisões num notebook reprodutível.

---

## 4. Modelagem

### 4.1 Abordagem
- **Rede neural pré-treinada em hematologia** (DinoBloom-S, um ViT treinado sem rótulos em imagens de células do sangue) com uma saída: P(LLA).
- **Ajuste fino em 2 etapas:** primeiro só a última camada, depois a rede inteira.
- **Ensemble:** a média dos 5 modelos (um por fold) é mais estável que um só.
- **Limiares por tipo de amostra** (v5.1): célula 0,648; paciente do C-NMC 0,663; campo de esfregaço 0,773.
- Treino na GPU gratuita do Kaggle (T4); cada rodada leva cerca de 2 horas.

### 4.2 Histórico de versões
| Versão | Data | O que mudou | Resultado principal |
| :--- | :--- | :--- | :--- |
| v1.1 | 02/09 | Piloto: 200 imagens, 4 pacientes, CNN + PyCaret | AUC 0,885, mas com split por imagem (vazamento) |
| v1.2 | 02/09 | 2.300 imagens, 15 pacientes | Holdout 0,845, K-Fold 0,689, LOO 0,875: **com poucos pacientes, a estimativa é instável** |
| v3 | 23/09 | ResNet50, C-NMC completo, protocolo rigoroso | AUC 0,932 por célula no C-NMC, mas **especificidade de 0,02 no PBC**: aprendeu o atalho do C-NMC |
| v4 | 23/09 | Normalização de cor, augmentation forte, cinza | **Experimento negativo**: piorou o C-NMC e não resolveu os laboratórios externos |
| **v5_ft** | 25/09 | DinoBloom-S + treino com C-NMC **e** Taleqani | Especificidade no PBC 0,02 → **0,86**; AUC por paciente 0,957. **Em produção** |
| v6_s / v6_b | 27/09 | Mais épocas / modelo maior | Não melhoraram a generalização. Não foram para produção |

As curvas de aprendizado de cada modelo estão em `03_historico_treino.csv`.

### 4.3 Perguntas para os alunos
- Plote `loss_treino` e `auc_valid_cnmc` por época. Em que época cada modelo parou de melhorar? Há sinal de overfitting?
- Os 5 folds de um mesmo modelo terminam parecidos? O que a diferença entre folds diz sobre a incerteza?
- **Modelo tabular:** só com os padrões extraídos (tamanho, cromatina, população monótona), um modelo simples consegue prever LLA por paciente? Qual é o AUC? Isso mostra quanto a imagem acrescenta.
- **O que o modelo usa:** quanto da resposta do modelo os padrões explicam? No Taleqani, só a coloração explica metade dela.

---

## 5. Avaliação

### 5.1 Modelo em produção (v5_ft), em pacientes e campos que ele nunca viu
| Teste | Unidades | AUC | Sensibilidade | Especificidade |
| :--- | ---: | ---: | ---: | ---: |
| C-NMC, 43 pacientes, por paciente | 43 | 0,957 | 0,83 (19 de 23) | 0,95 (19 de 20) |
| C-NMC, 28 pacientes novos, por paciente | 28 | 0,897 | 0,69 (9 de 13) | 0,93 (14 de 15) |
| Taleqani teste, por campo | 686 | 0,999 | 0,93 | 1,00 (só 3 pseudo-pacientes benignos) |
| **ALL-IDB1 (Itália), por campo, limiar padrão** | 105 | 0,940 | **0,00** | 1,00 |
| ALL-IDB1, limiar calibrado com 20 controles normais | 105 | — | 0,87 | 0,90 |
| ALL-IDB2 (Itália), por célula, limiar padrão | 260 | 0,885 | 0,46 | 0,96 |

Os números saem de `02_predicoes_teste.csv` e `05_auditoria_por_laboratorio.csv`, e os alunos podem recalculá-los.

### 5.2 O mesmo modelo em cada laboratório (linfócitos normais, especificidade por célula)
| Laboratório | Células | Especificidade | % fora do domínio |
| :--- | ---: | ---: | ---: |
| PBC (Espanha) | 607 | 0,86 | 93% |
| KU-Optofil (Turquia) | 3.000 | 0,94 | 93% |
| MLL23 (Alemanha) | 3.000 | **0,69** | 98% |
| LMU (Alemanha) ⚠️ | 1.969 | 0,96 (otimista: imagens no pré-treino) | 88% |
| C-NMC teste (referência) | 1.343 | 0,80 | 1% |

- **A especificidade varia de 0,69 a 0,94** entre laboratórios de pessoas sem leucemia.
- **No 3º centro com LLA (ALL-IDB), o modelo ordena bem (AUC 0,94), mas as probabilidades caem em bloco**, e o limiar padrão não sinaliza nenhum campo. O problema é de **calibração entre laboratórios**, não de ordenação.
- O detector "fora do domínio" marca ~1% das células dos centros de treino e 88–98% das de qualquer laboratório novo: ele avisa quando a calibração é necessária.

### 5.3 Outras células (o modelo não foi treinado para elas)
| Grupo | % sinalizada como LLA |
| :--- | ---: |
| Mieloblastos de LMA (LMU) | 8% |
| Blastos de linhagem desconhecida (KU) | 34% |
| Linfócitos neoplásicos, não LLA (MLL23) | 68% |
| Linfócitos reativos (KU / MLL23) | 21% / 24% |

O modelo **não é um detector de leucemia em geral**: quase não sinaliza mieloblastos.

### 5.4 Decisão sobre a v6
Os candidatos v6_s e v6_b não melhoraram a generalização. O v6_b subiu a sensibilidade por paciente no C-NMC
(0,91 contra 0,83), mas a especificidade caiu de 0,95 para 0,75 e ele é ~4× mais lento. A produção foi mantida.

### 5.5 Perguntas para os alunos
1. Recalcule sensibilidade e especificidade por paciente a partir de `02_predicoes_teste.csv`. Os números batem com a tabela 5.1?
2. **Simule a calibração:** no ALL-IDB2, sorteie 20 células normais, escolha o limiar que libera 80% delas e aplique nas outras. Repita 100 vezes. Quanto a sensibilidade varia?
3. Compare `producao` × candidatos nas mesmas células. Você concordaria com a decisão de não trocar?
4. Quais pacientes com LLA o modelo não sinaliza? Os padrões deles (`07`) são diferentes?
5. Por que a especificidade do MLL23 é tão menor que a do KU-Optofil, se os dois têm linfócitos normais?

---

## 6. Implantação

### 6.1 Como o modelo é usado hoje
```
Laboratório (foto do campo) ─► API de IA (FastAPI, CPU)
                               ├─ recorta as células do campo
                               ├─ 5 modelos DinoBloom-S → média das probabilidades
                               ├─ detector fora do domínio → aviso
                               ├─ média por campo/paciente ≥ limiar → "sinalizar"
                               └─ limiar do laboratório (POST /calibracao com ≥ 20 campos normais)
```
- Rotas principais: `/predict` (células), `/predict/campo` (campos inteiros), `/calibracao` (perfil do laboratório).
- Sem TTA, ≈ 0,9 s por célula em CPU, com as mesmas decisões por paciente e por campo.
- A API recusa carregar se os pesos diferirem do modelo congelado (`mvp-1.0`).
- Cada resposta é de pesquisa e não deve ser usada para decisão clínica.

### 6.2 Próximos passos
| Passo | Fase do CRISP-DM |
| :--- | :--- |
| Um 3º centro com LLA **com paciente identificado** (hoje só o ALL-IDB, sem paciente) | Dados |
| Revisão de recortes e casos difíceis por um hematologista | Dados / Avaliação |
| Piloto num laboratório parceiro, com calibração local e comparação com o hematologista | Avaliação / Implantação |
| **Monitorar em produção:** taxa de sinalização e % fora do domínio por laboratório e ao longo do tempo | Implantação |

### 6.3 Perguntas para os alunos
- Que indicadores um **painel de monitoramento** do modelo deveria mostrar para cada laboratório? Monte um protótipo em planilha ou em Python com os dados de teste.
- Como detectar que as lâminas que chegam mudaram (outro corante, outra câmera)? A coluna `fora_do_dominio` ajuda?

---

## Glossário rápido
| Termo | Significado |
| :--- | :--- |
| LLA | Leucemia linfoblástica aguda: câncer das células que formam os linfócitos |
| Linfoblasto | Célula imatura; em grande número no sangue, é o sinal da LLA |
| Linfócito reativo | Linfócito normal "ativado" por uma infecção; pode parecer um blasto |
| LMA / mieloblasto | Leucemia mieloide aguda e sua célula imatura (outra doença) |
| Esfregaço / campo | Lâmina com uma gota de sangue espalhada; cada foto do microscópio é um campo |
| Cromatina | O material do núcleo; nos blastos costuma ser fina e homogênea, nos linfócitos maduros, grosseira |
| Sensibilidade | Dos doentes, quantos o teste pegou |
| Especificidade | Dos saudáveis, quantos o teste liberou corretamente |
| AUC | Probabilidade de um caso de LLA receber probabilidade maior que um normal (0,5 = acaso; 1 = perfeito) |
| Limiar | Valor de corte da probabilidade acima do qual se sinaliza |
| Calibração local | Ajustar o limiar com amostras normais do próprio laboratório |
| Fora do domínio | Célula muito diferente das que o modelo viu no treino |
| Pseudo-paciente | Grupo de campos parecidos na cor, usado no lugar do paciente quando a base não informa |
| Atalho de aquisição | Quando o modelo aprende a "marca" do laboratório (cor, câmera) em vez da doença |
| Vazamento (*data leakage*) | Informação do teste "vazando" para o treino, o que infla as métricas |
