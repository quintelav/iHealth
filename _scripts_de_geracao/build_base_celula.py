"""Gera os padrões extraídos das imagens:
- 02_dados/06_base_caracteristicas_celula.csv: uma linha por célula (C-NMC e Taleqani);
- 02_dados/originais/padroes_campo_taleqani.csv: uma linha por campo de esfregaço do Taleqani (padrões do campo),
  usado por build_base_unidade.py.

Rodar depois de build_fap.py. Precisa das imagens (não vão no pacote), baixadas do Kaggle para
~/Downloads/iHealth_FAP_imagens/ (fora do repositório do produto, que é só lido):
- C-NMC 2019: andrewmvd/leukemia-classification → cnmc/C-NMC_Leukemia/
- Taleqani: mohammadamireshraghi/blood-cell-cancer-all-4class → taleqani_full/
As células do Taleqani são recortadas dos campos com a mesma regra da API (cópia de api/app/cells.py,
sem importar o código do produto), na mesma ordem, para que os nomes (<campo>_c<i>) batam com o catálogo.
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from PIL import Image

from medidas_celula import medidas

REPO = Path(r"C:\Users\BIG\ihealth\ihealth-models")
OUT = Path(r"C:\Users\BIG\Downloads\iHealth_FAP")
D = OUT / "02_dados"
IMG = Path(r"C:\Users\BIG\Downloads\iHealth_FAP_imagens")
CNMC = IMG / "cnmc/C-NMC_Leukemia"
TQ = IMG / "taleqani_full"


def magenta_map(img):  # = api/app/cells.py
    f = img.astype(np.int16)
    m = np.minimum(f[..., 0], f[..., 2]) - f[..., 1]
    return cv2.GaussianBlur(np.clip(m, 0, 255).astype(np.uint8), (5, 5), 0)


def fill_holes(mask):  # = api/app/cells.py
    h, w = mask.shape
    ff = np.zeros((h + 2, w + 2), np.uint8)
    inv = mask.copy()
    cv2.floodFill(inv, ff, (0, 0), 1)
    return mask | (1 - inv)


def componentes(img, max_cells=12, min_area=1200, max_area=16000, min_thr=20, border=6, pad_frac=0.08):
    """Mesma seleção e mesma ordem de `extract_cells`. Devolve o recorte, a máscara que o modelo vê
    (contorno convexo dilatado, como na API) e a máscara crua do componente corado."""
    h, w = img.shape[:2]
    mag = magenta_map(img)
    thr, _ = cv2.threshold(mag, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    m = (mag > max(thr, min_thr)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    m = fill_holes(m)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    cand = []
    for i in range(1, n):
        x, y, bw, bh, area = stats[i]
        if min_area <= area <= max_area and not (x <= border or y <= border or x + bw >= w - border or y + bh >= h - border):
            cand.append((i, (int(x), int(y), int(bw), int(bh), int(area))))
    cand.sort(key=lambda c: -c[1][4])
    componentes.todos = cand  # todos os candidatos (para os padrões do campo)
    componentes.mascara = m
    for i, (x, y, bw, bh, _) in cand[:max_cells]:
        px, py = int(bw * pad_frac) + 3, int(bh * pad_frac) + 3
        x0, y0, x1, y1 = max(x - px, 0), max(y - py, 0), min(x + bw + px, w), min(y + bh + py, h)
        crua = (lab[y0:y1, x0:x1] == i).astype(np.uint8)
        cnts, _ = cv2.findContours(crua, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cheia = crua.copy()
        cv2.drawContours(cheia, [cv2.convexHull(np.concatenate(cnts))], -1, 1, thickness=cv2.FILLED)
        cheia = cv2.dilate(cheia, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        yield img[y0:y1, x0:x1], cheia, crua, (x0, y0)


def mede_cnmc(item):
    nome, caminho = item
    rgb = np.array(Image.open(caminho).convert("RGB"))
    m = medidas(rgb, (rgb.max(axis=2) > 15).astype(np.uint8))
    return [dict(id_celula=nome, **m)] if m else []


def fundo_do_campo(img, mascara):
    """Cor do fundo do esfregaço: pixels fora dos leucócitos e entre os 40% mais claros (plasma, não hemácias)."""
    fora = cv2.dilate(mascara, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) == 0
    if fora.sum() < 100:  # campo tomado por corante: usa a imagem toda
        fora = np.ones_like(fora)
    cz = img.mean(axis=2)
    claro = fora & (cz >= np.percentile(cz[fora], 60))
    return np.median(img[claro].reshape(-1, 3), axis=0).astype(np.float32), fora


def mede_campo(item):
    campo, caminho = item
    img = np.array(Image.open(caminho).convert("RGB"))
    celulas = []
    comps = list(componentes(img))
    fundo, fora = fundo_do_campo(img, componentes.mascara)
    for k, (rgb, cheia, crua, box) in enumerate(comps):
        m = medidas(rgb, cheia, mascara_corada=crua)
        if m:
            celulas.append(dict(id_celula=f"{campo}_c{k}", **m))
    areas = np.array([c[1][4] for c in componentes.todos], float)
    cz = img.mean(axis=2)
    escuro_fora = fora & (cz < np.percentile(cz[fora], 60))  # hemácias e restos, fora dos leucócitos
    padrao = dict(
        id_unidade=campo, leucocitos_no_campo=len(areas),
        area_media_leucocitos_px=areas.mean() if len(areas) else np.nan,
        variacao_tamanho_leucocitos=areas.std() / areas.mean() if len(areas) > 1 else np.nan,
        fracao_campo_leucocitos=float(componentes.mascara.mean()),
        brilho_fundo=float(fundo.mean()), vermelho_fundo=float(fundo[0]), verde_fundo=float(fundo[1]), azul_fundo=float(fundo[2]),
        brilho_hemacias=float(cz[escuro_fora].mean()) if escuro_fora.any() else np.nan,
        largura_imagem_px=img.shape[1], altura_imagem_px=img.shape[0],
    )
    return celulas, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in padrao.items()}


if __name__ == "__main__":
    cat = pd.read_csv(D / "01_catalogo_celulas.csv", low_memory=False)

    # C-NMC: treino (nome original) e validation_data (renomeado para val_<n>.bmp no catálogo)
    itens = [(p.name, p) for p in CNMC.glob("training_data/fold_*/*/*.bmp")]
    itens += [(f"val_{p.name}", p) for p in CNMC.glob("validation_data/C-NMC_test_prelim_phase_data/*.bmp")]
    # Taleqani: campo → arquivo local
    campos = pd.read_csv(REPO / "v5/results_retreino/taleqani_fields.csv")
    local = {f"{p.parent.name}/{p.name}": p for p in TQ.rglob("*.jpg")}
    tq = [(r.field_id, local["/".join(r.filepath.split("/")[-2:])]) for r in campos.itertuples()]

    with ProcessPoolExecutor(max_workers=6) as ex:
        rows = [r for rs in ex.map(mede_cnmc, itens, chunksize=64) for r in rs]
        res_campos = list(ex.map(mede_campo, tq, chunksize=16))
    rows += [r for cs, _ in res_campos for r in cs]
    med = pd.DataFrame(rows)
    pd.DataFrame([p for _, p in res_campos]).to_csv(D / "originais/padroes_campo_taleqani.csv", index=False)

    ID = ["centro", "id_celula", "id_unidade", "tipo_unidade", "id_grupo", "tipo_celula", "subtipo_lla", "lla",
          "papel", "particao", "fold_cv", "subconjunto"]
    base = cat[cat.centro.isin(["cnmc", "taleqani"])][ID].merge(med, on="id_celula", how="left")
    falta = base.area_px.isna()
    print(f"{len(base)} células; sem medida: {falta.sum()} ({base[falta].centro.value_counts().to_dict()})")
    print(f"medidas sem célula no catálogo: {(~med.id_celula.isin(base.id_celula)).sum()}")
    base.to_csv(D / "06_base_caracteristicas_celula.csv", index=False, encoding="utf-8-sig")
    base.to_csv(OUT / "03_planilhas_excel/06_base_caracteristicas_celula.csv", index=False, sep=";", decimal=",",
                encoding="utf-8-sig")
    print(base.shape)
    # rótulos originais do validation_data do C-NMC (liga val_<n>.bmp ao nome original UID_...)
    import shutil
    shutil.copy(CNMC / "validation_data/C-NMC_test_prelim_phase_data_labels.csv",
                D / "originais/cnmc_validation_labels.csv")
