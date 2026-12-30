"""Inventário dos CSVs locais, sem publicar linhas individuais."""
import argparse
from pathlib import Path

import pandas as pd

from apoio_analises import RAIZ, csv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, default=RAIZ / "02_dados")
    parser.add_argument("--saida", type=Path, default=RAIZ / "outputs")
    args = parser.parse_args()
    registros = []
    for arquivo in sorted(args.dados.glob("*.csv")):
        # A leitura em blocos limita o uso de memória nas bases por célula.
        linhas = ausentes = 0
        colunas = len(pd.read_csv(arquivo, sep=None, engine="python",
                                  encoding="utf-8-sig", nrows=0).columns)
        for bloco in pd.read_csv(arquivo, sep=None, engine="python",
                                 encoding="utf-8-sig", chunksize=5000):
            linhas += len(bloco)
            ausentes += int(bloco.isna().sum().sum())
        registros.append(dict(arquivo=arquivo.name, linhas=linhas,
                              colunas=colunas, valores_ausentes=ausentes))
    if not registros:
        parser.error("Nenhum CSV encontrado na pasta indicada.")
    resumo = pd.DataFrame(registros)
    print(resumo.to_string(index=False))
    csv(args.saida / "B09" / "mapeamento_bases.csv", resumo)


if __name__ == "__main__":
    main()
