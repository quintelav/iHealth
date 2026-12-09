from pathlib import Path
import json
import uuid

def markdown_cell(source):
    return {"cell_type": "markdown", "metadata": {}, "source": source.splitlines(keepends=True)}

def code_cell(source):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": source.splitlines(keepends=True)}

cells = [
    markdown_cell("""# Detecção exploratória de recortes suspeitos no Taleqani

## Objetivo

Investigar se a base de características contém recortes com área ou forma muito incomum, potencialmente compatíveis com fragmentos ou hemácias. O notebook descreve a regra, contabiliza os casos sinalizados e compara estatísticas antes e depois de removê-los.

> **Limite da análise:** `area_px` e `solidez` são indicadores indiretos. Um recorte marcado é apenas suspeito; não podemos afirmar que seja hemácia ou fragmento sem inspeção da imagem e validação especializada.

Execute as células na ordem. A base esperada é `02_dados/06_base_caracteristicas_celula.csv`; o notebook também procura a cópia em `03_planilhas_excel`."""),
    markdown_cell("""## 1. Preparar bibliotecas e localizar os dados

Usamos `pandas` para organizar e resumir a tabela, e `matplotlib`/`seaborn` para visualizar distribuições. Se faltar alguma biblioteca, a célula tenta instalá-la no ambiente ativo do notebook."""),
    code_cell("""from pathlib import Path
import subprocess
import sys
import importlib.util

pacotes = {"pandas": "pandas", "matplotlib": "matplotlib", "seaborn": "seaborn"}
faltantes = [pacote for modulo, pacote in pacotes.items() if importlib.util.find_spec(modulo) is None]
if faltantes:
    print("Instalando no kernel:", ", ".join(faltantes))
    subprocess.check_call([sys.executable, "-m", "pip", "install", *faltantes])

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

nome_base = "06_base_caracteristicas_celula.csv"
POSSIVEIS_BASES = []
for pasta in [Path.cwd(), *Path.cwd().parents]:
    POSSIVEIS_BASES.extend([
        pasta / "02_dados" / nome_base,
        pasta / "03_planilhas_excel" / nome_base,
        pasta / "iHealth_FAP" / "02_dados" / nome_base,
        pasta / "iHealth_FAP" / "03_planilhas_excel" / nome_base,
    ])
    POSSIVEIS_BASES.extend(pasta.glob(f"*/iHealth_FAP/02_dados/{nome_base}"))
    POSSIVEIS_BASES.extend(pasta.glob(f"*/iHealth_FAP/03_planilhas_excel/{nome_base}"))
arquivo_base = next((p.resolve() for p in POSSIVEIS_BASES if p.exists()), None)
if arquivo_base is None:
    raise FileNotFoundError("Não encontrei 06_base_caracteristicas_celula.csv. Abra o notebook na pasta 04_notebooks ou ajuste POSSIVEIS_BASES.")

try:
    dados = pd.read_csv(arquivo_base)
except UnicodeDecodeError:
    dados = pd.read_csv(arquivo_base, encoding="latin-1")

print(f"Base: {arquivo_base}")
print(f"Dimensões: {dados.shape[0]:,} linhas × {dados.shape[1]} colunas")
print("Bibliotecas:", "pandas", pd.__version__, "| seaborn", sns.__version__)"""),
    markdown_cell("""## 2. Conferir as variáveis e a qualidade básica

Antes de definir uma regra, verificamos se as colunas existem, quantos valores estão ausentes e se há valores impossíveis para os indicadores. A solidez costuma variar de 0 a 1; valores fora dessa faixa precisam ser investigados."""),
    code_cell("""COLUNAS = ["area_px", "solidez"]
ausentes = [col for col in COLUNAS if col not in dados.columns]
if ausentes:
    raise KeyError(f"Colunas necessárias não encontradas: {ausentes}")

for col in COLUNAS:
    dados[col] = pd.to_numeric(dados[col], errors="coerce")

print("Valores ausentes:")
display(dados[COLUNAS].isna().sum().rename("ausentes").to_frame())
print("Resumo descritivo:")
display(dados[COLUNAS].describe(percentiles=[.01, .05, .10, .25, .50, .75, .90, .95, .99]).T)
print("Área <= 0:", int((dados["area_px"] <= 0).sum()))
print("Solidez fora de [0, 1]:", int((~dados["solidez"].between(0, 1) & dados["solidez"].notna()).sum()))"""),
    markdown_cell("""## 3. Visualizar as distribuições

Os histogramas mostram a forma geral das distribuições e o gráfico de dispersão ajuda a ver se áreas pequenas também aparecem associadas a solidez baixa. A escala logarítmica da área facilita visualizar valores muito pequenos junto de áreas maiores."""),
    code_cell("""sns.set_theme(style="whitegrid")
fig, eixos = plt.subplots(1, 2, figsize=(14, 5))
sns.histplot(data=dados, x="area_px", bins=50, ax=eixos[0])
eixos[0].set_xscale("log")
eixos[0].set_title("Distribuição da área (escala log)")
eixos[0].set_xlabel("Área (px²)")
sns.histplot(data=dados, x="solidez", bins=40, ax=eixos[1])
eixos[1].set_title("Distribuição da solidez")
eixos[1].set_xlabel("Solidez")
plt.tight_layout()
plt.show()

plt.figure(figsize=(8, 6))
sns.scatterplot(data=dados, x="area_px", y="solidez", alpha=.35, s=18)
plt.xscale("log")
plt.title("Área e solidez por recorte")
plt.xlabel("Área (px², escala log)")
plt.ylabel("Solidez")
plt.tight_layout()
plt.show()"""),
    markdown_cell("""## 4. Regra exploratória para sinalizar suspeitos

Aplicamos o limite inferior de Tukey separadamente a cada variável: `Q1 − 1,5 × IQR`, em que `IQR = Q3 − Q1`. Um recorte é marcado se tiver área abaixo desse limite **ou** solidez abaixo do respectivo limite. Consideramos apenas a cauda inferior, pois a hipótese é procurar recortes pequenos ou com contorno incomum.

Essa regra é um critério estatístico inicial, não um limiar biológico validado. Ela não identifica a causa do formato, e pode sinalizar células legítimas. Revisaremos os resultados e, idealmente, imagens dos casos antes de excluir qualquer registro."""),
    code_cell("""def limite_inferior_tukey(serie):
    valores = serie.dropna()
    q1, q3 = valores.quantile([0.25, 0.75])
    iqr = q3 - q1
    return q1 - 1.5 * iqr

limite_area = limite_inferior_tukey(dados["area_px"])
limite_solidez = limite_inferior_tukey(dados["solidez"])
dados["suspeito_area"] = dados["area_px"] < limite_area
dados["suspeito_solidez"] = dados["solidez"] < limite_solidez
dados["recorte_suspeito"] = dados["suspeito_area"] | dados["suspeito_solidez"]

print(f"Limite inferior de área: {limite_area:.4g} px²")
print(f"Limite inferior de solidez: {limite_solidez:.4g}")
print("Sinalizados por área:", int(dados["suspeito_area"].sum()))
print("Sinalizados por solidez:", int(dados["suspeito_solidez"].sum()))
print("Sinalizados por ambos:", int((dados["suspeito_area"] & dados["suspeito_solidez"]).sum()))
print("Sinalizados pela união:", int(dados["recorte_suspeito"].sum()), f"({dados['recorte_suspeito'].mean():.2%})")"""),
    markdown_cell("""## 5. Ver onde os recortes sinalizados se concentram

Comparamos as contagens por classe e, quando disponíveis, por centro e unidade. Isso permite perceber se a regra está concentrando suspeitos em um grupo, laboratório ou paciente. A coluna `id_unidade` identifica a unidade amostral e exige cuidado: muitas células da mesma unidade não são observações independentes."""),
    code_cell("""colunas_contexto = [c for c in ["tipo_celula", "lla", "centro", "tipo_unidade"] if c in dados.columns]
if colunas_contexto:
    resumo_contexto = (dados.groupby(colunas_contexto, dropna=False)
        .agg(total=("recorte_suspeito", "size"), suspeitos=("recorte_suspeito", "sum"))
        .assign(percentual=lambda t: 100 * t["suspeitos"] / t["total"])
        .reset_index())
    display(resumo_contexto.sort_values("percentual", ascending=False))

if "id_unidade" in dados.columns:
    por_unidade = (dados.groupby("id_unidade", dropna=False)
        .agg(total=("recorte_suspeito", "size"), suspeitos=("recorte_suspeito", "sum"))
        .assign(percentual=lambda t: 100 * t["suspeitos"] / t["total"])
        .sort_values("percentual", ascending=False))
    print("Unidades com maior percentual sinalizado (até 10):")
    display(por_unidade.head(10))"""),
    markdown_cell("""## 6. Comparar estatísticas com e sem suspeitos

Para quantificar o possível efeito, comparamos os indicadores celulares disponíveis por `tipo_celula` usando todos os recortes e depois apenas os não sinalizados. A diferença é descritiva: sem validação visual, não prova que os recortes removidos eram artefatos. O tamanho amostral é mostrado para cada grupo."""),
    code_cell("""METRICAS = [c for c in ["area_px", "diametro_px", "circularidade", "alongamento", "solidez",
    "reentrancias_contorno", "profundidade_reentrancia", "heterogeneidade_cromatina",
    "textura_fina_cromatina", "contraste_cromatina", "entropia_cromatina",
    "fracao_cromatina_escura", "fracao_areas_claras", "brilho_medio"] if c in dados.columns]
GRUPO = "tipo_celula" if "tipo_celula" in dados.columns else None

def resumir(frame, rotulo):
    agrupadores = [GRUPO] if GRUPO else []
    saida = frame.groupby(agrupadores, dropna=False)[METRICAS].agg(["count", "mean", "median", "std"])
    saida.columns = [f"{m}_{estat}" for m, estat in saida.columns]
    saida.insert(0, "conjunto", rotulo)
    return saida.reset_index()

comparacao = pd.concat([
    resumir(dados, "Todos os recortes"),
    resumir(dados.loc[~dados["recorte_suspeito"]], "Sem recortes sinalizados"),
], ignore_index=True)
display(comparacao)

# Diferenças absolutas das médias após a sinalização, para leitura rápida.
if GRUPO:
    antes = dados.groupby(GRUPO, dropna=False)[METRICAS].mean()
    depois = dados.loc[~dados["recorte_suspeito"]].groupby(GRUPO, dropna=False)[METRICAS].mean()
    diferencas = (depois - antes).rename_axis(GRUPO)
    print("Variação da média (sem suspeitos − todos):")
    display(diferencas)"""),
    markdown_cell("""## 7. Salvar a lista e os resumos

Geramos arquivos CSV para anexar ao entregável: registros sinalizados, comparação estatística e contagem geral. Os arquivos são gravados ao lado do notebook; o original não é alterado."""),
    code_cell("""PASTA_SAIDA = arquivo_base.parents[1] / "outputs" / "recortes_suspeitos_taleqani"
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
colunas_id = [c for c in ["centro", "id_celula", "id_unidade", "tipo_unidade", "tipo_celula", "subtipo_lla", "lla", "area_px", "solidez", "suspeito_area", "suspeito_solidez"] if c in dados.columns]
dados.loc[dados["recorte_suspeito"], colunas_id].to_csv(PASTA_SAIDA / "recortes_suspeitos_taleqani.csv", index=False)
comparacao.to_csv(PASTA_SAIDA / "comparacao_recortes_suspeitos_taleqani.csv", index=False)
pd.DataFrame({"regra": ["Tukey inferior: área OU solidez"], "limite_area_px2": [limite_area],
    "limite_solidez": [limite_solidez], "total_recortes": [len(dados)],
    "total_sinalizados": [int(dados["recorte_suspeito"].sum())],
    "percentual_sinalizado": [100 * dados["recorte_suspeito"].mean()]}).to_csv(
        PASTA_SAIDA / "contagem_recortes_suspeitos_taleqani.csv", index=False)
print("Arquivos salvos em:", PASTA_SAIDA.resolve())"""),
    markdown_cell("""## Interpretação e próximos cuidados

Leia a contagem e as diferenças de médias junto com os gráficos. Se os valores de `area_px` e `solidez` estiverem concentrados nos extremos, isso justifica revisar os casos marcados, mas não comprova que sejam hemácias ou fragmentos. Antes de excluir recortes de uma análise final, faça inspeção visual dos exemplos, verifique se há duplicatas ou problemas de segmentação e avalie a sensibilidade a outros limites. Como várias células podem vir da mesma unidade/paciente, comparações inferenciais devem respeitar esse agrupamento."""),
]

destino = Path(__file__).with_suffix(".ipynb")
nb = {"cells": cells, "metadata": {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.x"}},
    "nbformat": 4, "nbformat_minor": 5}
for cell in nb["cells"]:
    cell["id"] = uuid.uuid4().hex[:8]
destino.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(destino)
