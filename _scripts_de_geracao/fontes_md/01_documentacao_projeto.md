# Documentação do projeto — iHealth no FAP

## 1. O que é o iHealth
O iHealth é um projeto de **triagem de leucemia linfoblástica aguda (LLA)** por imagem. O laboratório fotografa o
esfregaço de sangue no microscópio, e um modelo de inteligência artificial estima:
- para cada célula, a probabilidade de ela ser um **linfoblasto de LLA** em vez de um linfócito normal;
- para o **paciente** (ou para cada campo de esfregaço), a média dessas probabilidades;
- se o caso deve ser **sinalizado** para revisão de um hematologista.

O produto está em **fase de pesquisa** (versão congelada `mvp-1.0`). Não tem validação clínica nem registro na ANVISA e
não substitui o diagnóstico médico.

## 2. O que este pacote contém e o que fica de fora
| Contém | Não contém |
| :--- | :--- |
| O catálogo das 43.619 células usadas pelo modelo (laboratório, paciente ou campo, tipo de célula, rótulo, partição) | As imagens em si (vários GB, cada base com sua licença) |
| As respostas do modelo em produção e de 2 candidatos para cada célula de teste (probabilidade, decisão, alerta de "fora do domínio") | O código do modelo e os pesos da rede neural |
| O histórico de treino e as métricas de cada versão (v1.1 a v6) | **Dados de pacientes ou usuários do iHealth.** Não há nenhum. |
| O desempenho do modelo em **7 laboratórios de 6 países** | Idade, sexo, hemograma ou qualquer dado clínico (as bases não informam) |
| **Uma base centralizada** (`00_base_unica.csv`) com tudo isso junto, uma linha por célula | |
| **Padrões extraídos das imagens** (`06`): tamanho, contorno, cromatina, nucléolos (aproximação) e cor de 28.959 células, extraídos pela equipe | |
| **Padrões por paciente e por campo de esfregaço** (`07`): o esfregaço inteiro (% de células grandes, população monótona, leucócitos no campo) e controles da foto | |
| **Catálogo de padrões** (`08`): o que o hematologista avalia e o que se espera na LLA para cada padrão | |
| **Atributos marcados por hematologistas** (`09`): cromatina, forma do núcleo, nucléolo, citoplasma e vacúolos de 20.414 células de duas bases públicas (LeukemiaAttri, WBCAtt) | |
| Arquivos originais (manifest do iHealth, campos do Taleqani, rótulos do C-NMC) para exercícios | |

Todos os dados vêm de **bases científicas públicas e anonimizadas**. Não há nome, CPF, data de nascimento nem
qualquer informação que identifique uma pessoa.

## 3. Como os dados foram gerados
```
7 bases públicas de imagens de células do sangue
   │  cada célula recortada sobre fundo preto (C-NMC já vem assim; Taleqani: recorte automático dos campos)
   ▼
01_catalogo_celulas.csv ── split por PACIENTE (C-NMC) ou PSEUDO-PACIENTE (Taleqani)
   │
   ├─ treino (5 folds) ──► rede neural aprende (Kaggle, GPU) ─► 03_historico_treino.csv
   │                       limiares escolhidos nas predições fora da amostra (sensibilidade ≥ 90%)
   ├─ teste interno ─────► pacientes/campos novos dos mesmos centros ─┐
   └─ teste externo ─────► 5 laboratórios que o modelo nunca viu ─────┴─► 02_predicoes_teste.csv
                                                                          04_metricas_por_versao.csv
                                                                          05_auditoria_por_laboratorio.csv
imagens ──► padrões de cada célula (tamanho, contorno, cromatina, cor) ─► 06_base_caracteristicas_celula.csv
        └─► padrões do esfregaço por paciente/campo + controles da foto ─► 07_base_padroes_paciente_campo.csv
critérios do hematologista ──► o que se espera na LLA ──────────────────► 08_catalogo_de_padroes.csv
LeukemiaAttri + WBCAtt (atributos marcados por especialistas) ─────────► 09_base_atributos_hematologista.csv
```

**Por que o split é por paciente e não por célula?** As células de um mesmo paciente se parecem muito entre si.
Se umas fossem para o treino e outras para o teste, o modelo "reconheceria" o paciente e pareceria melhor do que é.
No Taleqani, que não informa o paciente, a equipe agrupou campos parecidos na cor em **pseudo-pacientes**.

**Por que a decisão é por paciente?** Uma célula isolada engana; o hematologista olha dezenas. O modelo também:
o paciente é sinalizado se a **média** das probabilidades das suas células passar do limiar.

## 4. Os três modelos nos dados de predição
| `modelo` | O que é | Situação |
| :--- | :--- | :--- |
| `producao` | `v5_ft`: DinoBloom-S (rede pré-treinada em imagens de hematologia) ajustada com C-NMC + Taleqani, média de 5 folds | Congelado como `mvp-1.0`, servido pela API |
| `candidato_v6_s` | O mesmo modelo treinado por mais épocas | Testado e não adotado |
| `candidato_v6_b` | DinoBloom-B, um modelo maior (≈ 4× mais lento) | Testado e não adotado |

Os três responderam às **mesmas 23.257 células de teste**, então podem ser comparados lado a lado.

## 5. Ferramentas sugeridas
- **Python:** `pandas`, `matplotlib` ou `seaborn`, `scikit-learn`. O notebook `04_notebooks/01_primeiros_passos.ipynb` já carrega os dados.
- **Planilha (recomendado):** abra `outputs/planilhas/iHealth_planilha_central.xlsx`, a planilha oficial. A aba **Início** traz o roteiro em 7 etapas; as abas 1 a 12 seguem a ordem da pergunta de pesquisa, com valores em português, filtros, resumos com fórmulas CONT.SES e MÉDIASES, uma aba de entrega (ranking) e o dicionário. O detalhe por célula fica em `anexos_por_celula/`.
- **Planilha (dados crus):** use os arquivos de `03_planilhas_excel/` (separador `;` e vírgula decimal).
- Funciona no Google Colab: envie a pasta `02_dados/` e ajuste o caminho no notebook.

```python
import pandas as pd
base = pd.read_csv("02_dados/00_base_unica.csv", low_memory=False)          # tudo numa tabela
uni = pd.read_csv("02_dados/07_base_padroes_paciente_campo.csv")                 # base da pergunta
catalogo = pd.read_csv("02_dados/08_catalogo_de_padroes.csv")                   # o que cada padrão significa
```

## 6. Sugestões de projetos para os grupos

**Pergunta de pesquisa principal:** quais são os padrões extraídos das imagens dos esfregaços de sangue no microscópio que podem determinar a LLA? Ela está em `04_pergunta_fatores_associados.md`. Os projetos abaixo complementam essa pergunta.
| # | Projeto | Fase do CRISP-DM | Arquivos | Nível |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Perfil dos laboratórios:** quantas células, pacientes e tipos de célula cada centro tem; o que cada um mede | Dados | 01 | Básico |
| 2 | **Células por paciente:** como o número de células varia entre pacientes e o que isso faz com as médias | Dados / Preparação | 01, 06 | Básico |
| 3 | **Painel de desempenho:** sensibilidade, especificidade e matriz de confusão por centro, por célula e por paciente | Avaliação | 02 | Básico/Intermediário |
| 4 | **Escolha do limiar:** simular limiares, montar a curva ROC e discutir o custo dos erros | Avaliação / Negócio | 02 | Intermediário |
| 5 | **Análise de erros:** quais pacientes com LLA o modelo não sinaliza? As células deles são diferentes? | Avaliação | 02, 06 | Intermediário |
| 6 | **Um laboratório novo:** por que o modelo funciona no C-NMC e quase não sinaliza nada no ALL-IDB? Simule a calibração com poucos controles normais | Avaliação / Implantação | 02, 05 | Intermediário |
| 7 | **Evolução do modelo:** curvas de aprendizado e o que cada versão mudou | Modelagem | 03, 04 | Básico |
| 8 | **Produção × candidatos:** algum dos modelos da v6 deveria substituir a produção? Montar a recomendação com números | Avaliação | 02, 04 | Intermediário |
| 9 | **Modelo só com padrões:** prever LLA a partir dos padrões do esfregaço e comparar o AUC com o do modelo de imagem | Modelagem | 07 | Avançado |
| 10 | **Padrão da doença ou da foto?** Quais padrões separam LLA só dentro de um laboratório? Use os controles de aquisição (fundo, tamanho da foto) | Dados / Avaliação | 07, 08 | Avançado |
| 12 | **Esperado × observado:** para cada critério do hematologista, os dados confirmam o esperado? Montar o ranking | Dados | 07, 08 | Básico/Intermediário |
| 13 | **O olho do especialista:** quais atributos marcados por hematologistas reconhecem o linfoblasto? Quais explicam os alarmes falsos do modelo? | Dados / Avaliação | 09 | Básico/Intermediário |
| 11 | **Outras células:** o modelo sinaliza mieloblastos (LMA), linfócitos reativos e linfócitos neoplásicos? O que isso significa para o uso real? | Avaliação | 02, 05 | Intermediário |

Para trabalhos de modelagem com os padrões (projetos 9 e 10), use a coluna `particao`: treine com `treino` e
reporte só em `teste`. Assim o resultado fica comparável ao do modelo de imagem.

## 7. Qualidade dos dados, problemas conhecidos e impacto

A auditoria exploratória dos CSVs de `02_dados/` (2026-11-01) encontrou ausências estruturais e limitações de rótulo, cobertura e independência. A lista completa, com impacto e tratamento recomendado, está na seção **Problemas de qualidade conhecidos** do dicionário. A rotina reproduzível está em `04_notebooks/03_qualidade_dos_dados.ipynb`. Abra o notebook no VS Code e execute as células em ordem.

- **Medidas morfológicas ausentes por cobertura:** 14.660 de 43.619 células da base única (33,6%) não têm medidas de 06 porque somente C-NMC e Taleqani foram processados. Não impute; restrinja a análise aos centros cobertos.
- **Predições ausentes por desenho:** 20.362 células (46,7%) não têm respostas dos modelos porque pertencem ao treino. Avalie desempenho somente nas células de teste.
- **Rótulo desconhecido:** 814 blastos de KU-Optofil têm `lla` vazio. Não os classifique como negativos; exclua-os de métricas que exijam rótulo binário e informe o n.
- **Médias celulares ausentes em unidades:** 321 linhas de 07 não têm medidas celulares disponíveis. Além disso, 101 unidades C-NMC não têm controles de campo/foto (não aplicáveis ao formato) e 96 campos Taleqani de teste não têm escore médio de produção.
- **Predições em formato longo:** 02 tem três linhas por célula de teste (um por modelo). Conte células pela chave `id_celula` e modelo por `id_celula` + `modelo`.
- **Atributos de hematologistas:** 09 reúne duas fontes com critérios diferentes. Os 2.494 artefatos do LeukemiaAttri não têm atributos morfológicos; muitos campos são exclusivos de cada base. Compare apenas critérios e denominadores disponíveis por origem.
- **Unidade de análise:** conte pacientes/unidades, não células, quando a pergunta for “quantos casos”. Há grandes diferenças no número de células por unidade, o que dá pesos desiguais aos pacientes.
- **Independência limitada:** o Taleqani não informa pacientes; usa pseudo-pacientes agrupados por cor. Os resultados não equivalem a validação por paciente real.
- **Rótulo herdado do campo:** no Taleqani e ALL-IDB, a célula recebe o rótulo do campo; um campo com LLA pode conter células normais. Prefira análises por campo.
- **Escala e aquisição:** pixels, cor e brilho variam entre laboratórios. No Taleqani, resolução e brilho também variam com o subtipo. Analise dentro de centro, use controles de aquisição e investigue possíveis atalhos.
- **Composição dos grupos:** campos benignos do Taleqani contêm vários tipos de leucócitos; recortes podem incluir fragmentos e hemácias. A comparação não é exclusivamente entre linfoblastos e linfócitos.
- **Amostras e desbalanceamento:** C-NMC tem 43 pacientes de teste e Taleqani tem apenas 3 pseudo-pacientes benignos no teste. Informe `n` junto às porcentagens e use sensibilidade, especificidade e AUC além da acurácia.
- **Variável de amostragem:** pacientes com LLA têm mais células no C-NMC; não use `n_celulas_medidas` como padrão de doença.
- **Atributos e pacientes:** no LeukemiaAttri, linfoblastos vêm de 19 pacientes com LLA e o ID é inferido do nome do arquivo. Faça comparações dentro dos pacientes com LLA quando possível e declare essa limitação.
- **Células agrupadas por imagem:** no LeukemiaAttri, 10.116 células vêm de 2.368 imagens; 1.860 imagens têm mais de uma célula e uma imagem chega a 32. Células da mesma imagem/paciente não são independentes. Informe n de imagens e pacientes e agrupe por imagem/paciente ao estimar incerteza; o split por paciente documentado não cruza partições.
- **Contaminação de pré-treino:** imagens do LMU foram usadas sem rótulo no pré-treino do DinoBloom. Os números desse laboratório podem ser otimistas e não representam teste totalmente independente.

## 8. Licenças e citação das bases
Uso permitido neste pacote: **ensino e pesquisa, sem fins comerciais**.

| Base | Licença / acesso | Citação |
| :--- | :--- | :--- |
| C-NMC 2019 (ISBI) | Termos de uso da TCIA / Kaggle `andrewmvd/leukemia-classification` (pesquisa) | Gupta A, Gupta R. *ALL Challenge dataset of ISBI 2019*. The Cancer Imaging Archive (2019) |
| Taleqani | CC BY-NC 4.0 (Kaggle `mohammadamireshraghi/blood-cell-cancer-all-4class`) | Aria M et al. *Acute lymphoblastic leukemia (ALL) image dataset*. Kaggle (2021) |
| PBC (Barcelona) | CC BY 4.0 (Mendeley Data) | Acevedo A et al. *A dataset of microscopic peripheral blood cell images for development of automatic recognition systems*. Data in Brief 30, 105474 (2020) |
| LMU (AML Cytomorphology) | Termos da coleção na TCIA (Kaggle `walkersneps/aml-cytomorphology-lmu`) | Matek C et al. *Human-level recognition of blast cells in acute myeloid leukaemia with CNNs*. Nature Machine Intelligence (2019) |
| MLL23 | CC BY 4.0 (Zenodo 14277609) | Munich Leukemia Laboratory. Scientific Data (2025) |
| KU-Optofil PBC | Zenodo 17333317 (imagens: CC BY-NC-ND; uso só como teste) | Koç University Hospital. Scientific Data (2026) |
| ALL-IDB | Universidade de Milão (acesso mediante pedido; aqui só como teste) | Labati RD, Piuri V, Scotti F. *ALL-IDB: the acute lymphoblastic leukemia image database for image processing*. IEEE ICIP (2011) |
| LeukemiaAttri | Pasta pública dos autores no Google Drive; licença dos dados não declarada (uso só para ensino e pesquisa) | Rehman A et al. *A Large-scale Multi Domain Leukemia Dataset for the White Blood Cells Detection with Morphological Attributes for Explainability*. MICCAI (2024) |
| WBCAtt | MIT (github.com/apple2373/wbcatt) | Tsutsui S, Pang W, Wen B. *WBCAtt: A White Blood Cell Dataset Annotated with Detailed Morphological Attributes*. NeurIPS Datasets and Benchmarks (2023) |

Ao publicar um trabalho feito com este pacote, cite as bases usadas e o projeto iHealth.

## 9. Perguntas frequentes
**Posso ver as imagens?** Sim, pelas fontes públicas (Kaggle, TCIA, Zenodo). Mas o trabalho do FAP é com as tabelas: tudo o que é preciso já está nos CSVs.

**Como os padrões foram extraídos?** Com regras simples de processamento de imagem (área, contorno, variação do brilho, áreas claras, cor média), descritas em `08_catalogo_de_padroes.csv` e em `_scripts_de_geracao/medidas_celula.py`. Não é a avaliação de um hematologista.

**Os dados vão mudar?** Este pacote é uma fotografia de 2026-10-12. Novas versões do modelo podem gerar novos arquivos de predição.

**Encontrei um erro nos dados.** Ótimo: registre-o. Erros nos dados originais fazem parte do projeto (ver a seção de problemas conhecidos no dicionário de dados).
