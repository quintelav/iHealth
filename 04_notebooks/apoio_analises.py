"""Leitura da planilha central e gravação das saídas por cartão."""
import argparse
from pathlib import Path
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]


def caminhos():
    parser = argparse.ArgumentParser(description="Análise da planilha central iHealth")
    parser.add_argument("--planilha", type=Path,
                        default=RAIZ / "outputs/planilhas/iHealth_planilha_central.xlsx")
    parser.add_argument("--saida", type=Path, default=RAIZ / "outputs")
    args = parser.parse_args()
    if not args.planilha.is_file():
        parser.error("Indique a planilha central com --planilha caminho.xlsx")
    return args.planilha, args.saida


# As colunas abaixo são as que realmente existem na aba 2 da planilha.
MAP = {
    "ID da unidade": "id_unidade", "Centro": "centro", "Tipo de unidade": "tipo_unidade",
    "LLA": "lla", "Subtipo de LLA": "subtipo_lla", "Grupo (paciente ou pseudo-paciente)": "id_grupo",
    "Uso no modelo": "papel", "Nº de células medidas": "n_celulas_medidas",
    "Diâmetro (px) - média": "diametro_px_media", "Área (px²) - média": "area_px_media",
    "Circularidade - média": "circularidade_media", "Alongamento - média": "alongamento_media",
    "Solidez - média": "solidez_media", "Reentrâncias do contorno - média": "reentrancias_contorno_media",
    "Profundidade da reentrância - média": "profundidade_reentrancia_media",
    "Heterogeneidade da cromatina - média": "heterogeneidade_cromatina_media",
    "Textura fina da cromatina - média": "textura_fina_cromatina_media",
    "Contraste da cromatina - média": "contraste_cromatina_media",
    "Entropia da cromatina - média": "entropia_cromatina_media",
    "Fração de cromatina escura - média": "fracao_cromatina_escura_media",
    "Áreas claras no núcleo - média": "areas_claras_nucleo_media",
    "Fração de áreas claras - média": "fracao_areas_claras_media",
    "Brilho médio - média": "brilho_medio_media", "Roxo médio - média": "roxo_medio_media",
    "Vermelho médio - média": "vermelho_medio_media", "Verde médio - média": "verde_medio_media",
    "Azul médio - média": "azul_medio_media",
    "Esfregaço: % de células grandes": "fracao_celulas_grandes",
    "Esfregaço: % com cromatina homogênea": "fracao_cromatina_homogenea",
    "Esfregaço: variação de tamanho entre células": "variacao_tamanho_celulas",
    "Campo: leucócitos no campo": "leucocitos_no_campo",
    "Campo: variação de tamanho dos leucócitos": "variacao_tamanho_leucocitos",
    "Campo: fração ocupada por leucócitos": "fracao_campo_leucocitos",
    "Controle: brilho do fundo": "brilho_fundo", "Controle: azul do fundo": "azul_fundo",
    "Controle: vermelho do fundo": "vermelho_fundo", "Controle: brilho das hemácias": "brilho_hemacias",
    "Controle: largura da foto (px)": "largura_imagem_px",
}
ID_COLS = list(MAP.values())[:8]
FEATURES = list(MAP.values())[8:]
CENTROS = ["cnmc", "taleqani"]

def txt(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")

def csv(path: Path, frame: pd.DataFrame):
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, encoding="utf-8", float_format="%.8g")

def calculate_base(book):
    # Cada linha representa um paciente ou campo.
    raw = pd.read_excel(book, sheet_name="2. Pacientes e campos")
    missing = set(MAP) - set(raw.columns)
    if missing:
        raise ValueError(f"Colunas ausentes: {sorted(missing)}")
    base = raw[list(MAP)].rename(columns=MAP).copy()
    base["id_unidade"] = base.id_unidade.astype("string")
    base["centro"] = base.centro.map({"C-NMC 2019 (Índia)": "cnmc", "Taleqani (Irã)": "taleqani"})
    base["tipo_unidade"] = base.tipo_unidade.map({"Paciente": "paciente", "Campo de esfregaço": "campo"})
    base["lla"] = base.lla.map({"Sim": True, "Não": False})
    base["papel"] = base.papel.map({"Treino": "treino", "Teste interno": "teste_interno"})
    base["particao"] = base.papel.map({"treino": "treino", "teste_interno": "teste"})
    for k in ("centro", "tipo_unidade", "lla", "papel", "particao", "id_unidade", "id_grupo"):
        if base[k].isna().any():
            raise ValueError(f"Valor ausente ou categoria não prevista: {k}")
    if base.duplicated(["centro", "id_unidade"]).any():
        raise ValueError("Identificadores duplicados dentro de um centro.")
    for c in ["n_celulas_medidas", *FEATURES]:
        orig = base[c].copy()
        base[c] = pd.to_numeric(orig, errors="coerce")
        if (orig.notna() & base[c].isna()).any():
            raise ValueError(f"Valor não numérico inesperado: {c}")
    if base.n_celulas_medidas.isna().any() or (base.n_celulas_medidas < 0).any():
        raise ValueError("Contagem de células ausente ou negativa.")
    if (base.n_celulas_medidas % 1 != 0).any():
        raise ValueError("Contagem de células fracionária.")
    # Um mesmo grupo nos dois conjuntos compromete a avaliação.
    if base.groupby(["centro", "id_grupo"]).particao.nunique().gt(1).any():
        raise ValueError("Grupo encontrado em treino e teste.")
    return base

