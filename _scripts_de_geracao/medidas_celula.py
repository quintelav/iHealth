"""Padrões morfológicos extraídos das imagens, organizados pelos critérios que o hematologista usa para
reconhecer um linfoblasto. Usado por build_base_celula.py.

Mede a célula como o modelo a recebe: o objeto sobre fundo preto.
- C-NMC: objeto segmentado pelos autores da base; é praticamente só o núcleo.
- Taleqani: célula recortada do campo pelo `extract_cells` da API (componente corado, preenchido pelo
  contorno convexo); também fica quase só no núcleo. Os padrões do campo inteiro ficam em build_base_celula.py.
Um anel ao redor do núcleo para medir o citoplasma foi testado e descartado: ele capta o halo do desfoque e a
cor do fundo, não o citoplasma. Por isso a razão núcleo/citoplasma fica fora.

São aproximações simples, explicáveis em sala de aula, e não a avaliação de um hematologista.
Todas as medidas de tamanho estão em pixels: cada laboratório fotografa com outra escala.
"""
from __future__ import annotations

import cv2
import numpy as np


def preenche(mask: np.ndarray) -> np.ndarray:
    inv = np.pad(mask, 1)  # garante que o canto (0, 0) é fundo
    ff = np.zeros((inv.shape[0] + 2, inv.shape[1] + 2), np.uint8)
    cv2.floodFill(inv, ff, (0, 0), 1)
    return mask | (1 - inv[1:-1, 1:-1])


def maior_componente(mask: np.ndarray) -> np.ndarray:
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    if n <= 1:
        return np.zeros_like(mask, np.uint8)
    return (lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)


def contorno(mask: np.ndarray):
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    return max(cnts, key=cv2.contourArea)


def solidez(mask: np.ndarray) -> float:
    c = contorno(mask)
    return min(float(mask.sum()) / (cv2.contourArea(cv2.convexHull(c)) or 1.0), 1.0)


def reentrancias(mask: np.ndarray, diametro: float) -> tuple[int, float]:
    """Reentrâncias do contorno (núcleo entalhado ou clivado): quantas têm profundidade ≥ 8% do diâmetro,
    e a profundidade da maior, relativa ao diâmetro."""
    m = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    c = contorno(maior_componente(m))
    if len(c) < 5:
        return 0, 0.0
    hull = cv2.convexHull(c, returnPoints=False)
    try:
        d = cv2.convexityDefects(c, hull)
    except cv2.error:
        return 0, 0.0
    if d is None:
        return 0, 0.0
    prof = d.reshape(-1, 4)[:, 3] / 256.0 / diametro
    return int((prof >= 0.08).sum()), float(prof.max())


def areas_claras(cinza: np.ndarray, dentro: np.ndarray, diametro: float) -> tuple[int, float]:
    """Áreas claras e arredondadas dentro do núcleo (aproximação de nucléolos): top-hat branco, limiar
    relativo ao desvio do próprio núcleo, componentes de tamanho e forma plausíveis."""
    k = max(int(diametro / 6) | 1, 5)
    th = cv2.morphologyEx(cv2.GaussianBlur(cinza, (0, 0), 1.5), cv2.MORPH_TOPHAT,
                          cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    interior = cv2.erode(dentro.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(bool)
    if interior.sum() < 50:
        return 0, 0.0
    lim = th[interior].mean() + 2.5 * th[interior].std()
    m = ((th > lim) & interior).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    amin, amax = (diametro * 0.04) ** 2, (diametro * 0.25) ** 2
    ok = [i for i in range(1, n) if amin <= stats[i, cv2.CC_STAT_AREA] <= amax]
    return len(ok), float(sum(stats[i, cv2.CC_STAT_AREA] for i in ok)) / float(dentro.sum())


def medidas(rgb: np.ndarray, mask: np.ndarray, mascara_corada: np.ndarray | None = None) -> dict | None:
    """`mask`: objeto que o modelo vê. `mascara_corada` (Taleqani): componente corado antes do contorno
    convexo, usado no contorno (solidez, reentrâncias); no C-NMC o contorno sai do próprio objeto."""
    mask = maior_componente(preenche((mask > 0).astype(np.uint8)))
    if mask.sum() < 200:
        return None
    dentro = mask.astype(bool)
    contorno_mask = mask if mascara_corada is None else maior_componente(mascara_corada)
    area = float(mask.sum())
    diam = float(np.sqrt(4 * area / np.pi))
    c = contorno(mask)
    perim = cv2.arcLength(c, True) or 1.0
    _, (a, b), _ = cv2.fitEllipse(c) if len(c) >= 5 else (None, (1, 1), None)
    n_reent, prof = reentrancias(contorno_mask, diam)
    r, g, bl = (rgb[..., k].astype(np.float32) for k in range(3))
    cinza = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    v = cinza[dentro]
    detalhe = cinza - cv2.GaussianBlur(cinza, (0, 0), 2)  # textura fina (grânulos da cromatina, nucléolos)
    hist = np.histogram(v, bins=32, range=(v.min(), v.max() + 1e-6))[0].astype(float)
    hist = hist[hist > 0] / hist.sum()
    par = dentro[:, 1:] & dentro[:, :-1]
    n_claras, fr_claras = areas_claras(cinza, dentro, diam)
    out = {
        # tamanho
        "area_px": area,
        "diametro_px": diam,
        # forma e contorno
        "circularidade": min(4 * np.pi * area / perim ** 2, 1.0),
        "alongamento": max(a, b) / max(min(a, b), 1e-6),
        "solidez": solidez(contorno_mask),
        "reentrancias_contorno": n_reent,
        "profundidade_reentrancia": prof,
        # cromatina
        "heterogeneidade_cromatina": float(v.std()),
        "textura_fina_cromatina": float(np.abs(detalhe[dentro]).mean()),
        "contraste_cromatina": float(np.abs(cinza[:, 1:] - cinza[:, :-1])[par].mean()),
        "entropia_cromatina": float(-(hist * np.log2(hist)).sum()),
        "fracao_cromatina_escura": float((v < v.mean() - v.std()).mean()),
        # nucléolos (aproximação)
        "areas_claras_nucleo": n_claras,
        "fracao_areas_claras": fr_claras,
        # coloração (depende do laboratório)
        "brilho_medio": float(v.mean()),
        "roxo_medio": float((np.minimum(r, bl) - g)[dentro].mean()),
        "vermelho_medio": float(r[dentro].mean()),
        "verde_medio": float(g[dentro].mean()),
        "azul_medio": float(bl[dentro].mean()),
    }
    return {k: round(float(x), 4) for k, x in out.items()}
