"""B25 — Analise erros."""
import pandas as pd

from apoio_analises import caminhos, csv, txt


def b25(book,out):
    # Compare apenas resultados com o mesmo tipo de limiar.
    audit=pd.read_excel(book,sheet_name="9. IA - por laboratório")
    a=audit[audit["Especificidade"].notna() & audit["Limiar"].eq("padrão (sem calibração)")].copy()
    a["N controles"]=a["N"]-a["Com LLA"]
    a["Taxa de falso positivo"]=1-a["Especificidade"]
    csv(out/"B25"/"especificidade_por_conjunto.csv",a[["Modelo","Centro","Conjunto","Nível","N","Com LLA","N controles","Especificidade","Taxa de falso positivo"]])
    attr=pd.read_excel(book,sheet_name="5. Atributos - células")
    p=attr[(attr["Base"]=="WBCAtt (Barcelona)") & (attr["Tipo de célula"]=="Linfócito") & attr["iHealth: sinalizou LLA"].isin(["Sim","Não"])].copy()
    if len(p)!=607:
        # A planilha pode descrever a base WBCAtt em outro idioma, mas o filtro usa a predição disponível.
        p=attr[attr["Base"].astype(str).str.contains("WBCAtt",case=False) & (attr["Tipo de célula"]=="Linfócito") & attr["iHealth: sinalizou LLA"].isin(["Sim","Não"])].copy()
    if len(p)!=607:
        raise ValueError(f"Esperados 607 linfócitos PBC com predição; encontrados {len(p)}. Revisar filtro.")
    # Cada atributo tem seu próprio denominador. Não some categorias de atributos distintos.
    records=[]
    for c in ["Forma do núcleo","Relação núcleo/citoplasma","Cor do citoplasma","Forma do núcleo (detalhe)"]:
        for value,d in p.groupby(c):
            n=len(d); false=int(d["iHealth: sinalizou LLA"].eq("Sim").sum())
            records.append({"atributo":c,"valor":value,"n":n,"alarmes_falsos":false,"taxa_alarme_falso":false/n})
    ar=pd.DataFrame(records);csv(out/"B25"/"alarmes_falsos_atributos.csv",ar)
    tab="\n".join(f"| {r.atributo} | {r.valor} | {r.alarmes_falsos}/{r.n} | {r.taxa_alarme_falso:.2%} |" for r in ar.itertuples())
    rows=[]
    for conjunto in ["MLL23 linfócitos","KU linfócitos","PBC linfócitos"]:
        for _,r in a[a.Conjunto.eq(conjunto)].iterrows():
            rows.append(f"| {r['Modelo']} | {conjunto} | {int(r['N controles'])} | {r['Especificidade']:.2%} | {r['Taxa de falso positivo']:.2%} |")
    txt(out/"B25"/"README.md",f"""# B25 — IA em cada laboratório e alarmes falsos (revisão)
Fonte: abas 5 e 9 da planilha central. Conferência do relatório original no Drive.

| Modelo | Conjunto | n controles | Especificidade | Falso positivo |
|---|---|---:|---:|---:|
{chr(10).join(rows)}

Na produção, MLL23 e KU-Optofil têm especificidades diferentes para linfócitos normais (69,07% e 93,73%). São conjuntos de 3.000 linfócitos cada. Diferenças de captura, microscópio, corante e composição podem explicar o resultado; estes dados não identificam uma causa única. Não misturar linfócitos normais, reativos e outros blastos. O candidato v6_s melhora ou empata a especificidade nos subconjuntos comparáveis da aba 9, mas não necessariamente sensibilidade ou desempenho por paciente.

## Alarmes falsos em 607 linfócitos do PBC (produção)

| Atributo | Categoria | Alarmes/n | Taxa |
|---|---|---:|---:|
{tab}

O relatório original acerta a maior taxa para núcleo irregular e relação N/C alta. Corrige-se a cor: a variável disponível é **cor do citoplasma**, não do núcleo. Os resultados do PBC não podem ser generalizados automaticamente para MLL23 ou KU. O painel é auxiliar à pesquisa de triagem, não evidência de validação clínica.
""")


if __name__ == "__main__":
    book, out = caminhos()
    b25(book, out)
