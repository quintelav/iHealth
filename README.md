# iHealth FAP

### 🎤 [Visualizar apresentação do Pitch — iHealth](https://quintelav.github.io/iHealth/#/ihealth)

Projeto de pesquisa sobre triagem de leucemia linfoblástica aguda (LLA) por imagens de esfregaços de sangue. O modelo estima a probabilidade de cada célula ser um linfoblasto e agrega os resultados por paciente ou campo para priorizar a revisão de um hematologista. O sistema é apoio à triagem; não fornece diagnóstico.

## Estrutura

- `01_documentacao/`: documentação, pergunta de pesquisa e dicionário.
- `02_dados/`: bases CSV locais usadas pelas análises. Os dados não são versionados neste repositório.
- `03_planilhas_excel/`: cópias locais em formato conveniente para Excel; não versionadas.
- `04_notebooks/`: notebooks e scripts de análise.
- `outputs/`: saídas consolidadas por entrega, relatório, tabela, figura e planilha.
- `_scripts_de_geracao/`: scripts e fontes de documentação do pacote.
- `requirements.txt`: dependências Python dos notebooks.

## Começar

1. Obtenha as bases de dados autorizadas para uso e coloque os arquivos necessários em `02_dados/`.
2. Crie um ambiente Python e instale as dependências:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

3. Abra esta pasta no VS Code, selecione o kernel do ambiente `.venv` e execute o notebook necessário em `04_notebooks/`.
4. Os resultados exportados devem ser gravados em `outputs/`, seguindo a pasta da respectiva entrega.

O roteiro geral e a planilha central estão documentados em `01_documentacao/` e `outputs/planilhas/`. A planilha central e os anexos detalhados por célula podem conter dados derivados das bases; eles permanecem locais e são ignorados pelo Git por padrão. Confira as licenças antes de compartilhar qualquer base ou saída detalhada.

## Entregas e estado

As saídas disponíveis estão catalogadas em `outputs/README.md`. O notebook de ranking B28 está incluído como rascunho, mas a aba 12 da planilha local ainda precisa ser revisada e preenchida. O painel B29 da Sprint 4 e seus arquivos de apoio estão organizados em `outputs/B29/`; confira os cálculos no Power BI antes de interpretar os indicadores.

## Reprodutibilidade e limitações

As análises usam bases públicas anonimizadas de diferentes centros. O pacote não contém imagens originais nem pesos do modelo. A base Taleqani não informa pacientes reais e usa pseudo-pacientes; rótulos podem ser herdados do campo, e pixels, cor e resolução variam entre laboratórios. As conclusões são associativas e não demonstram causalidade nem substituem validação clínica.
