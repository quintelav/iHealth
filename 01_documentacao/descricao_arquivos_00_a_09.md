# Descrição dos arquivos e das colunas

Atividade: identificar o conteúdo de cada arquivo de 00 a 09 e informar quantas linhas e colunas existem.

As contagens de linhas consideram somente os registros, sem incluir o cabeçalho. Os arquivos estão no formato CSV e usam ponto e vírgula como separador.

## 00_base_unica.csv

Reúne os dados principais das células, suas características e os resultados de diferentes modelos.

**Quantidade:** 43.619 linhas e 45 colunas.

| Coluna | O que significa |
|---|---|
| `centro` | Laboratório/hospital de origem. |
| `pais` | País do centro. |
| `forma_aquisicao` | Como a imagem da célula foi obtida. celula_segmentada = recortada pelos autores sobre fundo preto (C-NMC); recorte_de_campo = recortada pelo iHealth de uma foto de campo com várias células (Taleqani, ALL-IDB1); celula_centralizada = foto com uma célula no centro e o fundo do esfregaço. |
| `id_celula` | Identificador único da célula (nome do arquivo). C-NMC: UID_<paciente>_<imagem>_<célula>_<all/hem>.bmp (treino) ou val_<n>.bmp; Taleqani: tq_<subtipo>_<campo>_c<n>. |
| `id_unidade` | Unidade de decisão: o paciente (C-NMC) ou o campo de esfregaço (Taleqani, ALL-IDB1). Nas demais, é a própria célula. O diagnóstico real é por paciente, não por célula. |
| `tipo_unidade` | O que é a unidade. |
| `id_grupo` | Agrupa unidades que precisam ficar juntas no split: paciente (C-NMC, KU-Optofil) ou pseudo-paciente (Taleqani: grupos de ~36 campos parecidos na cor, porque a base não informa o paciente). |
| `tipo_celula` | Tipo de célula. No Taleqani e no ALL-IDB1 a célula herda o rótulo do campo (celula_de_campo_com_lla pode ser um linfócito normal no meio dos blastos). |
| `diagnostico` | Diagnóstico da célula ou do campo. |
| `subtipo_lla` | Taleqani: subtipo de LLA-B do campo. Vazio nos benignos e nos outros centros. |
| `lla` | Alvo. True = célula de LLA (ou de campo com LLA). Vazio nos blastos do KU-Optofil (linhagem não informada). |
| `celula_maligna` | True para qualquer célula neoplásica (LLA, mieloblasto de LMA, linfócito neoplásico, blasto). |
| `subconjunto` | Recorte usado nos relatórios do iHealth. |
| `papel` | treino = usada para treinar; teste_interno = pacientes/campos novos dos centros do treino; teste_externo = centro que o modelo nunca viu. |
| `particao` | Treino (validação cruzada em 5 folds) ou teste. |
| `fold_cv` | Fold da validação cruzada (0–4). Só nas células de treino. |
| `centro_nome` | Nome do centro por extenso. |
| `no_treino_do_modelo` | True se a célula foi usada para treinar o modelo (papel = treino). |
| `celulas_na_unidade` | Quantas células o paciente ou o campo tem no catálogo. Vazio quando a unidade é a própria célula. |
| `area_px` | TAMANHO da célula. Só compare dentro do mesmo centro: cada laboratório fotografa com outra escala. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `diametro_px` | TAMANHO da célula. Só compare dentro do mesmo centro: cada laboratório fotografa com outra escala. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `circularidade` | CONTORNO: 4π·área / perímetro²; 1 = círculo. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `alongamento` | FORMA: eixo maior / eixo menor da elipse ajustada. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `solidez` | CONTORNO: área / área do contorno convexo. No Taleqani é calculada no componente corado antes do preenchimento. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `reentrancias_contorno` | CONTORNO: fendas no núcleo (núcleo clivado) com profundidade ≥ 8% do diâmetro, e a profundidade da maior (÷ diâmetro). (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `profundidade_reentrancia` | CONTORNO: fendas no núcleo (núcleo clivado) com profundidade ≥ 8% do diâmetro, e a profundidade da maior (÷ diâmetro). (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `heterogeneidade_cromatina` | CROMATINA: variação do brilho, detalhes finos e contraste entre pixels vizinhos dentro do núcleo. Baixos = cromatina fina e homogênea (típica de blasto). (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `textura_fina_cromatina` | CROMATINA: variação do brilho, detalhes finos e contraste entre pixels vizinhos dentro do núcleo. Baixos = cromatina fina e homogênea (típica de blasto). (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `contraste_cromatina` | CROMATINA: variação do brilho, detalhes finos e contraste entre pixels vizinhos dentro do núcleo. Baixos = cromatina fina e homogênea (típica de blasto). (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `entropia_cromatina` | CROMATINA: variedade de tons e fração do núcleo mais escura que a média − 1 desvio (cromatina condensada). (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `fracao_cromatina_escura` | CROMATINA: variedade de tons e fração do núcleo mais escura que a média − 1 desvio (cromatina condensada). (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `areas_claras_nucleo` | NUCLÉOLOS (aproximação grosseira): áreas claras e redondas dentro do núcleo e a fração da área que ocupam. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `fracao_areas_claras` | NUCLÉOLOS (aproximação grosseira): áreas claras e redondas dentro do núcleo e a fração da área que ocupam. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `brilho_medio` | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `roxo_medio` | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `vermelho_medio` | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `verde_medio` | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `azul_medio` | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. (C-NMC e Taleqani; ver 06_base_caracteristicas_celula.csv) |
| `prod_prob_lla` | Resposta do modelo em produção (v5_ft). Preenchido só nas células de teste (ver 02_predicoes_teste.csv). |
| `prod_sinalizada_lla` | Resposta do modelo em produção (v5_ft). Preenchido só nas células de teste (ver 02_predicoes_teste.csv). |
| `prod_fora_do_dominio` | Resposta do modelo em produção (v5_ft). Preenchido só nas células de teste (ver 02_predicoes_teste.csv). |
| `v6s_prob_lla` | Resposta do candidato v6_s. Só células de teste. |
| `v6s_sinalizada_lla` | Resposta do candidato v6_s. Só células de teste. |
| `v6b_prob_lla` | Resposta do candidato v6_b. Só células de teste. |
| `v6b_sinalizada_lla` | Resposta do candidato v6_b. Só células de teste. |

## 00_dicionario_de_dados.csv

Explica o significado dos campos usados nas bases.

**Quantidade:** 128 linhas e 5 colunas.

| Coluna | O que significa |
|---|---|
| `arquivo` | Pasta e nome do arquivo na base original. |
| `coluna` | Nome da coluna descrita. |
| `tipo` | Tipo de dado armazenado. |
| `descricao` | Versão e o que mudou. |
| `valores_possiveis` | Exemplos de valores aceitos ou encontrados. |

## 01_catalogo_celulas.csv

Identifica as células, suas origens, diagnósticos e divisão entre treino e teste.

**Quantidade:** 43.619 linhas e 16 colunas.

| Coluna | O que significa |
|---|---|
| `centro` | Laboratório/hospital de origem. |
| `pais` | País do centro. |
| `forma_aquisicao` | Como a imagem da célula foi obtida. celula_segmentada = recortada pelos autores sobre fundo preto (C-NMC); recorte_de_campo = recortada pelo iHealth de uma foto de campo com várias células (Taleqani, ALL-IDB1); celula_centralizada = foto com uma célula no centro e o fundo do esfregaço. |
| `id_celula` | Identificador único da célula (nome do arquivo). C-NMC: UID_<paciente>_<imagem>_<célula>_<all/hem>.bmp (treino) ou val_<n>.bmp; Taleqani: tq_<subtipo>_<campo>_c<n>. |
| `id_unidade` | Unidade de decisão: o paciente (C-NMC) ou o campo de esfregaço (Taleqani, ALL-IDB1). Nas demais, é a própria célula. O diagnóstico real é por paciente, não por célula. |
| `tipo_unidade` | O que é a unidade. |
| `id_grupo` | Agrupa unidades que precisam ficar juntas no split: paciente (C-NMC, KU-Optofil) ou pseudo-paciente (Taleqani: grupos de ~36 campos parecidos na cor, porque a base não informa o paciente). |
| `tipo_celula` | Tipo de célula. No Taleqani e no ALL-IDB1 a célula herda o rótulo do campo (celula_de_campo_com_lla pode ser um linfócito normal no meio dos blastos). |
| `diagnostico` | Diagnóstico da célula ou do campo. |
| `subtipo_lla` | Taleqani: subtipo de LLA-B do campo. Vazio nos benignos e nos outros centros. |
| `lla` | Alvo. True = célula de LLA (ou de campo com LLA). Vazio nos blastos do KU-Optofil (linhagem não informada). |
| `celula_maligna` | True para qualquer célula neoplásica (LLA, mieloblasto de LMA, linfócito neoplásico, blasto). |
| `subconjunto` | Recorte usado nos relatórios do iHealth. |
| `papel` | treino = usada para treinar; teste_interno = pacientes/campos novos dos centros do treino; teste_externo = centro que o modelo nunca viu. |
| `particao` | Treino (validação cruzada em 5 folds) ou teste. |
| `fold_cv` | Fold da validação cruzada (0–4). Só nas células de treino. |

## 02_predicoes_teste.csv

Registra as previsões feitas pelos modelos nos dados de teste.

**Quantidade:** 69.771 linhas e 16 colunas.

| Coluna | O que significa |
|---|---|
| `modelo` | Modelo que respondeu. |
| `centro` | Iguais ao catálogo. |
| `subconjunto` | Iguais ao catálogo. |
| `id_celula` | Iguais ao catálogo. |
| `id_unidade` | Iguais ao catálogo. |
| `tipo_unidade` | Iguais ao catálogo. |
| `tipo_celula` | Iguais ao catálogo. |
| `diagnostico` | Iguais ao catálogo. |
| `lla` | Iguais ao catálogo. |
| `prob_lla` | Probabilidade de a célula ser LLA, segundo o modelo. |
| `limiar_celula` | Limiar da célula do modelo, escolhido nas predições fora da amostra do treino para sensibilidade ≥ 0,90. |
| `sinalizada_lla` | prob_lla ≥ limiar_celula: a célula foi sinalizada como LLA. |
| `limiar_unidade` | Limiar da unidade: o paciente (C-NMC) ou o campo (Taleqani, ALL-IDB1) é sinalizado se a média de prob_lla das suas células for ≥ este valor. |
| `score_fora_dominio` | Distância (Mahalanobis) da célula às células de treino, nas features do modelo. Alto = diferente do que o modelo viu. |
| `limiar_fora_dominio` | fora_do_dominio = score acima do limiar (quantil 0,99 da validação). Indica laboratório ou tipo de célula desconhecido. |
| `fora_do_dominio` | fora_do_dominio = score acima do limiar (quantil 0,99 da validação). Indica laboratório ou tipo de célula desconhecido. |

## 03_historico_treino.csv

Mostra como o treinamento dos modelos evoluiu ao longo das épocas.

**Quantidade:** 488 linhas e 13 colunas.

| Coluna | O que significa |
|---|---|
| `modelo` | Versão e o que mudou. |
| `descricao` | Versão e o que mudou. |
| `fold` | Fold da validação cruzada. |
| `etapa` | so_cabeca = só a última camada treina; ajuste_fino = a rede inteira treina. |
| `epoca` | Época dentro da etapa. |
| `loss_treino` | Erro no treino e na validação (menor = melhor). |
| `loss_validacao` | Erro no treino e na validação (menor = melhor). |
| `auc_valid_cnmc` | AUC na validação de cada centro. |
| `auc_valid_taleqani` | AUC na validação de cada centro. |
| `auc_valid_externo` | v4: AUC e especificidade em linfócitos externos usados para escolher a época. |
| `espec_valid_externo` | v4: AUC e especificidade em linfócitos externos usados para escolher a época. |
| `score_validacao` | Métrica usada para escolher a melhor época. |
| `segundos` | Tempo da época na GPU (v6). |

## 04_metricas_por_versao.csv

Compara os resultados e indicadores das diferentes versões dos modelos.

**Quantidade:** 79 linhas e 13 colunas.

| Coluna | O que significa |
|---|---|
| `versao` | Versão do modelo, data do relatório e o que mudou. |
| `data` | Versão do modelo, data do relatório e o que mudou. |
| `descricao` | Versão do modelo, data do relatório e o que mudou. |
| `conjunto` | Conjunto de teste. |
| `nivel` | Se a métrica é por célula ou pela unidade de decisão (paciente ou campo). |
| `n` | Quantas células/unidades e quantas com LLA. |
| `n_lla` | Quantas células/unidades e quantas com LLA. |
| `auc` | AUC (só quando há LLA e normais no conjunto). |
| `limiar` | Limiar usado. |
| `sensibilidade` | Das LLA, quantas foram sinalizadas; dos normais, quantos foram liberados. |
| `especificidade` | Das LLA, quantas foram sinalizadas; dos normais, quantos foram liberados. |
| `taxa_sinalizada` | Conjuntos sem LLA e sem normais (mieloblastos, blastos, linfócitos neoplásicos): % sinalizada como LLA. |
| `fonte` | De onde veio o número. |

## 05_auditoria_por_laboratorio.csv

Compara o desempenho dos modelos entre centros e laboratórios.

**Quantidade:** 47 linhas e 15 colunas.

| Coluna | O que significa |
|---|---|
| `modelo` | Identificação do grupo avaliado. |
| `centro` | Identificação do grupo avaliado. |
| `pais` | Identificação do grupo avaliado. |
| `subconjunto` | Identificação do grupo avaliado. |
| `tipos_de_celula` | Identificação do grupo avaliado. |
| `papel` | Identificação do grupo avaliado. |
| `nivel` | Célula ou campo. |
| `limiar` | Limiar padrão do modelo ou calibrado no laboratório. |
| `n` | Células (ou campos) e quantas com LLA. |
| `n_lla` | Células (ou campos) e quantas com LLA. |
| `sensibilidade` | Ver 04_metricas_por_versao.csv. |
| `especificidade` | Ver 04_metricas_por_versao.csv. |
| `taxa_sinalizada` | Ver 04_metricas_por_versao.csv. |
| `auc` | Ver 04_metricas_por_versao.csv. |
| `fracao_fora_dominio` | % das células marcadas como fora do domínio do treino. |

## 06_base_caracteristicas_celula.csv

Apresenta medidas de tamanho, formato, textura e cor das células.

**Quantidade:** 28.959 linhas e 31 colunas.

| Coluna | O que significa |
|---|---|
| `centro` | Laboratório/hospital de origem. |
| `id_celula` | Identificador único da célula (nome do arquivo). C-NMC: UID_<paciente>_<imagem>_<célula>_<all/hem>.bmp (treino) ou val_<n>.bmp; Taleqani: tq_<subtipo>_<campo>_c<n>. |
| `id_unidade` | Unidade de decisão: o paciente (C-NMC) ou o campo de esfregaço (Taleqani, ALL-IDB1). Nas demais, é a própria célula. O diagnóstico real é por paciente, não por célula. |
| `tipo_unidade` | O que é a unidade. |
| `id_grupo` | Agrupa unidades que precisam ficar juntas no split: paciente (C-NMC, KU-Optofil) ou pseudo-paciente (Taleqani: grupos de ~36 campos parecidos na cor, porque a base não informa o paciente). |
| `tipo_celula` | Tipo de célula. No Taleqani e no ALL-IDB1 a célula herda o rótulo do campo (celula_de_campo_com_lla pode ser um linfócito normal no meio dos blastos). |
| `subtipo_lla` | Taleqani: subtipo de LLA-B do campo. Vazio nos benignos e nos outros centros. |
| `lla` | Alvo. True = célula de LLA (ou de campo com LLA). Vazio nos blastos do KU-Optofil (linhagem não informada). |
| `papel` | treino = usada para treinar; teste_interno = pacientes/campos novos dos centros do treino; teste_externo = centro que o modelo nunca viu. |
| `particao` | Treino (validação cruzada em 5 folds) ou teste. |
| `fold_cv` | Fold da validação cruzada (0–4). Só nas células de treino. |
| `subconjunto` | Recorte usado nos relatórios do iHealth. |
| `area_px` | TAMANHO da célula. Só compare dentro do mesmo centro: cada laboratório fotografa com outra escala. |
| `diametro_px` | TAMANHO da célula. Só compare dentro do mesmo centro: cada laboratório fotografa com outra escala. |
| `circularidade` | CONTORNO: 4π·área / perímetro²; 1 = círculo. |
| `alongamento` | FORMA: eixo maior / eixo menor da elipse ajustada. |
| `solidez` | CONTORNO: área / área do contorno convexo. No Taleqani é calculada no componente corado antes do preenchimento. |
| `reentrancias_contorno` | CONTORNO: fendas no núcleo (núcleo clivado) com profundidade ≥ 8% do diâmetro, e a profundidade da maior (÷ diâmetro). |
| `profundidade_reentrancia` | CONTORNO: fendas no núcleo (núcleo clivado) com profundidade ≥ 8% do diâmetro, e a profundidade da maior (÷ diâmetro). |
| `heterogeneidade_cromatina` | CROMATINA: variação do brilho, detalhes finos e contraste entre pixels vizinhos dentro do núcleo. Baixos = cromatina fina e homogênea (típica de blasto). |
| `textura_fina_cromatina` | CROMATINA: variação do brilho, detalhes finos e contraste entre pixels vizinhos dentro do núcleo. Baixos = cromatina fina e homogênea (típica de blasto). |
| `contraste_cromatina` | CROMATINA: variação do brilho, detalhes finos e contraste entre pixels vizinhos dentro do núcleo. Baixos = cromatina fina e homogênea (típica de blasto). |
| `entropia_cromatina` | CROMATINA: variedade de tons e fração do núcleo mais escura que a média − 1 desvio (cromatina condensada). |
| `fracao_cromatina_escura` | CROMATINA: variedade de tons e fração do núcleo mais escura que a média − 1 desvio (cromatina condensada). |
| `areas_claras_nucleo` | NUCLÉOLOS (aproximação grosseira): áreas claras e redondas dentro do núcleo e a fração da área que ocupam. |
| `fracao_areas_claras` | NUCLÉOLOS (aproximação grosseira): áreas claras e redondas dentro do núcleo e a fração da área que ocupam. |
| `brilho_medio` | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. |
| `roxo_medio` | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. |
| `vermelho_medio` | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. |
| `verde_medio` | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. |
| `azul_medio` | COLORAÇÃO: depende do corante e da câmera do laboratório. Não deveria determinar a LLA. |

## 07_base_padroes_paciente_campo.csv

Resume características de várias células por paciente ou campo de imagem.

**Quantidade:** 3.343 linhas e 46 colunas.

| Coluna | O que significa |
|---|---|
| `id_unidade` | Iguais ao catálogo. lla é o alvo. |
| `centro` | Iguais ao catálogo. lla é o alvo. |
| `tipo_unidade` | Iguais ao catálogo. lla é o alvo. |
| `id_grupo` | Iguais ao catálogo. lla é o alvo. |
| `lla` | Iguais ao catálogo. lla é o alvo. |
| `subtipo_lla` | Iguais ao catálogo. lla é o alvo. |
| `papel` | Iguais ao catálogo. lla é o alvo. |
| `particao` | Iguais ao catálogo. lla é o alvo. |
| `n_celulas_medidas` | Células medidas na unidade (0 = campo do Taleqani sem célula recortada). No C-NMC, pacientes com LLA têm mais células (mediana 111 contra 47): não use como padrão. |
| `diametro_px_media` | Média de diametro px. |
| `area_px_media` | Média de area px. |
| `circularidade_media` | Média de circularidade. |
| `alongamento_media` | Média de alongamento. |
| `solidez_media` | Média de solidez. |
| `reentrancias_contorno_media` | Média de reentrancias contorno. |
| `profundidade_reentrancia_media` | Média de profundidade reentrancia. |
| `heterogeneidade_cromatina_media` | Média de heterogeneidade cromatina. |
| `textura_fina_cromatina_media` | Média de textura fina cromatina. |
| `contraste_cromatina_media` | Média de contraste cromatina. |
| `entropia_cromatina_media` | Média de entropia cromatina. |
| `fracao_cromatina_escura_media` | Proporção referente a cromatina escura media. |
| `areas_claras_nucleo_media` | Média de areas claras nucleo. |
| `fracao_areas_claras_media` | Proporção referente a areas claras media. |
| `brilho_medio_media` | Média de brilho medio. |
| `roxo_medio_media` | Média de roxo medio. |
| `vermelho_medio_media` | Média de vermelho medio. |
| `verde_medio_media` | Média de verde medio. |
| `azul_medio_media` | Média de azul medio. |
| `fracao_celulas_grandes` | ESFREGAÇO: % das células com diâmetro acima do percentil 75 das células normais de treino do mesmo centro. |
| `fracao_cromatina_homogenea` | ESFREGAÇO: % das células com heterogeneidade abaixo do percentil 25 das células normais de treino do mesmo centro. |
| `variacao_tamanho_celulas` | ESFREGAÇO: coeficiente de variação do diâmetro das células da unidade. Baixo = população monótona. |
| `leucocitos_no_campo` | CAMPO (Taleqani): leucócitos encontrados na foto, variação do tamanho deles e fração da foto que ocupam. |
| `area_media_leucocitos_px` | CAMPO (Taleqani): leucócitos encontrados na foto, variação do tamanho deles e fração da foto que ocupam. |
| `variacao_tamanho_leucocitos` | CAMPO (Taleqani): leucócitos encontrados na foto, variação do tamanho deles e fração da foto que ocupam. |
| `fracao_campo_leucocitos` | CAMPO (Taleqani): leucócitos encontrados na foto, variação do tamanho deles e fração da foto que ocupam. |
| `brilho_fundo` | CONTROLE DE AQUISIÇÃO (Taleqani): luz e cor do fundo do esfregaço e das hemácias. Não são padrões da doença; se separam LLA, é atalho. |
| `vermelho_fundo` | CONTROLE DE AQUISIÇÃO (Taleqani): luz e cor do fundo do esfregaço e das hemácias. Não são padrões da doença; se separam LLA, é atalho. |
| `verde_fundo` | CONTROLE DE AQUISIÇÃO (Taleqani): luz e cor do fundo do esfregaço e das hemácias. Não são padrões da doença; se separam LLA, é atalho. |
| `azul_fundo` | CONTROLE DE AQUISIÇÃO (Taleqani): luz e cor do fundo do esfregaço e das hemácias. Não são padrões da doença; se separam LLA, é atalho. |
| `brilho_hemacias` | CONTROLE DE AQUISIÇÃO (Taleqani): luz e cor do fundo do esfregaço e das hemácias. Não são padrões da doença; se separam LLA, é atalho. |
| `largura_imagem_px` | CONTROLE DE AQUISIÇÃO: tamanho da foto. Fotos de 2560×1920 só existem em campos benignos e pró-B. |
| `altura_imagem_px` | CONTROLE DE AQUISIÇÃO: tamanho da foto. Fotos de 2560×1920 só existem em campos benignos e pró-B. |
| `prob_lla_media_producao` | Modelo em produção (v5_ft), só unidades de teste: média das probabilidades, limiar, decisão e % de células sinalizadas. |
| `limiar_unidade` | Modelo em produção (v5_ft), só unidades de teste: média das probabilidades, limiar, decisão e % de células sinalizadas. |
| `fracao_celulas_sinalizadas` | Modelo em produção (v5_ft), só unidades de teste: média das probabilidades, limiar, decisão e % de células sinalizadas. |
| `sinalizada_producao` | Modelo em produção (v5_ft), só unidades de teste: média das probabilidades, limiar, decisão e % de células sinalizadas. |

## 08_catalogo_de_padroes.csv

Explica os padrões observados e como eles foram medidos.

**Quantidade:** 33 linhas e 9 colunas.

| Coluna | O que significa |
|---|---|
| `padrao` | Nome da coluna em 06 (ou em 07 para padrões do esfregaço/campo). |
| `grupo` | Grupo do critério. |
| `nivel` | Onde o padrão é medido. |
| `o_que_o_hematologista_avalia` | O critério morfológico correspondente. |
| `esperado_na_lla` | Direção esperada pela literatura (maior/menor na LLA), ou 'não deveria importar' nos controles. |
| `como_foi_medido` | Regra de extração e limitações. |
| `cuidado` | Regra de extração e limitações. |
| `coluna_na_base_07` | Nome da coluna correspondente em 07. |
| `atributo_na_base_09` | O mesmo critério marcado por hematologistas em 09 (quando existe). |

## 09_base_atributos_hematologista.csv

Organiza características das células usadas na avaliação por hematologistas.

**Quantidade:** 20.414 linhas e 30 colunas.

| Coluna | O que significa |
|---|---|
| `base` | Base de origem. |
| `id_celula` | Célula e foto de origem. |
| `id_imagem` | Célula e foto de origem. |
| `id_paciente` | LeukemiaAttri: primeiro número do nome do arquivo (inferido; os autores não documentam). WBCAtt: não informado. |
| `diagnostico_paciente` | LeukemiaAttri: diagnóstico do paciente (último termo do nome do arquivo). WBCAtt: sangue normal. |
| `paciente_com_lla` | LeukemiaAttri: diagnóstico do paciente (último termo do nome do arquivo). WBCAtt: sangue normal. |
| `tipo_celula` | Tipo de célula marcado pelo hematologista. artefato = objeto que não é leucócito. |
| `linhagem` | linfoide = linfoblasto, linfócito ou linfócito atípico. linfoblasto é o alvo principal. |
| `linfoblasto` | linfoide = linfoblasto, linfócito ou linfócito atípico. linfoblasto é o alvo principal. |
| `particao` | Divisão dos autores. No LeukemiaAttri, treino e teste não compartilham pacientes. |
| `tamanho_celula` | Tamanho da célula (as duas bases). |
| `cromatina` | Cromatina nuclear: aberta (fina, frouxa, típica de blasto) ou grosseira (densa, condensada). WBCAtt: loosely/densely. |
| `forma_nucleo` | Contorno do núcleo. WBCAtt: só o núcleo redondo conta como regular (entalhado, em bastão e segmentado = irregular). |
| `nucleolo` | LeukemiaAttri: nucléolo visível. |
| `citoplasma` | Quantidade de citoplasma. WBCAtt: derivado da relação núcleo/citoplasma (alta = escasso). |
| `basofilia_citoplasma` | LeukemiaAttri: intensidade do azul do citoplasma. |
| `vacuolos` | Vacúolos no citoplasma. |
| `relacao_nucleo_citoplasma` | WBCAtt: atributos detalhados (só células normais). |
| `forma_nucleo_detalhe` | WBCAtt: atributos detalhados (só células normais). |
| `forma_celula` | WBCAtt: atributos detalhados (só células normais). |
| `cor_citoplasma` | WBCAtt: atributos detalhados (só células normais). |
| `textura_citoplasma` | WBCAtt: atributos detalhados (só células normais). |
| `granulos` | WBCAtt: atributos detalhados (só células normais). |
| `tipo_granulo` | WBCAtt: atributos detalhados (só células normais). |
| `cor_granulo` | WBCAtt: atributos detalhados (só células normais). |
| `largura_caixa_px` | LeukemiaAttri: tamanho da caixa marcada ao redor da célula (fotos de 640×640 a 100×). |
| `altura_caixa_px` | LeukemiaAttri: tamanho da caixa marcada ao redor da célula (fotos de 640×640 a 100×). |
| `id_celula_ihealth` | WBCAtt: os 607 linfócitos do PBC avaliados pelo modelo em produção do iHealth (ver 02). |
| `ihealth_prob_lla` | WBCAtt: os 607 linfócitos do PBC avaliados pelo modelo em produção do iHealth (ver 02). |
| `ihealth_sinalizou_lla` | WBCAtt: os 607 linfócitos do PBC avaliados pelo modelo em produção do iHealth (ver 02). |

## Observação final

Os arquivos têm objetivos diferentes, e alguns usam informações repetidas para facilitar a comparação. As explicações foram baseadas nos nomes das colunas e no dicionário de dados incluído no material.