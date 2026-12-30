"""B11 — Caracterizacao amostra."""
import pandas as pd

from apoio_analises import caminhos, csv, txt, calculate_base


def b11(base, out):
    # Conte unidades e células separadamente para evitar confundir os denominadores.
    rows = []
    for centro, d in base.groupby("centro"):
        pos = d.lla.eq(True)
        rows.append(dict(centro=centro, unidades=len(d), com_lla=int(pos.sum()),
                         sem_lla=int((~pos).sum()), pct_lla_unidades=100*pos.mean(),
                         celulas=int(d.n_celulas_medidas.sum()),
                         celulas_em_unidades_lla=int(d.loc[pos, "n_celulas_medidas"].sum()),
                         pct_celulas_em_unidades_lla=100*d.loc[pos,"n_celulas_medidas"].sum()/d.n_celulas_medidas.sum(),
                         min_celulas=int(d.n_celulas_medidas.min()), mediana_celulas=d.n_celulas_medidas.median(),
                         max_celulas=int(d.n_celulas_medidas.max()), media_celulas=d.n_celulas_medidas.mean()))
    summary = pd.DataFrame(rows)
    csv(out/"B11"/"resumo_amostra.csv", summary)
    n = summary.unidades.sum(); total = summary.celulas.sum()
    tab = "\n".join(f"| {r.centro} | {r.unidades} | {r.com_lla} | {r.sem_lla} | {r.pct_lla_unidades:.2f}% | {r.celulas} | {r.celulas_em_unidades_lla} | {r.pct_celulas_em_unidades_lla:.2f}% |" for r in summary.itertuples())
    cn = summary.set_index("centro").loc["cnmc"]; tq = summary.set_index("centro").loc["taleqani"]
    txt(out/"B11"/"README.md", f"""# B11 — Tamanho da amostra (conferência)
Fonte: planilha central, aba 2; relatório original B11 no Trello/Drive. Valores recalculados, não copiados do relatório.

| Centro | Unidades | LLA | Controle | % LLA por unidade | Células medidas | Células em unidades LLA | % por célula* |
|---|---:|---:|---:|---:|---:|---:|---:|
{tab}

- Total: {n} unidades e {total} células medidas. {summary.com_lla.sum()} unidades com LLA ({100*summary.com_lla.sum()/n:.2f}%); {summary.celulas_em_unidades_lla.sum()} células em unidades com LLA ({100*summary.celulas_em_unidades_lla.sum()/total:.2f}%).
- C-NMC: mínimo {cn.min_celulas:.0f}, mediana {cn.mediana_celulas:.0f}, máximo {cn.max_celulas:.0f} e média {cn.media_celulas:.2f} células por paciente.
- Taleqani: mediana {tq.mediana_celulas:.0f}, mínimo {tq.min_celulas:.0f} e máximo {tq.max_celulas:.0f} células por campo; {int((base.loc[base.centro.eq('taleqani'),'n_celulas_medidas']==0).sum())} campos sem recorte medido.

* A proporção por célula é ponderada por células em unidades com LLA; não significa que cada célula seja um linfoblasto. Os campos Taleqani não correspondem a pacientes identificados.

O original está numericamente consistente. As análises por paciente/campo evitam peso excessivo de unidades com mais células. Grupos devem permanecer juntos na partição e análises inferenciais exigem tratamento da dependência entre campos/pseudo-pacientes.
""")


if __name__ == "__main__":
    book, out = caminhos()
    b11(calculate_base(book), out)
