"""B15 — Preparacao dados."""
import pandas as pd

from apoio_analises import caminhos, csv, txt, calculate_base, FEATURES, RAIZ


def b15(base, out, local):
    # Resuma as partições existentes sem sortear novos grupos.
    diagnostics = []
    for (centro, part), d in base.groupby(["centro","particao"]):
        diagnostics.append({"centro":centro,"particao":part,"unidades":len(d),"com_lla":int(d.lla.sum()),
                            "sem_lla":int((~d.lla).sum()),"celulas_medidas":int(d.n_celulas_medidas.sum())})
    csv(out/"B15"/"resumo_particoes.csv",pd.DataFrame(diagnostics))
    # Ausência de medição não equivale a uma medida de valor zero.
    quality = pd.DataFrame([{"centro":centro,"coluna":c,"n_total":len(d),"n_validos":int(d[c].notna().sum()),
                             "n_ausentes":int(d[c].isna().sum())} for centro,d in base.groupby("centro") for c in FEATURES])
    csv(out/"B15"/"qualidade_colunas.csv",quality)
    for centro,d in base.groupby("centro"):
        csv(local/"B15"/f"base_preparada_{centro}.csv",d)
    txt(out/"B15"/"README.md",f"""# B15 — Base preparada por paciente/campo
Reprodução da entrega, a partir da aba 2 da planilha central (não é o XLSX original do cartão).

- Uma linha por paciente C-NMC ou campo Taleqani: {len(base)} linhas, chaves (centro, id_unidade) únicas.
- Colunas de identificação, alvo LLA, grupos, uso, partição, características morfológicas, padrões de esfregaço e controles disponíveis foram conservadas.
- As colunas de probabilidade/decisão da IA e faixas prontas não entram como preditores. Número de células é descritivo; cor e controles de aquisição devem ser analisados separadamente, não como padrões da doença.
- O uso no modelo foi convertido em partição treino/teste. Nenhum grupo aparece dos dois lados. Ausências (ex.: controles exclusivos do Taleqani) ficaram vazias; não foram substituídas por zero.
- Os campos sem células medidas foram preservados para a descrição da amostra, mas não têm medidas morfológicas válidas.
- A planilha formatada não contém todos os atributos da base CSV 07 original (por exemplo, altura da imagem); não foi fabricada nenhuma coluna ausente.
- O script gera os CSVs por centro em diretório local, fora do material candidato à publicação. Os resumos agregados estão nesta pasta. Antes de publicar, verifique a licença e autorização do projeto.
""")


if __name__ == "__main__":
    book, out = caminhos()
    # Mantenha os dados individuais fora do repositório.
    local = RAIZ.parent / "iHealth_dados_locais"
    b15(calculate_base(book), out, local)
