"""Gera a base principal da pergunta de pesquisa e o catálogo de padrões:
- 02_dados/07_base_padroes_paciente_campo.csv: uma linha por paciente (C-NMC) ou campo de esfregaço (Taleqani),
  com os padrões das células resumidos, os padrões do campo e a resposta do modelo em produção;
- 02_dados/08_catalogo_de_padroes.csv: o que cada padrão mede e o que o hematologista espera ver na LLA.

Rodar depois de build_base_celula.py e build_fap.py. Só lê CSVs do pacote.
"""
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(r"C:\Users\BIG\Downloads\iHealth_FAP")
D = OUT / "02_dados"

# (coluna, grupo, nível, critério do hematologista, esperado na LLA, como foi medido, cuidado)
CATALOGO = [
    ("diametro_px", "Tamanho", "célula", "Tamanho da célula: o linfoblasto costuma ser maior que o linfócito maduro (na LLA L2, bem maior)",
     "maior", "Diâmetro de um círculo com a mesma área do objeto segmentado", "Pixels: só compare dentro do mesmo centro"),
    ("area_px", "Tamanho", "célula", "Tamanho da célula", "maior", "Área do objeto segmentado", "Pixels: só compare dentro do mesmo centro"),
    ("circularidade", "Forma e contorno", "célula", "Contorno do núcleo: regular no linfócito; pode ser irregular no blasto",
     "menor (contorno mais irregular)", "4π·área/perímetro²; 1 = círculo", "O recorte automático também deixa o contorno irregular"),
    ("alongamento", "Forma e contorno", "célula", "Forma do núcleo (redondo × oval)", "sem direção clara", "Eixo maior ÷ eixo menor da elipse ajustada", ""),
    ("solidez", "Forma e contorno", "célula", "Contorno do núcleo com falhas", "menor", "Área ÷ área do contorno convexo",
     "No Taleqani, falhas também vêm de cromatina clara que o recorte não pega"),
    ("reentrancias_contorno", "Forma e contorno", "célula", "Núcleo entalhado ou clivado (fendas): comum em blastos L2",
     "mais reentrâncias", "Número de reentrâncias do contorno com profundidade ≥ 8% do diâmetro",
     "Neutrófilos (núcleo segmentado) nos campos benignos do Taleqani também têm muitas"),
    ("profundidade_reentrancia", "Forma e contorno", "célula", "Fenda nuclear profunda", "maior", "Profundidade da maior reentrância ÷ diâmetro", ""),
    ("heterogeneidade_cromatina", "Cromatina", "célula", "Cromatina: fina e homogênea no blasto; grosseira, em blocos, no linfócito maduro",
     "menor (mais homogênea)", "Desvio-padrão do brilho dentro do núcleo", "Foco e compressão da imagem também mudam a textura"),
    ("textura_fina_cromatina", "Cromatina", "célula", "Grânulos de cromatina condensada", "menor", "Média dos detalhes finos (imagem − imagem borrada)", "Sensível ao foco"),
    ("contraste_cromatina", "Cromatina", "célula", "Contraste entre pixels vizinhos (cromatina em blocos)", "menor", "Diferença média de brilho entre pixels vizinhos", "Sensível ao foco"),
    ("entropia_cromatina", "Cromatina", "célula", "Variedade de tons no núcleo", "sem direção clara", "Entropia do histograma de brilho (32 faixas)", ""),
    ("fracao_cromatina_escura", "Cromatina", "célula", "Cromatina condensada (escura)", "menor", "Fração do núcleo mais escura que a média − 1 desvio", ""),
    ("areas_claras_nucleo", "Nucléolos", "célula", "Nucléolos visíveis: típicos do blasto; ausentes no linfócito maduro",
     "mais", "Número de áreas claras e arredondadas dentro do núcleo (top-hat)", "Aproximação grosseira: também conta falhas de coloração"),
    ("fracao_areas_claras", "Nucléolos", "célula", "Nucléolos", "maior", "Área das áreas claras ÷ área do núcleo", "Aproximação grosseira"),
    ("brilho_medio", "Coloração", "célula", "Não é critério morfológico: depende do corante e da câmera",
     "não deveria importar", "Brilho médio dentro da célula", "Se separa LLA, desconfie de atalho de laboratório"),
    ("roxo_medio", "Coloração", "célula", "Intensidade da coloração", "não deveria importar", "min(R, B) − G dentro da célula", "Depende do corante"),
    ("vermelho_medio", "Coloração", "célula", "Cor", "não deveria importar", "Média do canal vermelho", "Depende do corante e da câmera"),
    ("verde_medio", "Coloração", "célula", "Cor", "não deveria importar", "Média do canal verde", "Depende do corante e da câmera"),
    ("azul_medio", "Coloração", "célula", "Cor (basofilia)", "não deveria importar", "Média do canal azul", "Depende do corante e da câmera"),
    ("fracao_celulas_grandes", "Esfregaço (paciente/campo)", "paciente/campo",
     "Quantas células grandes o esfregaço tem (o hematologista conta a % de blastos)", "maior",
     "% das células do paciente/campo com diâmetro acima do percentil 75 das células normais de TREINO do mesmo centro", ""),
    ("fracao_cromatina_homogenea", "Esfregaço (paciente/campo)", "paciente/campo", "Quantas células têm cromatina fina", "maior",
     "% das células com heterogeneidade abaixo do percentil 25 das células normais de TREINO do mesmo centro", ""),
    ("variacao_tamanho_celulas", "Esfregaço (paciente/campo)", "paciente/campo",
     "População monótona: na LLA os blastos tendem a ser parecidos entre si; o sangue normal mistura células diferentes",
     "menor (população monótona)", "Coeficiente de variação do diâmetro entre as células do paciente/campo", "Precisa de várias células"),
    ("leucocitos_no_campo", "Esfregaço (paciente/campo)", "campo", "Quantidade de leucócitos (a LLA costuma aumentar os glóbulos brancos)",
     "mais", "Leucócitos candidatos encontrados no campo (Taleqani)", "Depende de como o fotógrafo escolheu o campo"),
    ("variacao_tamanho_leucocitos", "Esfregaço (paciente/campo)", "campo", "População monótona de leucócitos no campo", "menor (população monótona)",
     "Coeficiente de variação da área dos leucócitos do campo", ""),
    ("fracao_campo_leucocitos", "Esfregaço (paciente/campo)", "campo", "Quanto do campo é ocupado por leucócitos", "maior", "Fração da imagem coberta por leucócitos", ""),
    ("brilho_fundo", "Controle de aquisição", "campo", "Não é padrão da doença: luz do microscópio e câmera",
     "não deveria importar", "Brilho do plasma (fundo claro) do campo", "Se separa LLA ou subtipo, é atalho de aquisição"),
    ("vermelho_fundo, verde_fundo, azul_fundo", "Controle de aquisição", "campo", "Cor do fundo", "não deveria importar", "Cor do plasma", "Atalho de aquisição"),
    ("brilho_hemacias", "Controle de aquisição", "campo", "Coloração das hemácias", "não deveria importar", "Brilho médio da parte escura fora dos leucócitos", "Atalho de aquisição"),
    ("largura_imagem_px, altura_imagem_px", "Controle de aquisição", "campo", "Tamanho da foto", "não deveria importar", "Dimensões do arquivo", "Atalho de aquisição"),
]
CEL = [c[0] for c in CATALOGO if c[2] == "célula"]

car = pd.read_csv(D / "06_base_caracteristicas_celula.csv", low_memory=False)
car["lla"] = car.lla.astype(str).eq("True")
campo = pd.read_csv(D / "originais/padroes_campo_taleqani.csv")
cat = pd.read_csv(D / "01_catalogo_celulas.csv", low_memory=False)
pred = pd.read_csv(D / "02_predicoes_teste.csv", low_memory=False)
prod = pred[pred.modelo == "producao"]

# cortes de referência: células NORMAIS de TREINO de cada centro (o teste não participa)
ref = car[(car.particao == "treino") & ~car.lla].groupby("centro")
p75_diam = ref.diametro_px.quantile(0.75)
p25_het = ref.heterogeneidade_cromatina.quantile(0.25)
car["_grande"] = car.diametro_px > car.centro.map(p75_diam)
car["_homog"] = car.heterogeneidade_cromatina < car.centro.map(p25_het)

g = car.groupby("id_unidade")
uni = g.agg(centro=("centro", "first"), tipo_unidade=("tipo_unidade", "first"), id_grupo=("id_grupo", "first"),
            lla=("lla", "first"), subtipo_lla=("subtipo_lla", "first"), papel=("papel", "first"),
            particao=("particao", "first"), n_celulas_medidas=("id_celula", "size"),
            **{f"{c}_media": (c, "mean") for c in CEL},
            fracao_celulas_grandes=("_grande", "mean"), fracao_cromatina_homogenea=("_homog", "mean"))
uni["variacao_tamanho_celulas"] = g.diametro_px.std() / g.diametro_px.mean()
uni = uni.reset_index()

# campos do Taleqani sem nenhuma célula recortada também entram (só com os padrões do campo)
cmp = pd.read_csv(D / "originais/taleqani_campos.csv").rename(columns={"field_id": "id_unidade"})
vazios = cmp[~cmp.id_unidade.isin(uni.id_unidade)]
uni = pd.concat([uni, pd.DataFrame({
    "id_unidade": vazios.id_unidade, "centro": "taleqani", "tipo_unidade": "campo", "id_grupo": vazios.group,
    "lla": vazios.label.astype(bool), "subtipo_lla": vazios.subtype.map({"early_pre_b": "pre_b_precoce", "pre_b": "pre_b", "pro_b": "pro_b"}),
    "papel": np.where(vazios.partition == "dev", "treino", "teste_interno"),
    "particao": np.where(vazios.partition == "dev", "treino", "teste"), "n_celulas_medidas": 0})], ignore_index=True)
uni = uni.merge(campo, on="id_unidade", how="left")

# resposta do modelo em produção (só unidades de teste)
pu = prod.groupby("id_unidade").agg(prob_lla_media_producao=("prob_lla", "mean"), limiar_unidade=("limiar_unidade", "first"),
                                    fracao_celulas_sinalizadas=("sinalizada_lla", "mean"))
uni = uni.merge(pu, on="id_unidade", how="left")
uni["sinalizada_producao"] = (uni.prob_lla_media_producao >= uni.limiar_unidade).where(uni.prob_lla_media_producao.notna())
uni = uni.round(4)
for c in ("n_celulas_medidas", "leucocitos_no_campo", "largura_imagem_px", "altura_imagem_px"):
    uni[c] = uni[c].astype("Int64")
uni.to_csv(D / "07_base_padroes_paciente_campo.csv", index=False, encoding="utf-8-sig")
uni.to_csv(OUT / "03_planilhas_excel/07_base_padroes_paciente_campo.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")
print("07:", uni.shape, uni.groupby("centro").size().to_dict())

catalogo = pd.DataFrame(CATALOGO, columns=["padrao", "grupo", "nivel", "o_que_o_hematologista_avalia", "esperado_na_lla",
                                            "como_foi_medido", "cuidado"])
catalogo["coluna_na_base_07"] = np.where(catalogo.nivel == "célula", catalogo.padrao + "_media", catalogo.padrao)
NAO = [  # critérios clássicos que não puderam ser medidos
    ("razao_nucleo_citoplasma", "Citoplasma", "célula", "Razão núcleo/citoplasma alta (pouco citoplasma) no blasto", "maior",
     "NÃO MEDIDO: o recorte das duas bases fica quase só no núcleo; um anel ao redor do núcleo foi testado e captou halo e fundo", "Falta dado"),
    ("basofilia_citoplasma", "Citoplasma", "célula", "Citoplasma azul-escuro (basofílico) e escasso", "mais basofílico", "NÃO MEDIDO (mesmo motivo)", "Falta dado"),
    ("vacuolos_citoplasma", "Citoplasma", "célula", "Vacúolos no citoplasma (comuns na LLA L3)", "variável", "NÃO MEDIDO", "Falta dado"),
    ("tamanho_em_micrometros", "Tamanho", "célula", "Tamanho real (o linfócito maduro tem ~7–10 µm)", "maior",
     "NÃO MEDIDO: as bases não informam a escala (µm por pixel)", "Falta dado"),
]
catalogo = pd.concat([catalogo, pd.DataFrame(NAO, columns=catalogo.columns[:7]).assign(coluna_na_base_07="")], ignore_index=True)
catalogo["como_foi_medido"] = catalogo.como_foi_medido.str.replace(
    "NÃO MEDIDO", "NÃO MEDIDO NAS IMAGENS (ver o atributo marcado por hematologista em 09)", regex=False)
# o mesmo critério, marcado por hematologistas (09_base_atributos_hematologista.csv: LeukemiaAttri e WBCAtt)
NA_09 = {"diametro_px": "tamanho_celula", "area_px": "tamanho_celula", "tamanho_em_micrometros": "tamanho_celula",
         "circularidade": "forma_nucleo", "solidez": "forma_nucleo", "reentrancias_contorno": "forma_nucleo",
         "profundidade_reentrancia": "forma_nucleo", "heterogeneidade_cromatina": "cromatina", "textura_fina_cromatina": "cromatina",
         "contraste_cromatina": "cromatina", "fracao_cromatina_escura": "cromatina", "areas_claras_nucleo": "nucleolo",
         "fracao_areas_claras": "nucleolo", "razao_nucleo_citoplasma": "citoplasma, relacao_nucleo_citoplasma",
         "basofilia_citoplasma": "basofilia_citoplasma, cor_citoplasma", "vacuolos_citoplasma": "vacuolos"}
catalogo["atributo_na_base_09"] = catalogo.padrao.map(NA_09).fillna("")
catalogo.to_csv(D / "08_catalogo_de_padroes.csv", index=False, encoding="utf-8-sig")
catalogo.to_csv(OUT / "03_planilhas_excel/08_catalogo_de_padroes.csv", index=False, sep=";", encoding="utf-8-sig")
print("08:", catalogo.shape)
