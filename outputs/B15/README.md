# B15 — Base preparada por paciente/campo
Reprodução da entrega, a partir da aba 2 da planilha central (não é o XLSX original do cartão).

- Uma linha por paciente C-NMC ou campo Taleqani: 3343 linhas, chaves (centro, id_unidade) únicas.
- Colunas de identificação, alvo LLA, grupos, uso, partição, características morfológicas, padrões de esfregaço e controles disponíveis foram conservadas.
- As colunas de probabilidade/decisão da IA e faixas prontas não entram como preditores. Número de células é descritivo; cor e controles de aquisição devem ser analisados separadamente, não como padrões da doença.
- O uso no modelo foi convertido em partição treino/teste. Nenhum grupo aparece dos dois lados. Ausências (ex.: controles exclusivos do Taleqani) ficaram vazias; não foram substituídas por zero.
- Os campos sem células medidas foram preservados para a descrição da amostra, mas não têm medidas morfológicas válidas.
- A planilha formatada não contém todos os atributos da base CSV 07 original (por exemplo, altura da imagem); não foi fabricada nenhuma coluna ausente.
- O script gera os CSVs por centro em diretório local, fora do material candidato à publicação. Os resumos agregados estão nesta pasta. Antes de publicar, verifique a licença e autorização do projeto.
