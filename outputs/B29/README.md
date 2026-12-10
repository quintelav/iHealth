# B29 — Painel iHealth

Pacote do painel de monitoramento da Sprint 4 e dos arquivos tabulares fornecidos junto com ele.

- `Painel_iHealth_Sprint4.pbix`: arquivo do painel Power BI, com modelo de dados incorporado.
- `04_metricas_por_versao.csv`: métricas por versão e nível de agregação (79 registros).
- `05_auditoria_por_laboratorio.csv`: métricas por centro/laboratório (47 registros).
- `07_base_padroes_paciente_campo.csv`: base agregada por paciente/campo (3.343 registros).

Os CSVs estão separados por ponto e vírgula. Os arquivos desta pasta são as versões recebidas junto ao painel em 09/12/2026; elas diferem dos arquivos homônimos mantidos em `02_dados/`. A base 07 contém linhas por unidade paciente/campo; o PBIX também inclui um modelo de dados. Considere essa granularidade ao compartilhar ou reutilizar o pacote.

A estrutura interna do PBIX foi inspecionada: uma página com filtros, gráficos e caixas de texto. Os cálculos e a renderização visual precisam ser conferidos no Power BI antes de interpretar os indicadores como resultados validados.
