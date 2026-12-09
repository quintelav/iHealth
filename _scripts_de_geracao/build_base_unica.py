"""Gera 02_dados/00_base_unica.csv: uma linha por célula com tudo o que existe sobre ela.

Rodar depois de build_fap.py e build_base_celula.py. Só lê os CSVs já gerados no pacote.
"""
from pathlib import Path

import pandas as pd

OUT = Path(r"C:\Users\BIG\Downloads\iHealth_FAP")
D = OUT / "02_dados"

cat = pd.read_csv(D / "01_catalogo_celulas.csv", low_memory=False)
base = cat.copy()

# Padronização inicial (colunas derivadas, ao lado das originais)
base["centro_nome"] = base.centro.map({"cnmc": "C-NMC 2019", "taleqani": "Taleqani", "pbc": "PBC", "lmu": "LMU",
                                       "mll23": "MLL23", "ku_optofil": "KU-Optofil", "allidb": "ALL-IDB"})
base["no_treino_do_modelo"] = base.papel == "treino"
n_unid = base.groupby("id_unidade").id_celula.transform("size")
base["celulas_na_unidade"] = n_unid.where(base.tipo_unidade != "celula")

# Medidas morfológicas (C-NMC e Taleqani)
med = pd.read_csv(D / "06_base_caracteristicas_celula.csv", low_memory=False)
cols_med = [c for c in med.columns if c not in cat.columns]
base = base.merge(med[["id_celula"] + cols_med], on="id_celula", how="left")

# Respostas dos modelos (só células de teste)
pred = pd.read_csv(D / "02_predicoes_teste.csv", low_memory=False)
for modelo, pref in [("producao", "prod"), ("candidato_v6_s", "v6s"), ("candidato_v6_b", "v6b")]:
    x = pred[pred.modelo == modelo][["id_celula", "prob_lla", "sinalizada_lla", "fora_do_dominio"]]
    x.columns = ["id_celula", f"{pref}_prob_lla", f"{pref}_sinalizada_lla", f"{pref}_fora_do_dominio"]
    if pref != "prod":
        x = x.drop(columns=[f"{pref}_fora_do_dominio"])
    base = base.merge(x, on="id_celula", how="left")

assert len(base) == len(cat) and base.id_celula.is_unique
base.to_csv(D / "00_base_unica.csv", index=False, encoding="utf-8-sig")
base.to_csv(OUT / "03_planilhas_excel/00_base_unica.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")
print(base.shape)
