"""Gera 02_dados/09_base_atributos_hematologista.csv: uma linha por célula, com atributos morfológicos marcados
por hematologistas em duas bases públicas (os critérios que as medidas automáticas não alcançam, como a razão
núcleo/citoplasma e os nucléolos):

- LeukemiaAttri (MICCAI 2024; ITU + Chughtai Lab, Lahore, Paquistão): ~10 mil leucócitos de esfregaços de pacientes com
  leucemia (LLA, LMA, LPA, LMC, LLC), com tipo de célula e 7 atributos. Anotações COCO do subconjunto H_100X_C1
  (microscópio de alto custo, 100×, câmera 1), baixadas da pasta pública do Google Drive indicada no GitHub dos autores.
  A pasta C2 tem as mesmas células fotografadas por outra câmera, por isso fica de fora.
  O significado dos códigos foi conferido com a Fig. 2 do material suplementar do artigo.
- WBCAtt (NeurIPS 2023; licença MIT): 10.298 leucócitos NORMAIS do PBC (Barcelona) com 11 atributos. Os 607 linfócitos
  do PBC que o iHealth usa como teste externo estão aqui: dá para ligar os atributos à resposta do modelo.

Os arquivos baixados ficam em ~/Downloads/iHealth_FAP_imagens/atributos/ (fora do repositório do produto).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(r"C:\Users\BIG\Downloads\iHealth_FAP")
D = OUT / "02_dados"
SRC = Path(r"C:\Users\BIG\Downloads\iHealth_FAP_imagens\atributos")

TIPO = {"lymphoblast": "linfoblasto", "lymphocyte": "linfocito", "atypical lymphocyte": "linfocito_atipico",
        "myeloblast": "mieloblasto", "monoblast": "monoblasto", "promonocyte": "promonocito", "monocyte": "monocito",
        "neutrophil": "neutrofilo", "myelocyte": "mielocito", "metamyelocyte": "metamielocito",
        "abnormal promyelocyte": "promielocito_anormal", "eosinophil": "eosinofilo", "basophil": "basofilo",
        "none": "artefato", "Lymphocyte": "linfocito", "Neutrophil": "neutrofilo", "Eosinophil": "eosinofilo",
        "Basophil": "basofilo", "Monocyte": "monocito"}
LINFOIDE = {"linfoblasto", "linfocito", "linfocito_atipico"}
DX = {"ALL": "lla", "AML": "lma", "APML": "lpa", "CML": "lmc", "CLL": "llc"}

# ---------------------------------------------------------------- LeukemiaAttri (códigos → valores, Fig. 2 do suplemento)
COD = {
    "cell_size": ("tamanho_celula", {0: "pequena", 1: "media", 2: "grande"}),
    "nuclear_chromatio": ("cromatina", {0: "aberta", 1: "grosseira"}),
    "nuclear_shape": ("forma_nucleo", {0: "regular", 1: "irregular"}),
    "nucleolus": ("nucleolo", {0: "imperceptivel", 1: "proeminente"}),
    "cytoplasm": ("citoplasma", {0: "escasso", 1: "abundante"}),
    "cytoplasmic_basophilia": ("basofilia_citoplasma", {0: "leve", 1: "moderada"}),
    "cytoplasmic_vacuoles": ("vacuolos", {0: "ausentes", 1: "presentes"}),
}
linhas = []
for parte in ("train", "test"):
    d = json.load(open(SRC / f"leukemiaattri_H100X_C1_{parte}.json", encoding="utf-8"))
    img = {i["id"]: i["file_name"] for i in d["images"]}
    for a in d["annotations"]:
        nome = img[a["image_id"]]
        tokens = nome.rsplit(".", 1)[0].split("_")
        lin = dict(base="leukemiaattri", id_celula=f"la_{nome.rsplit('.', 1)[0]}_{a['id']}", id_imagem=nome,
                   id_paciente=f"la_{tokens[0]}", diagnostico_paciente=DX.get(tokens[-1], tokens[-1].lower()),
                   tipo_celula=TIPO[a["category_name"]], particao="treino" if parte == "train" else "teste",
                   largura_caixa_px=a["bbox"][2], altura_caixa_px=a["bbox"][3])
        for orig, (novo, mapa) in COD.items():
            lin[novo] = mapa.get(a[orig])  # código 4 = não se aplica (artefatos)
        linhas.append(lin)
la = pd.DataFrame(linhas)
pd.DataFrame(linhas).to_csv(D / "originais/leukemiaattri_H100X_C1_traduzido.csv", index=False, encoding="utf-8-sig")

# ---------------------------------------------------------------- WBCAtt
w = pd.concat([pd.read_csv(SRC / f"wbcatt_pbc_attr_v1_{s}.csv").assign(particao={"train": "treino", "val": "validacao", "test": "teste"}[s])
               for s in ("train", "val", "test")], ignore_index=True)
w.drop(columns=["particao"]).to_csv(D / "originais/wbcatt_pbc_atributos.csv", index=False, encoding="utf-8-sig")
FORMA_NUC = {"unsegmented-round": "regular", "unsegmented-indented": "irregular", "irregular": "irregular",
             "unsegmented-band": "irregular", "segmented-bilobed": "irregular", "segmented-multilobed": "irregular"}
wb = pd.DataFrame({
    "base": "wbcatt", "id_celula": "wbc_" + w.img_name.str.removesuffix(".jpg"), "id_imagem": w.img_name,
    "id_paciente": None, "diagnostico_paciente": "sem_leucemia", "tipo_celula": w.label.map(TIPO), "particao": w.particao,
    "tamanho_celula": w.cell_size.map({"big": "grande", "small": "pequena"}),
    "cromatina": w.chromatin_density.map({"loosely": "aberta", "densely": "grosseira"}),
    "forma_nucleo": w.nucleus_shape.map(FORMA_NUC),
    "citoplasma": w.nuclear_cytoplasmic_ratio.map({"high": "escasso", "low": "abundante"}),
    "vacuolos": w.cytoplasm_vacuole.map({"yes": "presentes", "no": "ausentes"}),
    "relacao_nucleo_citoplasma": w.nuclear_cytoplasmic_ratio.map({"high": "alta", "low": "baixa"}),
    "forma_nucleo_detalhe": w.nucleus_shape.map({"unsegmented-round": "redondo", "unsegmented-indented": "entalhado",
                                                 "irregular": "irregular", "unsegmented-band": "em_bastao",
                                                 "segmented-bilobed": "bilobulado", "segmented-multilobed": "multilobulado"}),
    "forma_celula": w.cell_shape.map({"round": "redonda", "irregular": "irregular"}),
    "cor_citoplasma": w.cytoplasm_colour.map({"light blue": "azul_claro", "blue": "azul", "purple blue": "azul_arroxeado"}),
    "textura_citoplasma": w.cytoplasm_texture.map({"clear": "limpa", "frosted": "fosca"}),
    "granulos": w.granularity.map({"yes": "sim", "no": "nao"}),
    "tipo_granulo": w.granule_type.map({"small": "pequenos", "round": "redondos", "coarse": "grosseiros", "nil": None}),
    "cor_granulo": w.granule_colour.map({"pink": "rosa", "red": "vermelho", "purple": "roxo", "nil": None}),
})

# ligação com o iHealth: linfócitos do PBC avaliados pelo modelo em produção
pred = pd.read_csv(D / "02_predicoes_teste.csv", low_memory=False)
prod = pred[(pred.modelo == "producao") & (pred.centro == "pbc")]
prod = prod.assign(id_imagem=prod.id_celula.str.removeprefix("PBC_linfocito_"))
wb = wb.merge(prod[["id_imagem", "id_celula", "prob_lla", "sinalizada_lla"]].rename(
    columns={"id_celula": "id_celula_ihealth", "prob_lla": "ihealth_prob_lla", "sinalizada_lla": "ihealth_sinalizou_lla"}),
    on="id_imagem", how="left")

base = pd.concat([la, wb], ignore_index=True)
base.insert(base.columns.get_loc("tipo_celula") + 1, "linfoblasto", base.tipo_celula == "linfoblasto")
base.insert(base.columns.get_loc("tipo_celula") + 1, "linhagem",
            np.where(base.tipo_celula.isin(LINFOIDE), "linfoide", np.where(base.tipo_celula == "artefato", "artefato", "outras")))
base.insert(base.columns.get_loc("diagnostico_paciente") + 1, "paciente_com_lla", base.diagnostico_paciente == "lla")
ORDEM = ["base", "id_celula", "id_imagem", "id_paciente", "diagnostico_paciente", "paciente_com_lla", "tipo_celula", "linhagem",
         "linfoblasto", "particao", "tamanho_celula", "cromatina", "forma_nucleo", "nucleolo", "citoplasma",
         "basofilia_citoplasma", "vacuolos", "relacao_nucleo_citoplasma", "forma_nucleo_detalhe", "forma_celula",
         "cor_citoplasma", "textura_citoplasma", "granulos", "tipo_granulo", "cor_granulo", "largura_caixa_px",
         "altura_caixa_px", "id_celula_ihealth", "ihealth_prob_lla", "ihealth_sinalizou_lla"]
base = base[ORDEM]
assert base.id_celula.is_unique
base.to_csv(D / "09_base_atributos_hematologista.csv", index=False, encoding="utf-8-sig")
base.to_csv(OUT / "03_planilhas_excel/09_base_atributos_hematologista.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")
print(base.shape, base.groupby("base").size().to_dict(), "ligadas ao iHealth:", base.id_celula_ihealth.notna().sum())
