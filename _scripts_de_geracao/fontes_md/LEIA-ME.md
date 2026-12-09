# iHealth — pacote de dados para o FAP

Dados reais do projeto **iHealth**, uma IA de triagem de **leucemia linfoblástica aguda (LLA)** em imagens de células
do sangue, preparados para análise em Python e em planilha. Versão de 2026-10-12.

**Tudo é tabela (CSV e Excel).** As imagens não vão no pacote: a equipe já extraiu delas os padrões que o
hematologista olha (tamanho, contorno, cromatina, nucléolos), padrões do esfregaço inteiro e controles da foto, e o
modelo de IA já respondeu sobre cada célula de teste.

## A pergunta do projeto

> **Quais são os padrões extraídos das imagens dos esfregaços de sangue no microscópio que podem determinar a leucemia linfoblástica aguda (LLA)?**

O detalhamento (subperguntas, colunas que podem ser usadas e entrega esperada) está em
`01_documentacao/04_pergunta_fatores_associados.md`.

## Comece por aqui

**Prefere planilha?** Abra `outputs/planilhas/iHealth_planilha_central.xlsx` e comece pela aba **Início**: ela traz o roteiro ponta a ponta, em 7 etapas, com a aba de cada etapa.

1. Leia `01_documentacao/01_documentacao_projeto.md`: o que é o projeto, o que tem nos dados e as sugestões de trabalho.
2. **Base centralizada:** `02_dados/00_base_unica.csv` reúne tudo numa tabela só, com uma linha por célula. Os outros CSVs são recortes e detalhes.
   **Para a pergunta de pesquisa**, comece por `02_dados/08_catalogo_de_padroes.csv` (o que cada padrão mede e o que o hematologista espera na LLA) e use `02_dados/07_base_padroes_paciente_campo.csv` (uma linha por paciente ou campo de esfregaço). Os critérios que as medidas não alcançam (citoplasma, nucléolos, forma do núcleo) estão marcados por hematologistas em `02_dados/09_base_atributos_hematologista.csv`.
3. Consulte `01_documentacao/02_dicionario_de_dados.md` sempre que tiver dúvida sobre uma coluna.
4. Abra `04_notebooks/01_primeiros_passos.ipynb` para carregar e explorar os dados em Python. Para a auditoria desta etapa, abra `04_notebooks/03_qualidade_dos_dados.ipynb` no VS Code e execute as células em ordem.
5. Leia `01_documentacao/04_pergunta_fatores_associados.md`: a pergunta, as colunas para a análise e o que a equipe já descobriu.
6. Use `01_documentacao/03_CRISP-DM_iHealth.md` como roteiro do projeto: cada fase termina com perguntas em aberto.

## Estrutura
```
iHealth_FAP/
├── LEIA-ME.docx
├── 01_documentacao/
│   ├── 01_documentacao_projeto.docx          visão geral, licenças, projetos
│   ├── 02_dicionario_de_dados.docx           todas as colunas e problemas
│   ├── 03_CRISP-DM_iHealth.docx              CRISP-DM inicial, fase a fase
│   └── 04_pergunta_fatores_associados.docx   pergunta de pesquisa
├── 02_dados/                     CSV padrão (vírgula, ponto decimal): Python
│   ├── 00_base_unica.csv         ★ BASE CENTRALIZADA: 43.619 células × 45 colunas
│   ├── 00_dicionario_de_dados.csv   dicionário em formato de tabela
│   ├── 01_catalogo_celulas.csv   43.619 células de 7 laboratórios × 16 colunas
│   ├── 02_predicoes_teste.csv    69.771 respostas do modelo (3 modelos × 23.257 células de teste)
│   ├── 03_historico_treino.csv   488 épocas de treino (6 modelos × 5 folds)
│   ├── 04_metricas_por_versao.csv   métricas das versões v1.1 → v6
│   ├── 05_auditoria_por_laboratorio.csv   desempenho em cada laboratório
│   ├── 06_base_caracteristicas_celula.csv   28.959 células: padrões de tamanho, contorno, cromatina, nucléolos e cor
│   ├── 07_base_padroes_paciente_campo.csv   ★ BASE DA PERGUNTA: 3.343 pacientes/campos com padrões do esfregaço
│   ├── 08_catalogo_de_padroes.csv           ★ GUIA: cada padrão, o critério do hematologista e o esperado na LLA
│   ├── 09_base_atributos_hematologista.csv  20.414 células com atributos marcados por hematologistas (LeukemiaAttri + WBCAtt)
│   └── originais/                manifest do iHealth, Taleqani, rótulos do C-NMC, LeukemiaAttri e WBCAtt
├── 03_planilhas_excel/           os mesmos CSVs com ";" e vírgula decimal (Excel)
├── 04_notebooks/
│   ├── 01_primeiros_passos.ipynb    primeiras análises e exercícios
│   ├── 02_fatores_associados.ipynb  análise inicial da pergunta de pesquisa
│   └── 03_qualidade_dos_dados.ipynb auditoria de ausências, chaves, categorias e faixas
├── outputs/planilhas/      ★ EXCEL PRONTO: dados organizados, em português, com resumos
│   ├── iHealth_planilha_central.xlsx           ★ PLANILHA OFICIAL: roteiro (Início) + abas 1 a 12 + Dicionário
│   └── anexos_por_celula/                      detalhe por célula (para quem quiser ir além)
│       ├── 02_desempenho_do_modelo.xlsx        todas as respostas da IA, célula a célula
│       ├── 03_base_completa_por_celula.xlsx    base única formatada
│       └── 04_padroes_da_celula.xlsx           padrões de cada célula × LLA
└── _scripts_de_geracao/          scripts que geram o pacote (uso da equipe)
```

## Importante
- **Não há dados de pacientes do iHealth.** Tudo vem de bases científicas públicas e anonimizadas.
- **Uso para ensino e pesquisa, sem fins comerciais** (licenças das bases, ver documentação, seção 8). Cite as bases ao publicar.
- **O iHealth é um projeto de pesquisa de triagem, não faz diagnóstico.** Nenhuma análise deste pacote deve ser usada para decidir o tratamento de alguém.
