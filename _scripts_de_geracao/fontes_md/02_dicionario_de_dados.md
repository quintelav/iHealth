# Dicionário de dados — iHealth (pacote FAP)

Versão de 2026-10-12. Todos os arquivos estão em `02_dados/` (UTF-8, separador `,`, ponto decimal) e há uma cópia em `03_planilhas_excel/` (separador `;`, vírgula decimal) para abrir direto no Excel em português. Este dicionário também existe em formato de tabela: `02_dados/00_dicionario_de_dados.csv`.

## Os centros (laboratórios)

| Código | Centro | País | Conteúdo | Papel |
| :--- | :--- | :--- | :--- | :--- |
| `cnmc` | C-NMC 2019 (ISBI) | Índia | Células segmentadas sobre fundo preto, com paciente: 101 pacientes | Treino e teste interno |
| `taleqani` | Hospital Taleqani (Teerã) | Irã | Campos de esfregaço com LLA-B (3 subtipos) e benignos; **sem paciente** | Treino e teste interno |
| `pbc` | Hospital Clínic (Barcelona) | Espanha | Linfócitos normais | Só teste externo |
| `lmu` | LMU (Munique) | Alemanha | Linfócitos normais e mieloblastos de LMA | Só teste externo |
| `mll23` | Munich Leukemia Laboratory | Alemanha | Linfócitos normais, reativos e neoplásicos (não LLA) | Só teste externo |
| `ku_optofil` | Koç University Hospital (Istambul) | Turquia | Linfócitos normais e reativos; blastos | Só teste externo |
| `allidb` | Universidade de Milão (ALL-IDB) | Itália | Células e campos com LLA e normais | Só teste externo: **3º centro com LLA** |

**Bases de atributos (só em 09):** LeukemiaAttri (ITU e Chughtai Lab, Lahore, Paquistão: esfregaços de pacientes com leucemia) e WBCAtt (atributos sobre as células normais do PBC, Barcelona).

## Como os arquivos se ligam

```
08_catalogo_de_padroes ── explica cada padrão de 06 e 07 (o que o hematologista espera na LLA)
08_catalogo_de_padroes ──(atributo_na_base_09)──► 09_base_atributos_hematologista (o mesmo critério marcado por especialistas)
09_base_atributos_hematologista ──(id_celula_ihealth = id_celula)──► 02_predicoes_teste   (607 linfócitos do PBC)
07_base_padroes_paciente_campo = 06 resumida por paciente/campo + padrões do campo + resposta da produção (02)
00_base_unica = 01_catalogo + colunas derivadas + 06 (padrões) + respostas dos modelos (02)
06_base_caracteristicas_celula ──(id_celula)──► 01_catalogo_celulas   (só C-NMC e Taleqani)
01_catalogo_celulas ──(id_celula)──► 02_predicoes_teste    (só as células de teste)
01_catalogo_celulas ──(id_celula = filename)──► originais/manifest_v6
01_catalogo_celulas ──(id_unidade = field_id)──► originais/taleqani_campos
01_catalogo_celulas ──(id_celula = 'val_' + new_names)──► originais/cnmc_validation_labels
03_historico_treino ──(modelo)──► versões resumidas em 04_metricas_por_versao
```

## `00_base_unica.csv`

**Base centralizada: comece por ela.** Uma linha por célula (as mesmas 43.619 do catálogo) com tudo o que existe sobre cada uma: identificação, rótulo, colunas derivadas, padrões extraídos das imagens e a resposta dos modelos. Colunas que não existem num centro ficam vazias. Chave: `id_celula`. As 16 primeiras colunas são idênticas às de `01_catalogo_celulas.csv` (descritas abaixo, nesse arquivo). Colunas a partir da 17ª:

**Tamanho:** 43.619 linhas × 45 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `centro_nome` | texto | Nome do centro por extenso. | C-NMC 2019, Taleqani, PBC, LMU, MLL23, KU-Optofil, ALL-IDB |
| `no_treino_do_modelo` | booleano | `True` se a célula foi usada para treinar o modelo (papel = treino). | True, False |
| `celulas_na_unidade` | inteiro | Quantas células o paciente ou o campo tem no catálogo. Vazio quando a unidade é a própria célula. |  |
| `area_px, diametro_px` | decimal (pixels) | TAMANHO da célula. **Só compare dentro do mesmo centro**: cada laboratório fotografa com outra escala. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |  |
| `circularidade` | decimal (0–1) | CONTORNO: 4π·área / perímetro²; 1 = círculo. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) | 0–1 |
| `alongamento` | decimal (≥ 1) | FORMA: eixo maior / eixo menor da elipse ajustada. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) | ≥ 1 |
| `solidez` | decimal (0–1) | CONTORNO: área / área do contorno convexo. No Taleqani é calculada no componente corado antes do preenchimento. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) | 0–1 |
| `reentrancias_contorno, profundidade_reentrancia` | inteiro / decimal | CONTORNO: fendas no núcleo (núcleo clivado) com profundidade ≥ 8% do diâmetro, e a profundidade da maior (÷ diâmetro). (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |  |
| `heterogeneidade_cromatina, textura_fina_cromatina, contraste_cromatina` | decimal | CROMATINA: variação do brilho, detalhes finos e contraste entre pixels vizinhos dentro do núcleo. Baixos = cromatina fina e homogênea (típica de blasto). (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |  |
| `entropia_cromatina, fracao_cromatina_escura` | decimal | CROMATINA: variedade de tons e fração do núcleo mais escura que a média − 1 desvio (cromatina condensada). (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |  |
| `areas_claras_nucleo, fracao_areas_claras` | inteiro / decimal | NUCLÉOLOS (aproximação grosseira): áreas claras e redondas dentro do núcleo e a fração da área que ocupam. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |  |
| `brilho_medio, roxo_medio, vermelho_medio, verde_medio, azul_medio` | decimal (0–255) | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) | 0–255 |
| `prod_prob_lla, prod_sinalizada_lla, prod_fora_do_dominio` | decimal / booleano / booleano | Resposta do modelo em produção (v5_ft). Preenchido só nas células de teste (ver 02_predicoes_teste.csv). |  |
| `v6s_prob_lla, v6s_sinalizada_lla` | decimal / booleano | Resposta do candidato v6_s. Só células de teste. |  |
| `v6b_prob_lla, v6b_sinalizada_lla` | decimal / booleano | Resposta do candidato v6_b. Só células de teste. |  |

## `01_catalogo_celulas.csv`

Uma linha por célula usada no treino ou na avaliação do modelo (7 centros). Chave: `id_celula`.

**Tamanho:** 43.619 linhas × 16 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `centro` | texto | Laboratório/hospital de origem. | cnmc, taleqani, pbc, lmu, mll23, ku_optofil, allidb |
| `pais` | texto | País do centro. | Índia, Irã, Espanha, Alemanha, Turquia, Itália |
| `forma_aquisicao` | texto | Como a imagem da célula foi obtida. `celula_segmentada` = recortada pelos autores sobre fundo preto (C-NMC); `recorte_de_campo` = recortada pelo iHealth de uma foto de campo com várias células (Taleqani, ALL-IDB1); `celula_centralizada` = foto com uma célula no centro e o fundo do esfregaço. | celula_segmentada, recorte_de_campo, celula_centralizada |
| `id_celula` | texto | Identificador único da célula (nome do arquivo). C-NMC: `UID_<paciente>_<imagem>_<célula>_<all/hem>.bmp` (treino) ou `val_<n>.bmp`; Taleqani: `tq_<subtipo>_<campo>_c<n>`. | único por linha |
| `id_unidade` | texto | Unidade de decisão: o **paciente** (C-NMC) ou o **campo** de esfregaço (Taleqani, ALL-IDB1). Nas demais, é a própria célula. O diagnóstico real é por paciente, não por célula. |  |
| `tipo_unidade` | texto | O que é a unidade. | paciente, campo, celula |
| `id_grupo` | texto | Agrupa unidades que precisam ficar juntas no split: paciente (C-NMC, KU-Optofil) ou **pseudo-paciente** (Taleqani: grupos de ~36 campos parecidos na cor, porque a base não informa o paciente). |  |
| `tipo_celula` | texto | Tipo de célula. No Taleqani e no ALL-IDB1 a célula herda o rótulo do campo (`celula_de_campo_com_lla` pode ser um linfócito normal no meio dos blastos). | linfoblasto, celula_normal, celula_de_campo_com_lla, celula_de_campo_benigno, linfocito, linfocito_reativo, linfocito_neoplasico, mieloblasto, blasto |
| `diagnostico` | texto | Diagnóstico da célula ou do campo. | lla, normal, lma, neoplasia_linfoide_nao_lla, blasto_linhagem_desconhecida |
| `subtipo_lla` | texto | Taleqani: subtipo de LLA-B do campo. Vazio nos benignos e nos outros centros. | pre_b_precoce, pre_b, pro_b |
| `lla` | booleano | **Alvo.** `True` = célula de LLA (ou de campo com LLA). Vazio nos blastos do KU-Optofil (linhagem não informada). | True, False, vazio |
| `celula_maligna` | booleano | `True` para qualquer célula neoplásica (LLA, mieloblasto de LMA, linfócito neoplásico, blasto). | True, False |
| `subconjunto` | texto | Recorte usado nos relatórios do iHealth. | dev, cnmc_test15, cnmc_val28, tq_test, pbc_linfocito, lmu_linfocito, ... |
| `papel` | texto | `treino` = usada para treinar; `teste_interno` = pacientes/campos novos dos centros do treino; `teste_externo` = centro que o modelo nunca viu. | treino, teste_interno, teste_externo |
| `particao` | texto | Treino (validação cruzada em 5 folds) ou teste. | treino, teste |
| `fold_cv` | inteiro | Fold da validação cruzada (0–4). Só nas células de treino. | 0–4, vazio |

## `02_predicoes_teste.csv`

Uma linha por célula de teste e por modelo. `producao` = v5_ft (versão congelada mvp-1.0, servida pela API); `candidato_v6_s` e `candidato_v6_b` = versões da v6 que não foram promovidas. Os três modelos têm as mesmas 23.257 células.

**Tamanho:** 69.771 linhas × 16 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `modelo` | texto | Modelo que respondeu. | producao, candidato_v6_s, candidato_v6_b |
| `centro, subconjunto, id_celula, id_unidade, tipo_unidade, tipo_celula, diagnostico, lla` |  | Iguais ao catálogo. |  |
| `prob_lla` | decimal (0–1) | Probabilidade de a célula ser LLA, segundo o modelo. | 0–1 |
| `limiar_celula` | decimal | Limiar da célula do modelo, escolhido nas predições fora da amostra do treino para sensibilidade ≥ 0,90. |  |
| `sinalizada_lla` | booleano | `prob_lla ≥ limiar_celula`: a célula foi sinalizada como LLA. | True, False |
| `limiar_unidade` | decimal | Limiar da unidade: o paciente (C-NMC) ou o campo (Taleqani, ALL-IDB1) é sinalizado se a **média** de `prob_lla` das suas células for ≥ este valor. |  |
| `score_fora_dominio` | decimal | Distância (Mahalanobis) da célula às células de treino, nas features do modelo. Alto = diferente do que o modelo viu. |  |
| `limiar_fora_dominio, fora_do_dominio` | decimal / booleano | `fora_do_dominio` = score acima do limiar (quantil 0,99 da validação). Indica laboratório ou tipo de célula desconhecido. |  |

## `03_historico_treino.csv`

Uma linha por época de treino, por fold e por modelo (v3 a v6). Cada fold é um modelo treinado; a produção é a média dos 5.

**Tamanho:** 488 linhas × 13 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `modelo, descricao` | texto | Versão e o que mudou. | v3, v4_rgb, v4_gray, v5_ft, v6_s, v6_b |
| `fold` | inteiro | Fold da validação cruzada. | 0–4 |
| `etapa` | texto | `so_cabeca` = só a última camada treina; `ajuste_fino` = a rede inteira treina. | so_cabeca, ajuste_fino |
| `epoca` | inteiro | Época dentro da etapa. |  |
| `loss_treino, loss_validacao` | decimal | Erro no treino e na validação (menor = melhor). |  |
| `auc_valid_cnmc, auc_valid_taleqani` | decimal | AUC na validação de cada centro. | 0–1 |
| `auc_valid_externo, espec_valid_externo` | decimal | v4: AUC e especificidade em linfócitos externos usados para escolher a época. |  |
| `score_validacao` | decimal | Métrica usada para escolher a melhor época. |  |
| `segundos` | inteiro | Tempo da época na GPU (v6). |  |

## `04_metricas_por_versao.csv`

Desempenho de cada versão em cada conjunto de teste, calculado das predições com o limiar da própria versão (v1.1 e v1.2: números dos relatórios, sem predições salvas).

**Tamanho:** 79 linhas × 13 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `versao, data, descricao` | texto | Versão do modelo, data do relatório e o que mudou. |  |
| `conjunto` | texto | Conjunto de teste. |  |
| `nivel` | texto | Se a métrica é por célula ou pela unidade de decisão (paciente ou campo). | celula, paciente, campo |
| `n, n_lla` | inteiro | Quantas células/unidades e quantas com LLA. |  |
| `auc` | decimal | AUC (só quando há LLA e normais no conjunto). | 0–1 |
| `limiar` | decimal | Limiar usado. |  |
| `sensibilidade, especificidade` | decimal | Das LLA, quantas foram sinalizadas; dos normais, quantos foram liberados. | 0–1 |
| `taxa_sinalizada` | decimal | Conjuntos sem LLA e sem normais (mieloblastos, blastos, linfócitos neoplásicos): % sinalizada como LLA. | 0–1 |
| `fonte` | texto | De onde veio o número. |  |

## `05_auditoria_por_laboratorio.csv`

O mesmo modelo avaliado em cada laboratório: a pergunta é se ele funciona igual em todos. As últimas linhas mostram o ALL-IDB com o limiar recalibrado com 20 controles normais do próprio laboratório.

**Tamanho:** 47 linhas × 15 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `modelo, centro, pais, subconjunto, tipos_de_celula, papel` | texto | Identificação do grupo avaliado. |  |
| `nivel` | texto | Célula ou campo. | celula, campo |
| `limiar` | texto | Limiar padrão do modelo ou calibrado no laboratório. |  |
| `n, n_lla` | inteiro | Células (ou campos) e quantas com LLA. |  |
| `sensibilidade, especificidade, taxa_sinalizada, auc` | decimal | Ver 04_metricas_por_versao.csv. | 0–1 |
| `fracao_fora_dominio` | decimal | % das células marcadas como fora do domínio do treino. | 0–1 |

## `07_base_padroes_paciente_campo.csv`

**Base principal da pergunta de pesquisa.** Uma linha por **paciente** (C-NMC, 101) ou **campo de esfregaço** (Taleqani, 3.242), que é a unidade em que a decisão de triagem é tomada. Junta os padrões das células resumidos (média), padrões do esfregaço inteiro, controles de aquisição e a resposta do modelo em produção. Chave: `id_unidade`.

**Tamanho:** 3.343 linhas × 46 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `id_unidade, centro, tipo_unidade, id_grupo, lla, subtipo_lla, papel, particao` |  | Iguais ao catálogo. `lla` é o **alvo**. |  |
| `n_celulas_medidas` | inteiro | Células medidas na unidade (0 = campo do Taleqani sem célula recortada). No C-NMC, pacientes com LLA têm mais células (mediana 111 contra 47): **não use como padrão**. |  |
| `<padrão>_media` | decimal | Média do padrão nas células da unidade (ex.: `diametro_px_media`). Os padrões estão em 06 e em 08. |  |
| `fracao_celulas_grandes` | decimal (0–1) | ESFREGAÇO: % das células com diâmetro acima do percentil 75 das células **normais de treino** do mesmo centro. | 0–1 |
| `fracao_cromatina_homogenea` | decimal (0–1) | ESFREGAÇO: % das células com heterogeneidade abaixo do percentil 25 das células normais de treino do mesmo centro. | 0–1 |
| `variacao_tamanho_celulas` | decimal | ESFREGAÇO: coeficiente de variação do diâmetro das células da unidade. Baixo = população monótona. |  |
| `leucocitos_no_campo, variacao_tamanho_leucocitos, fracao_campo_leucocitos, area_media_leucocitos_px` | inteiro / decimal | CAMPO (Taleqani): leucócitos encontrados na foto, variação do tamanho deles e fração da foto que ocupam. |  |
| `brilho_fundo, vermelho_fundo, verde_fundo, azul_fundo, brilho_hemacias` | decimal (0–255) | CONTROLE DE AQUISIÇÃO (Taleqani): luz e cor do fundo do esfregaço e das hemácias. Não são padrões da doença; se separam LLA, é atalho. |  |
| `largura_imagem_px, altura_imagem_px` | inteiro | CONTROLE DE AQUISIÇÃO: tamanho da foto. Fotos de 2560×1920 só existem em campos benignos e pró-B. |  |
| `prob_lla_media_producao, limiar_unidade, sinalizada_producao, fracao_celulas_sinalizadas` | decimal / booleano | Modelo em produção (v5_ft), só unidades de teste: média das probabilidades, limiar, decisão e % de células sinalizadas. |  |

## `08_catalogo_de_padroes.csv`

**Guia da pergunta de pesquisa.** Uma linha por padrão: o que o hematologista avalia, o que se espera ver na LLA, como foi medido e os cuidados. As últimas linhas são critérios clássicos que **não puderam ser medidos** com estes dados.

**Tamanho:** 33 linhas × 9 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `padrao` | texto | Nome da coluna em 06 (ou em 07 para padrões do esfregaço/campo). |  |
| `grupo` | texto | Grupo do critério. | Tamanho, Forma e contorno, Cromatina, Nucléolos, Citoplasma, Coloração, Esfregaço (paciente/campo), Controle de aquisição |
| `nivel` | texto | Onde o padrão é medido. | célula, paciente/campo, campo |
| `o_que_o_hematologista_avalia` | texto | O critério morfológico correspondente. |  |
| `esperado_na_lla` | texto | Direção esperada pela literatura (maior/menor na LLA), ou 'não deveria importar' nos controles. |  |
| `como_foi_medido, cuidado` | texto | Regra de extração e limitações. |  |
| `coluna_na_base_07` | texto | Nome da coluna correspondente em 07. |  |
| `atributo_na_base_09` | texto | O mesmo critério marcado por hematologistas em 09 (quando existe). |  |

## `09_base_atributos_hematologista.csv`

**Atributos morfológicos marcados por hematologistas**, uma linha por célula. Cobre os critérios que as medidas automáticas não alcançam (razão núcleo/citoplasma, nucléolos, citoplasma, forma do núcleo). Junta duas bases públicas, com colunas comuns quando o atributo é equivalente: **LeukemiaAttri** (MICCAI 2024, Paquistão: 10.116 células de esfregaços de 47 pacientes com leucemia, 19 deles com LLA) e **WBCAtt** (NeurIPS 2023: 10.298 leucócitos normais do PBC, Barcelona). Os 607 linfócitos do PBC que o iHealth avalia no teste externo estão ligados à resposta do modelo. Chave: `id_celula`.

**Tamanho:** 20.414 linhas × 30 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `base` | texto | Base de origem. | leukemiaattri, wbcatt |
| `id_celula, id_imagem` | texto | Célula e foto de origem. |  |
| `id_paciente` | texto | LeukemiaAttri: primeiro número do nome do arquivo (inferido; os autores não documentam). WBCAtt: não informado. | la_<n> |
| `diagnostico_paciente, paciente_com_lla` | texto / booleano | LeukemiaAttri: diagnóstico do paciente (último termo do nome do arquivo). WBCAtt: sangue normal. | lla, lma, lpa, lmc, llc, sem_leucemia |
| `tipo_celula` | texto | Tipo de célula marcado pelo hematologista. `artefato` = objeto que não é leucócito. | linfoblasto, linfocito, linfocito_atipico, mieloblasto, monoblasto, neutrofilo, ... |
| `linhagem, linfoblasto` | texto / booleano | `linfoide` = linfoblasto, linfócito ou linfócito atípico. `linfoblasto` é o **alvo** principal. |  |
| `particao` | texto | Divisão dos autores. No LeukemiaAttri, treino e teste não compartilham pacientes. | treino, validacao, teste |
| `tamanho_celula` | texto | Tamanho da célula (as duas bases). | pequena, media, grande |
| `cromatina` | texto | Cromatina nuclear: `aberta` (fina, frouxa, típica de blasto) ou `grosseira` (densa, condensada). WBCAtt: loosely/densely. | aberta, grosseira |
| `forma_nucleo` | texto | Contorno do núcleo. WBCAtt: só o núcleo redondo conta como regular (entalhado, em bastão e segmentado = irregular). | regular, irregular |
| `nucleolo` | texto | LeukemiaAttri: nucléolo visível. | imperceptivel, proeminente |
| `citoplasma` | texto | Quantidade de citoplasma. WBCAtt: derivado da relação núcleo/citoplasma (alta = escasso). | escasso, abundante |
| `basofilia_citoplasma` | texto | LeukemiaAttri: intensidade do azul do citoplasma. | leve, moderada |
| `vacuolos` | texto | Vacúolos no citoplasma. | ausentes, presentes |
| `relacao_nucleo_citoplasma, forma_nucleo_detalhe, forma_celula, cor_citoplasma, textura_citoplasma, granulos, tipo_granulo, cor_granulo` | texto | WBCAtt: atributos detalhados (só células normais). |  |
| `largura_caixa_px, altura_caixa_px` | inteiro | LeukemiaAttri: tamanho da caixa marcada ao redor da célula (fotos de 640×640 a 100×). |  |
| `id_celula_ihealth, ihealth_prob_lla, ihealth_sinalizou_lla` | texto / decimal / booleano | WBCAtt: os 607 linfócitos do PBC avaliados pelo modelo em produção do iHealth (ver 02). |  |

## `06_base_caracteristicas_celula.csv`

**Padrões extraídos das imagens, célula a célula.** Uma linha por célula do C-NMC (12.528, 101 pacientes) e do Taleqani (16.431, 2.921 campos), com os padrões calculados pela equipe a partir das imagens (`_scripts_de_geracao/medidas_celula.py`), organizados pelos critérios do hematologista. Chave: `id_celula`. As 12 primeiras colunas repetem o catálogo. **Nas duas bases o recorte fica quase só no núcleo**, então a razão núcleo/citoplasma não pôde ser medida. Para conclusões, use a base 07 (uma linha por paciente/campo).

**Tamanho:** 28.959 linhas × 31 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `area_px, diametro_px` | decimal (pixels) | TAMANHO da célula. **Só compare dentro do mesmo centro**: cada laboratório fotografa com outra escala. |  |
| `circularidade` | decimal (0–1) | CONTORNO: 4π·área / perímetro²; 1 = círculo. | 0–1 |
| `alongamento` | decimal (≥ 1) | FORMA: eixo maior / eixo menor da elipse ajustada. | ≥ 1 |
| `solidez` | decimal (0–1) | CONTORNO: área / área do contorno convexo. No Taleqani é calculada no componente corado antes do preenchimento. | 0–1 |
| `reentrancias_contorno, profundidade_reentrancia` | inteiro / decimal | CONTORNO: fendas no núcleo (núcleo clivado) com profundidade ≥ 8% do diâmetro, e a profundidade da maior (÷ diâmetro). |  |
| `heterogeneidade_cromatina, textura_fina_cromatina, contraste_cromatina` | decimal | CROMATINA: variação do brilho, detalhes finos e contraste entre pixels vizinhos dentro do núcleo. Baixos = cromatina fina e homogênea (típica de blasto). |  |
| `entropia_cromatina, fracao_cromatina_escura` | decimal | CROMATINA: variedade de tons e fração do núcleo mais escura que a média − 1 desvio (cromatina condensada). |  |
| `areas_claras_nucleo, fracao_areas_claras` | inteiro / decimal | NUCLÉOLOS (aproximação grosseira): áreas claras e redondas dentro do núcleo e a fração da área que ocupam. |  |
| `brilho_medio, roxo_medio, vermelho_medio, verde_medio, azul_medio` | decimal (0–255) | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. | 0–255 |

## `originais/manifest_v6.csv`

Manifest original do iHealth (v6), sem tradução: uma linha por célula dos centros C-NMC, Taleqani, PBC, LMU, MLL23 e KU-Optofil. Base do catálogo.

**Tamanho:** 42.868 linhas × 8 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `filename` | texto | Nome do arquivo (= id_celula). |  |
| `center` | texto | Centro e grupo de células. |  |
| `label` | inteiro | 1 = positivo na avaliação (LLA, mas também mieloblasto, blasto e linfócito neoplásico); 0 = normal. | 0, 1 |
| `group, unit` | texto | Grupo do split e unidade de decisão. |  |
| `partition, cv_fold` | texto / inteiro | dev (treino) ou test; fold −1 = teste. |  |
| `subset` | texto | Recorte dos relatórios. |  |

## `originais/taleqani_campos.csv`

Os 3.242 campos de esfregaço do Taleqani (Aria et al., 2021), com o pseudo-paciente e a partição.

**Tamanho:** 3.242 linhas × 8 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `label` | inteiro | 1 = campo com LLA. | 0, 1 |
| `subtype` | texto | Subtipo original. | benigno, early_pre_b, pre_b, pro_b |
| `field_id` | texto | Campo (= id_unidade). |  |
| `group` | texto | Pseudo-paciente (k-means por cor). |  |
| `partition, cv_fold` | texto / inteiro | dev/test e fold. |  |
| `n_cells` | inteiro | Células recortadas do campo (0 = nenhuma encontrada). | 0–12 |
| `arquivo` | texto | Pasta e nome do arquivo na base original. |  |

## `originais/padroes_campo_taleqani.csv`

Padrões de cada campo de esfregaço do Taleqani, como saíram da extração (já incluídos em 07).

**Tamanho:** 3.242 linhas × 12 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `id_unidade` | texto | Campo. |  |
| `demais colunas` |  | Ver 07_base_padroes_paciente_campo.csv. |  |

## `originais/leukemiaattri_H100X_C1_traduzido.csv`

LeukemiaAttri, subconjunto H_100X_C1 (microscópio de alto custo, 100×, câmera 1), com os códigos dos atributos já traduzidos (conferidos com a Fig. 2 do material suplementar do artigo). Base de 09.

**Tamanho:** 10.116 linhas × 16 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `demais colunas` |  | Ver 09_base_atributos_hematologista.csv. |  |

## `originais/wbcatt_pbc_atributos.csv`

WBCAtt original (licença MIT; github.com/apple2373/wbcatt), em inglês, sem tratamento: 11 atributos de 10.298 leucócitos normais do PBC.

**Tamanho:** 10.298 linhas × 14 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `img_name, label, path` | texto | Imagem, tipo de célula e caminho no PBC. |  |
| `cell_size … granularity` | texto | Os 11 atributos originais. |  |

## `originais/cnmc_validation_labels.csv`

Rótulos originais do `validation_data` do C-NMC 2019: liga `val_<n>.bmp` do catálogo ao nome original, que traz o paciente.

**Tamanho:** 1.867 linhas × 3 colunas.

| Coluna | Tipo | Descrição | Valores possíveis |
| :--- | :--- | :--- | :--- |
| `Patient_ID` | texto | Nome original `UID_<paciente>_<imagem>_<célula>_<all/hem>.bmp` (apesar do nome da coluna). |  |
| `new_names` | texto | Nome no validation_data (`<n>.bmp`; no catálogo, `val_<n>.bmp`). |  |
| `labels` | inteiro | 1 = LLA, 0 = normal. | 0, 1 |

## Problemas de qualidade conhecidos (de propósito, não foram corrigidos)

Auditoria exploratória dos CSVs padrão em `02_dados/`, realizada em 2026-11-01. Valores vazios abaixo são descritos por cobertura e contexto; não devem ser preenchidos automaticamente. A rotina reproduzível está em `04_notebooks/03_qualidade_dos_dados.ipynb`. Abra o notebook no VS Code e execute as células em ordem.

| Problema | Onde | Impacto | Sugestão |
| :--- | :--- | :--- | :--- |
| 14.660 de 43.619 linhas (33,6%) da base única não têm medidas morfológicas | 00, 01, 06 | As medidas foram extraídas apenas para C-NMC e Taleqani; centros externos não podem entrar nessa comparação morfológica. | Trate como ausência estrutural por cobertura; não impute. Compare nos dois centros cobertos e declare o escopo. |
| 20.362 de 43.619 linhas (46,7%) não têm predições dos modelos | 00, 02 | São células de treino; métricas de predição calculadas na base completa podem inadvertidamente reduzir ou alterar o denominador. | Restrinja as análises de desempenho às células de teste e confira a coluna `papel`. |
| 814 células do tipo `blasto` em KU-Optofil têm `lla` vazio | 01, 02, 07 | Não se sabe se pertencem à linhagem LLA; tratá-las como negativas ou positivas distorce sensibilidade e especificidade. | Preserve como rótulo desconhecido e exclua das métricas supervisionadas que exigem rótulo binário; informe o n. |
| 321 unidades em 07 não têm médias de medidas celulares | 07 | Não há célula mensurável extraída para essas unidades; padrões celulares e derivados não podem ser estimados. | Mantenha o vazio e reporte quantas unidades entram em cada análise. |
| 101 unidades C-NMC não têm controles do campo/foto; 96 campos Taleqani de teste não têm escore médio de produção | 07 | Controles de aquisição não se aplicam ao formato de célula isolada do C-NMC; para os 96 campos, a análise de desempenho por unidade perde observações. | Separe campos de células isoladas; antes de calcular métricas por unidade, confira a disponibilidade de escore e compare o n esperado com o observado. |
| A tabela de predições tem 69.771 linhas: 23.257 células de teste, três modelos por célula | 02 | Contar linhas como células triplica o denominador; `id_celula` repete intencionalmente entre modelos. | Use a chave composta `id_celula` + `modelo` ou filtre um modelo antes de contar. |
| Na base 09, 2.494 registros `artefato` do LeukemiaAttri não têm atributos morfológicos; outras colunas são específicas da base de origem | 09 | O vazio significa atributo não marcado ou não disponível naquela fonte, não ausência biológica do atributo. | Analise por `base` e `tipo_celula`; não compare percentuais com denominadores que incluam artefatos ou atributos indisponíveis. |
| Muitas células por paciente (C-NMC: média aproximada de 124 por paciente) | catálogo | Análises por célula dão mais peso a pacientes com mais imagens e subestimam a incerteza se tratarem células como independentes. | Conte casos por `id_unidade`; para inferência, agrupe ou resuma por paciente. |
| Taleqani sem ID real de paciente; o split usa pseudo-pacientes agrupados por cor | catálogo | Campos de um mesmo paciente podem cruzar partições; a avaliação pode ser otimista e não mede generalização por paciente real. | Não chame campo de paciente; interprete a validação como split por pseudo-paciente. |
| No Taleqani e ALL-IDB, a célula herda o rótulo do campo | catálogo | Células normais presentes em campo com LLA podem ser rotuladas como LLA, gerando erro de rótulo no nível celular. | Prefira análise por campo/unidade e explicite a definição do alvo. |
| Tamanho em pixels e cor/brilho dependem de escala, corante e câmera do centro | 06, 07 | Diferenças entre centros podem parecer efeito da doença, mas refletir aquisição; modelos podem aprender atalhos. | Compare dentro do centro; avalie controles de aquisição e não interprete cor como marcador clínico. |
| Recorte do Taleqani pode conter fragmentos ou hemácias; benignos incluem vários leucócitos | 06, 07 | Medidas e grupos de comparação podem misturar objetos e tipos celulares distintos, reduzindo validade morfológica. | Inspecione solidez/área e descreva o grupo benigno como leucócitos variados, não apenas linfócitos. |
| A aquisição no Taleqani varia com subtipo (fotos 2560×1920 só em benignos e pró-B; pró-B mais claros) | 07 | Padrões podem separar subtipo por características da fotografia, criando confundimento e desempenho inflado. | Inclua controles de aquisição, estratifique por subtipo e evite inferência causal. |
| Pacientes com LLA têm mais células no C-NMC | 07 | `n_celulas_medidas` pode separar os rótulos por processo de coleta, não por morfologia. | Não use número de células como padrão diagnóstico; reporte-o como característica da amostragem. |
| No LeukemiaAttri, linfoblastos vêm dos 19 pacientes com LLA; ID inferido do nome do arquivo | 09 | Comparação global mistura efeito da doença com diferenças entre pacientes e depende de uma identificação inferida. | Compare linfoblastos e linfócitos também dentro dos pacientes com LLA e declare a inferência do ID. |
| WBCAtt contém apenas células normais | 09 | A fonte não oferece grupo LLA para contraste direto de atributos entre doentes e controles. | Use para caracterizar células normais e investigar alarmes falsos, sem tratá-la como controle pareado. |
| Classes desbalanceadas (LLA representa 68% no C-NMC e 85% no Taleqani) | catálogo | Acurácia pode parecer alta mesmo com desempenho fraco em uma das classes. | Reporte sensibilidade, especificidade, AUC e tamanho amostral por classe; não use acurácia isolada. |
| LMU participou sem rótulos do pré-treino do DinoBloom | auditoria por laboratório | O desempenho no LMU não é uma avaliação totalmente independente e pode ser otimista. | Sinalize essa contaminação ao comparar laboratórios e não trate LMU como teste externo independente. |
| Várias células do LeukemiaAttri vêm da mesma imagem (10.116 células em 2.368 imagens; até 32 células por imagem) | 09 | Células da mesma imagem/paciente não são independentes; inferência por célula pode subestimar a incerteza e superestimar a força dos padrões associados à LLA. | Informe n de imagens e pacientes; agrupe por imagem/paciente ao estimar incerteza. A partição por paciente da fonte não cruza pacientes entre treino e teste. |
