# B09 — Mapa das bases de dados (revisado)

Mapa da entrega original conferido com o LEIA-ME, o dicionário de dados do projeto e a planilha central de outubro de 2026. Quantidades das bases CSV não disponíveis localmente são aquelas **documentadas no pacote**, e não contagens novamente executadas. As abas disponíveis foram conferidas.

| Arquivo em 02_dados | Unidade de cada linha | Número de registros documentados | Uso |
|---|---|---:|---|
| 00_base_unica.csv | Célula, com variáveis derivadas | 43.619 | Integração de catálogo, padrões e predições |
| 00_dicionario_de_dados.csv | Descrição de variável/coluna | Não informado | Consultar significados |
| 01_catalogo_celulas.csv | Célula | 43.619 | Identificação, origem, rótulo e partição |
| 02_predicoes_teste.csv | Predição por célula e modelo | 69.771 | Comparação das respostas de três modelos em 23.257 células |
| 03_historico_treino.csv | Época, fold e versão | 488 | Curvas de aprendizagem |
| 04_metricas_por_versao.csv | Versão, conjunto e nível de agregação | 79 | Comparação de desempenho |
| 05_auditoria_por_laboratorio.csv | Grupo de avaliação por centro/modelo/nível | 47 | Auditoria de generalização e alarmes falsos |
| 06_base_caracteristicas_celula.csv | Célula medida | 28.959 | Medidas automáticas |
| **07_base_padroes_paciente_campo.csv** | **Paciente C-NMC ou campo Taleqani** | **3.343** | **Base principal da pergunta de pesquisa** |
| 08_catalogo_de_padroes.csv | Padrão/critério hematológico | 33 | Hipóteses e direção esperada |
| 09_base_atributos_hematologista.csv | Célula com atributos marcados | 20.414 | Comparação entre descritores automáticos e humanos |

## Correções em relação ao mapa original
- 01 é uma base por célula; o mapa original marcava “Não”.
- O dicionário não possui uma linha por célula; seu número de linhas não foi confirmado.
- 02 contém uma linha por predição e modelo; 03 contém uma linha por época/fold/modelo.
- 06 tem 28.959 células documentadas; a aba de pacientes/campos é uma agregação, não a mesma granularidade.
- A análise principal utiliza 07 e unidade paciente/campo, com 33 padrões no catálogo 08; os atributos 09 auxiliam a interpretação.

Conferidos na planilha central: 3.343 unidades (aba 2), 33 padrões (aba 1), 20.414 linhas de atributos (aba 5), 47 linhas de auditoria (aba 9), 79 linhas de métricas (aba 10), 488 linhas de histórico (aba 11). A planilha é uma versão formatada com menos colunas em algumas abas. Não substitui os CSVs originais.

## Inventário local

O CSV mapeamento_bases.csv registra apenas os quatro anexos disponíveis para esta conferência (04, 05, 07 e 09). O script B09 substitui o inventário pelos CSVs presentes na pasta indicada em cada execução. Campos vazios podem refletir medições que não se aplicam ao conjunto.
