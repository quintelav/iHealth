# B27 — Revisão crítica dos resultados (B19–B25)

## Escopo da revisão

Esta síntese usa os materiais locais identificados para B19, B20, B21, B22, B23 e B24, além do relatório integrado da pergunta de pesquisa, da planilha central e da seção 5.1 do CRISP-DM. O arquivo B21 foi localizado depois da primeira versão desta revisão. O B28 também tem um notebook de rascunho, que precisa de correção antes de ser tratado como ranking final. O arquivo B25 continua não identificado. O conteúdo dos cartões no Trello não foi verificado.

### Atualização da revisão dos arquivos B21 e B28

- **B21:** o notebook disponível calcula a porcentagem de linfoblastos *entre as células com uma determinada marca*. Esse denominador não corresponde à porcentagem de linfoblastos que apresentam a marca. Por exemplo, 29,6% para cromatina aberta significa que, entre as células marcadas como abertas, essa fração é de linfoblastos. Não deve ser lido como “29,6% dos linfoblastos têm cromatina aberta”. O notebook deve ser interpretado com essa ressalva e os percentuais do resumo anterior precisam ser reconciliados antes de afirmar confirmação quantitativa.
- **B28:** o notebook de ranking está disponível, mas a tabela intermediária registrada tem `NaN` nas colunas de confirmação e diferenças entre centros. A regra também classifica características automáticas de contorno como padrão da doença apesar de o resultado do B19 não confirmar essa direção. Na planilha central local, a aba 12 continua preenchida apenas com o exemplo de diâmetro. Portanto, o B28 ainda não é uma entrega validada.
- **B29:** não foi localizado um painel separado. A aba “Início” da planilha central é um roteiro, não o painel de indicadores solicitado.

## A análise respondeu à pergunta do projeto?

**Parcialmente, com boa evidência de associação e capacidade preditiva nos conjuntos estudados, mas sem demonstrar causalidade nem garantir generalização clínica.** A pergunta — quais padrões de imagens se associam à LLA — recebe uma resposta mais clara para tamanho, cromatina e homogeneidade da população celular. A distinção entre padrão da doença e padrão da foto continua sendo um ponto central.

### Padrões e expectativa do hematologista

Na tabela B19, 9 de 30 padrões foram marcados como compatíveis com a direção esperada nos dois centros, 4 como rejeitados e 17 como inconclusivos/controles. Essa classificação compara a direção das médias; não é um teste de significância estatística.

- **Mais consistentes:** diâmetro e área maiores; menor heterogeneidade, textura fina e contraste da cromatina; maior fração de células grandes e de cromatina homogênea; menor variação de tamanho entre células.
- **Sinal fraco:** áreas claras no núcleo, usadas como aproximação de nucléolos. A direção é compatível nos dois centros, mas a medida é grosseira e pouco discriminativa.
- **Contorno automático não confirmado:** circularidade, solidez, reentrâncias e profundidade das reentrâncias não seguem a direção esperada. Isso aponta para limites da segmentação/medida; não invalida o critério morfológico avaliado pelo especialista.
- **Coerência biológica parcial:** tamanho, cromatina mais homogênea e população mais uniforme são compatíveis com a expectativa do hematologista. A forma irregular do núcleo, forte nos atributos anotados por especialistas no material integrado, não foi capturada de modo confiável pelas métricas automáticas de contorno.

B20 reforça as tendências de tamanho, cromatina e variação de tamanho por faixas, mas essas proporções são exploratórias: não trazem intervalos de confiança nem testes de tendência. O notebook B20 também usa 3.242 campos na tabela de subtipos, enquanto B19 compara 2.921 campos do Taleqani com medidas disponíveis. Os denominadores diferem e precisam ser explicitados ao comparar percentuais.

## O que os resultados do modelo acrescentam

- **B24, C-NMC por paciente:** nos 43 pacientes, VP=19, FN=4, VN=19 e FP=1. Sensibilidade = **82,6% (19/23)** e especificidade = **95% (19/20)**. Os valores conferem com a seção 5.1 do CRISP-DM. Nos 28 pacientes novos, a sensibilidade cai para **69,2% (9/13)** e a especificidade é **93,3% (14/15)**. Os falsos negativos são os pacientes 58, 60, 61 e 63; H28 é o falso positivo.
- **Taleqani:** o relatório integrado apresenta sensibilidade de 92,7% e especificidade de 100% por campo, mas a especificidade se baseia em apenas **três pseudo-pacientes benignos**. Esse resultado não oferece a mesma segurança que uma validação em pacientes independentes.
- **Centro externo (ALL-IDB1):** a sensibilidade reportada é 0% com o limiar padrão e 87% após calibração com controles normais. Isso mostra que o desempenho depende da calibração para o laboratório e o conjunto avaliados.
- **B22, árvore de decisão:** AUC em torno de 0,91 para modelos com e sem controles, mas o conjunto chamado “biológico” ainda inclui brilho/RGB e `n_celulas_medidas`. Esta última variável é explicitamente desaconselhada como padrão da imagem no material da pergunta. Portanto, o resultado não isola o valor dos padrões biológicos e não deve ser comparado diretamente à IA de produção.
- **B23, transferência entre centros:** o notebook registra AUCs de 0,70 e 0,84 para tamanho; cromatina (0,54 e 0,48) e cor (0,45 e 0,45) são fracas em pelo menos uma direção. O código usa todas as unidades do centro fonte para treinamento e ajusta imputação/padronização com a distribuição completa do centro destino. Isso caracteriza uma exploração com adaptação transdutiva, não uma validação independente sem adaptação ao centro de teste.

## Limitações que precisam acompanhar a conclusão

1. **Amostra pequena por paciente:** o teste C-NMC tem 43 pacientes, incluindo 23 com LLA e 20 sem LLA. Na análise de 28 pacientes novos, quatro dos 13 pacientes com LLA não foram sinalizados. As estimativas podem variar em novas amostras.
2. **Pseudo-pacientes no Taleqani:** a base não identifica pacientes verdadeiros; grupos aproximados por cor não garantem independência clínica. Muitos campos podem vir de poucas pessoas ou sessões de aquisição.
3. **Rótulo herdado do campo:** no Taleqani, a classificação do campo não garante que cada leucócito recortado seja um blasto. Um campo com LLA pode conter células normais; campos/células não devem ser interpretados como pacientes independentes.
4. **Pixels não são tamanho físico:** sem escala confiável em micrômetros por pixel, área e diâmetro só são comparáveis dentro do mesmo centro e configuração de imagem.
5. **Cor, fundo e resolução podem ser atalhos:** cor e brilho variam entre laboratórios; no Taleqani, 39 campos benignos e 7 campos pró-B têm fotos de 2560×1920, enquanto os demais campos citados usam 1024×768. Parte da separação pode refletir aquisição, subtipo ou composição da base, não somente morfologia.
6. **Mensuração automática imperfeita:** solidez, circularidade e reentrâncias dependem do recorte e da segmentação. Áreas claras são apenas uma aproximação dos nucléolos; vários atributos citoplasmáticos não estão medidos nas imagens.
7. **Comparabilidade entre entregas:** B20 usa todos os campos por subtipo; B19 usa unidades com medidas disponíveis. B22 mistura centros e inclui variáveis que não são padrões biológicos puros. B23 usa estatísticas do centro de teste para padronizar. Além disso, os números de transferência do notebook B23 diferem dos números publicados no relatório integrado: para tamanho, o relatório informa 0,64/0,79; para cromatina, 0,53/0,71; e para cor, 0,50/0,53 (as direções estão apresentadas em ordem oposta). É preciso reconciliar versões, filtragem e protocolo antes de fixar um ranking de transferibilidade. Os resultados não têm o mesmo desenho nem devem ser reunidos como se fossem uma única validação.
8. **Ausência de inferência causal:** os dados são observacionais. As associações não mostram que tamanho, cromatina, cor ou outro padrão cause LLA. Também não provam que o modelo use um padrão específico como mecanismo causal.
9. **Entregas B21 e B25 não identificadas:** sem os arquivos ou a descrição confirmada desses cartões, não é possível garantir que todos os resultados planejados para B19–B25 foram revisados.

## Conclusão do grupo — texto para compartilhar

> Os resultados sugerem que tamanho celular maior, cromatina mais homogênea e menor variação entre células são os padrões mais consistentes com a LLA nos dados avaliados. As medidas automáticas de contorno não confirmaram bem a expectativa do hematologista, e cor, resolução e iluminação podem funcionar como atalhos do laboratório. O modelo em produção teve sensibilidade de 82,6% e especificidade de 95% nos 43 pacientes C-NMC, mas a sensibilidade caiu para 69,2% nos 28 pacientes novos, com quatro casos de LLA não sinalizados. No Taleqani, a avaliação é limitada por pseudo-pacientes e rótulos atribuídos ao campo. Assim, a análise responde à pergunta como evidência de associação e previsão nos conjuntos estudados, mas não permite afirmar causalidade nem garantir desempenho em outros hospitais. São necessários mais pacientes independentes, validação externa e padronização/calibração da aquisição.

## Próximas ações para fechar o cartão

- Localizar ou confirmar o conteúdo e os anexos de B21 e B25.
- Apresentar sempre o `n` por paciente/campo e separar resultados por centro.
- Refazer B23 com partição independente e uma estratégia de padronização que não use o conjunto de teste para estimar parâmetros, ou declarar formalmente a adaptação transdutiva.
- Reavaliar B22 sem `n_celulas_medidas` e separar controles de cor dos padrões morfológicos.
- Validar os quatro falsos negativos do B24 e resultados do Taleqani em pacientes reais, se esses identificadores puderem ser obtidos.
