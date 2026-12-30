# B26 — Evolução das versões
Reprodução a partir das abas 10 e 11; gráficos e relatório do cartão original ainda não recuperados. O gráfico usa a fase de ajuste fino; a tabela de curvas inclui as duas fases separadas.

| Modelo | Folds | Época de pico da AUC C-NMC (ajuste fino) | AUC final média | AUC final min–max |
|---|---:|---|---:|---|
| v3 | 5 | 4–15 (mediana 11) | 0.908 | 0.855–0.982 |
| v4_gray | 5 | 9–16 (mediana 13) | 0.866 | 0.832–0.905 |
| v4_rgb | 5 | 6–14 (mediana 12) | 0.882 | 0.794–0.960 |
| v5_ft | 5 | 5–10 (mediana 9) | 0.925 | 0.888–0.978 |
| v6_b | 5 | 7–15 (mediana 11) | 0.924 | 0.871–0.985 |
| v6_s | 5 | 9–19 (mediana 15) | 0.933 | 0.897–0.984 |

A época de pico é o máximo observado em cada fold, não o checkpoint escolhido pelo treino original. A tabela também registra época de menor loss de validação e loss ao final. Algumas versões não registram loss de validação; os valores não foram imputados. A perda pode subir enquanto a de treino cai; isso é sinal possível de sobreajuste, não confirmação isolada. A média por época pode usar menos de cinco folds perto do fim por parada em épocas distintas; veja a coluna folds. Comparar AUC do C-NMC e Taleqani separadamente.

## Versão em produção
No C-NMC (43 pacientes), v5_ft alcança AUC 0,9565, sensibilidade 82,61% e especificidade 95,00%; v6_s, 0,9435, 82,61%, 80,00%; v6_b, 0,9652, 91,30%, 75,00%. Nos 28 pacientes novos, a especificidade de v5_ft é 93,33%, maior que v6_s (73,33%) e v6_b (66,67%), mas v6_b melhora sensibilidade (84,62% contra 69,23%). No ALL-IDB1 por campo sem calibração, todos tiveram sensibilidade zero. Assim, manter v5_ft é defensável pelos trade-offs documentados, não porque ela vence todas as métricas. A versão escolhida ainda requer calibração externa e avaliação clínica prospectiva. Não comparar versões com conjuntos ou níveis de agregação diferentes como se fossem equivalentes.
