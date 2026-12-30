# B25 — IA em cada laboratório e alarmes falsos (revisão)
Fonte: abas 5 e 9 da planilha central. Conferência do relatório original no Drive.

| Modelo | Conjunto | n controles | Especificidade | Falso positivo |
|---|---|---:|---:|---:|
| Produção (v5_ft) | MLL23 linfócitos | 3000 | 69.07% | 30.93% |
| Candidato v6_s | MLL23 linfócitos | 3000 | 75.30% | 24.70% |
| Candidato v6_b | MLL23 linfócitos | 3000 | 63.40% | 36.60% |
| Produção (v5_ft) | KU linfócitos | 3000 | 93.73% | 6.27% |
| Candidato v6_s | KU linfócitos | 3000 | 95.63% | 4.37% |
| Candidato v6_b | KU linfócitos | 3000 | 98.57% | 1.43% |
| Produção (v5_ft) | PBC linfócitos | 607 | 86.16% | 13.84% |
| Candidato v6_s | PBC linfócitos | 607 | 89.95% | 10.05% |
| Candidato v6_b | PBC linfócitos | 607 | 97.36% | 2.64% |

Na produção, MLL23 e KU-Optofil têm especificidades diferentes para linfócitos normais (69,07% e 93,73%). São conjuntos de 3.000 linfócitos cada. Diferenças de captura, microscópio, corante e composição podem explicar o resultado; estes dados não identificam uma causa única. Não misturar linfócitos normais, reativos e outros blastos. O candidato v6_s melhora ou empata a especificidade nos subconjuntos comparáveis da aba 9, mas não necessariamente sensibilidade ou desempenho por paciente.

## Alarmes falsos em 607 linfócitos do PBC (produção)

| Atributo | Categoria | Alarmes/n | Taxa |
|---|---|---:|---:|
| Forma do núcleo | Irregular | 30/124 | 24.19% |
| Forma do núcleo | Regular | 54/483 | 11.18% |
| Relação núcleo/citoplasma | Alta | 83/559 | 14.85% |
| Relação núcleo/citoplasma | Baixa | 1/48 | 2.08% |
| Cor do citoplasma | Azul | 70/375 | 18.67% |
| Cor do citoplasma | Azul-arroxeado | 12/213 | 5.63% |
| Cor do citoplasma | Azul-claro | 2/19 | 10.53% |
| Forma do núcleo (detalhe) | Entalhado | 23/106 | 21.70% |
| Forma do núcleo (detalhe) | Irregular | 7/18 | 38.89% |
| Forma do núcleo (detalhe) | Redondo | 54/483 | 11.18% |

O relatório original acerta a maior taxa para núcleo irregular e relação N/C alta. Corrige-se a cor: a variável disponível é **cor do citoplasma**, não do núcleo. Os resultados do PBC não podem ser generalizados automaticamente para MLL23 ou KU. O painel é auxiliar à pesquisa de triagem, não evidência de validação clínica.
