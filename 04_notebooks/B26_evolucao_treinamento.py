"""B26 — Evolucao treinamento."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from apoio_analises import caminhos, csv, txt


def b26(book,out):
    # Leia as métricas já registradas, sem treinar a rede novamente.
    hist=pd.read_excel(book,sheet_name="11. IA - histórico de treino")
    met=pd.read_excel(book,sheet_name="10. IA - versões")
    dest=out/"B26";dest.mkdir(parents=True,exist_ok=True)
    # Não confundir épocas que reiniciam no ajuste fino: manter fases separadas.
    phase="Rede inteira (ajuste fino)"; ft=hist[hist.Etapa.eq(phase)].copy()
    figs,ax=plt.subplots(3,2,figsize=(12,11),constrained_layout=True)
    for (modelo,d),axis in zip(ft.groupby("Modelo"),ax.flat):
        for _,g in d.groupby("Fold"):
            g=g.sort_values("Época")
            axis.plot(g["Época"],g["Erro no treino (loss)"],color="#526c91",alpha=.25)
            axis.plot(g["Época"],g["Erro na validação (loss)"],color="#b6583f",alpha=.25)
        means=d.groupby("Época")[["Erro no treino (loss)","Erro na validação (loss)","AUC validação C-NMC"]].mean()
        axis.plot(means.index,means.iloc[:,0],label="Loss treino",c="#30578d")
        if means.iloc[:,1].notna().any():
            axis.plot(means.index,means.iloc[:,1],label="Loss validação",c="#b6583f")
        else:
            axis.text(.03,.03,"Loss de validação não registrado",transform=axis.transAxes,fontsize=8,color="#59636f")
        handles,labels=axis.get_legend_handles_labels()
        if not means.iloc[:,2].isna().all():
            a2=axis.twinx();a2.plot(means.index,means.iloc[:,2],label="AUC C-NMC",c="#168b79");a2.set_ylim(.65,1);a2.set_ylabel("AUC",color="#168b79")
            h2,l2=a2.get_legend_handles_labels();handles+=h2;labels+=l2
        axis.set_title(modelo);axis.set_xlabel("Época de ajuste fino");axis.set_ylabel("Loss");axis.legend(handles,labels,fontsize=8,loc="upper right");axis.grid(alpha=.2)
    figs.suptitle("Evolução dos modelos — ajuste fino; curvas por fold e média")
    figs.savefig(dest/"curvas_ajuste_fino.png",dpi=150);plt.close(figs)
    # Inclui as duas fases na tabela e registra o n de folds em cada época.
    summary=hist.groupby(["Modelo","Etapa","Época"],as_index=False).agg(
        folds=("Fold","nunique"),loss_treino=("Erro no treino (loss)","mean"),
        loss_validacao=("Erro na validação (loss)","mean"),auc_cnmc=("AUC validação C-NMC","mean"),
        auc_taleqani=("AUC validação Taleqani","mean"))
    csv(dest/"curvas_por_epoca.csv",summary)
    # A época de maior AUC observada pode diferir do checkpoint salvo.
    best=[]
    for (model,fold),d in ft.groupby(["Modelo","Fold"]):
        g=d.sort_values("Época").dropna(subset=["AUC validação C-NMC"])
        if g.empty:continue
        peak=g.loc[g["AUC validação C-NMC"].idxmax()]; end=g.iloc[-1]
        loss_valid = d.dropna(subset=["Erro na validação (loss)"])
        least = loss_valid.loc[loss_valid["Erro na validação (loss)"].idxmin()] if not loss_valid.empty else None
        best.append(dict(modelo=model,fold=fold,epoca_pico_auc=int(peak["Época"]),auc_pico=peak["AUC validação C-NMC"],
                         epoca_final=int(end["Época"]),auc_final=end["AUC validação C-NMC"],
                         epoca_min_loss_validacao=int(least["Época"]) if least is not None else np.nan,loss_validacao_min=least["Erro na validação (loss)"] if least is not None else np.nan,
                         loss_validacao_final=end["Erro na validação (loss)"],loss_treino_final=end["Erro no treino (loss)"]))
    best=pd.DataFrame(best);csv(dest/"picos_por_fold.csv",best)
    folds=best.groupby("modelo",as_index=False).agg(n_folds=("fold","size"),min_epoca_pico=("epoca_pico_auc","min"),
         mediana_epoca_pico=("epoca_pico_auc","median"),max_epoca_pico=("epoca_pico_auc","max"),auc_final_media=("auc_final","mean"),auc_final_dp=("auc_final","std"),
         auc_final_min=("auc_final","min"),auc_final_max=("auc_final","max"))
    csv(dest/"resumo_folds.csv",folds)
    cmp=met[met["Versão"].isin(["v5_ft","v6_s","v6_b"]) & met["Nível"].isin(["paciente","campo"])]
    csv(dest/"comparacao_unidade.csv",cmp[["Versão","Conjunto","Nível","N","Com LLA","AUC","Sensibilidade","Especificidade"]])
    tab="\n".join(f"| {r.modelo} | {r.n_folds} | {r.min_epoca_pico}–{r.max_epoca_pico} (mediana {r.mediana_epoca_pico:g}) | {r.auc_final_media:.3f} | {r.auc_final_min:.3f}–{r.auc_final_max:.3f} |" for r in folds.itertuples())
    txt(dest/"README.md",f"""# B26 — Evolução das versões
Reprodução a partir das abas 10 e 11; gráficos e relatório do cartão original ainda não recuperados. O gráfico usa a fase de ajuste fino; a tabela de curvas inclui as duas fases separadas.

| Modelo | Folds | Época de pico da AUC C-NMC (ajuste fino) | AUC final média | AUC final min–max |
|---|---:|---|---:|---|
{tab}

A época de pico é o máximo observado em cada fold, não o checkpoint escolhido pelo treino original. A tabela também registra época de menor loss de validação e loss ao final. Algumas versões não registram loss de validação; os valores não foram imputados. A perda pode subir enquanto a de treino cai; isso é sinal possível de sobreajuste, não confirmação isolada. A média por época pode usar menos de cinco folds perto do fim por parada em épocas distintas; veja a coluna folds. Comparar AUC do C-NMC e Taleqani separadamente.

## Versão em produção
No C-NMC (43 pacientes), v5_ft alcança AUC 0,9565, sensibilidade 82,61% e especificidade 95,00%; v6_s, 0,9435, 82,61%, 80,00%; v6_b, 0,9652, 91,30%, 75,00%. Nos 28 pacientes novos, a especificidade de v5_ft é 93,33%, maior que v6_s (73,33%) e v6_b (66,67%), mas v6_b melhora sensibilidade (84,62% contra 69,23%). No ALL-IDB1 por campo sem calibração, todos tiveram sensibilidade zero. Assim, manter v5_ft é defensável pelos trade-offs documentados, não porque ela vence todas as métricas. A versão escolhida ainda requer calibração externa e avaliação clínica prospectiva. Não comparar versões com conjuntos ou níveis de agregação diferentes como se fossem equivalentes.
""")


if __name__ == "__main__":
    book, out = caminhos()
    b26(book, out)
