from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.section import WD_SECTION
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "B27" / "Relatorio_recomendacoes_iHealth_stakeholders.docx"


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=90, start=95, bottom=90, end=95):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    margins = tc_pr.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = margins.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            margins.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_keep_with_next(paragraph):
    p_pr = paragraph._p.get_or_add_pPr()
    keep = OxmlElement("w:keepNext")
    p_pr.append(keep)


def set_font(run, size=11, bold=False, color=None, italic=False):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def add_link(paragraph, text, target):
    rel_id = paragraph.part.relate_to(
        target,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rel_id)
    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    r_pr.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.append(underline)
    run.append(r_pr)
    t = OxmlElement("w:t")
    t.text = text
    run.append(t)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_body(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.08
    p.paragraph_format.space_after = Pt(6)
    if bold_lead and text.startswith(bold_lead):
        r = p.add_run(bold_lead)
        set_font(r, bold=True)
        r = p.add_run(text[len(bold_lead):])
        set_font(r)
    else:
        r = p.add_run(text)
        set_font(r)
    return p


def add_bullet(doc, lead, rest):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Inches(0.28)
    p.paragraph_format.first_line_indent = Inches(-0.16)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(lead)
    set_font(r, bold=True)
    r = p.add_run(rest)
    set_font(r)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    set_keep_with_next(p)
    return p


def add_table(doc, headers, rows, widths=None, font_size=8.4):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    head = table.rows[0]
    set_repeat_table_header(head)
    for i, title in enumerate(headers):
        cell = head.cells[i]
        cell.text = ""
        shade(cell, "24476B")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(title)
        set_font(r, font_size, bold=True, color="FFFFFF")
    for row_idx, values in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(values):
            cell = cells[i]
            cell.text = ""
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            set_cell_margins(cell)
            if row_idx % 2:
                shade(cell, "F2F5F8")
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(str(value))
            set_font(r, font_size)
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def add_page_field(paragraph):
    run = paragraph.add_run()
    set_font(run, 9, color="555555")
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.addnext(fld)


def main():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.72)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.78)
    section.right_margin = Inches(0.78)

    styles = doc.styles
    for name in ["Normal", "Title", "Subtitle", "Heading 1", "Heading 2", "Heading 3", "List Bullet"]:
        styles[name].font.name = "Times New Roman"
        styles[name]._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    styles["Normal"].font.size = Pt(11)
    styles["Normal"].paragraph_format.space_after = Pt(6)
    styles["Normal"].paragraph_format.line_spacing = 1.08
    styles["Title"].font.size = Pt(19)
    styles["Title"].font.bold = True
    styles["Title"].font.color.rgb = RGBColor(31, 55, 78)
    styles["Title"].paragraph_format.space_after = Pt(4)
    for name, size in (("Heading 1", 15), ("Heading 2", 12.5), ("Heading 3", 11)):
        styles[name].font.size = Pt(size)
        styles[name].font.bold = True
        styles[name].font.color.rgb = RGBColor(31, 55, 78)
        styles[name].paragraph_format.space_before = Pt(9)
        styles[name].paragraph_format.space_after = Pt(4)

    title = doc.add_paragraph(style="Title")
    title.add_run("Recomendações para o iHealth")
    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(9)
    r = subtitle.add_run("Evidências sobre padrões morfológicos, atalhos de laboratório e desempenho da IA")
    set_font(r, 12, color="3C5368")
    meta = doc.add_paragraph()
    meta.paragraph_format.space_after = Pt(12)
    set_font(meta.add_run("Relatório para stakeholders e shareholders  |  9 de dezembro de 2026"), 9.5, color="555555")

    add_heading(doc, "Resumo executivo", 1)
    add_body(doc, "As evidências disponíveis apontam três sinais morfológicos prioritários para distinguir LLA nas bases estudadas: células maiores, cromatina mais fina e homogênea e menor variação de tamanho entre células. O diâmetro mantém discriminação na direção esperada nos dois centros (AUC 0,76 no C-NMC e 0,70 no Taleqani). A irregularidade nuclear é clinicamente relevante segundo atributos marcados por hematologistas, mas as medidas automáticas de contorno ainda não a representam bem.")
    add_body(doc, "O modelo de produção v5_ft alcançou sensibilidade de 82,6% e especificidade de 95,0% em 43 pacientes C-NMC. Nos 28 pacientes novos, a sensibilidade caiu para 69,2% (9/13), com quatro pacientes com LLA não sinalizados. Em centros externos, o desempenho depende de calibração: no ALL-IDB1 o limiar padrão não sinalizou nenhum dos 46 campos positivos, apesar de AUC 0,94; após calibração descrita no projeto, sensibilidade e especificidade foram 87% e 90%.")
    add_body(doc, "Recomendação: manter o v5_ft como ferramenta de triagem em avaliação, com revisão humana e validação local; orientar o aprendizado para morfologia, sobretudo tamanho, cromatina e forma nuclear; tratar cor, fundo, resolução e contagem de células como controles de aquisição e qualidade, não como evidência da doença. Antes de ampliar o uso, coletar dados prospectivos ligados a pacientes reais, escala em µm/pixel, metadados de aquisição, segmentação de célula completa e rótulos revisados por hematologistas.")

    add_heading(doc, "1. Pergunta, escopo e fontes", 1)
    add_body(doc, "A pergunta orientadora é: quais padrões extraídos de imagens de esfregaços de sangue se associam à LLA? A resposta deve distinguir associação de causalidade e verificar se cada padrão se mantém por paciente ou campo e entre laboratórios. A análise integra B19–B24, o notebook B21, o rascunho de ranking B28, a planilha central, a revisão B27 e a seção 7 de 04_pergunta_fatores_associados.docx.")
    add_body(doc, "Estado das entregas: o notebook B21 está disponível e contém tabelas de atributos marcados por hematologistas. O notebook de ranking B28 também está disponível, mas sua saída intermediária mostra valores ausentes nas colunas de confirmação e diferenças entre centros; a classificação automática também não respeita alguns resultados do B19. Na cópia local da planilha central, a aba “12. Ranking (entrega)” ainda tem apenas o exemplo de diâmetro. O painel B29 não foi localizado. Assim, B28 permanece rascunho e B29 segue pendente.")
    add_body(doc, "A seção 7 do documento da pergunta solicita exatamente quatro saídas: ranking de padrões, lista de atalhos de laboratório, comparação com a IA (incluindo alarmes em linfócitos normais) e recomendação sobre aprendizado e dados do piloto. As tabelas abaixo respondem a esses itens com a granularidade que as fontes permitem.")

    add_heading(doc, "2. Quadro executivo de evidências", 1)
    add_table(doc,
        ["Dimensão", "Resultado observado", "Leitura para decisão"],
        [
            ("Padrões mais promissores", "Diâmetro: AUC 0,76 (C-NMC) e 0,70 (Taleqani). Percentual de células grandes e variação de tamanho também seguem a direção esperada nos dois centros.", "Priorizar como sinais morfológicos; validar por paciente e com intervalos de confiança."),
            ("Atalho de laboratório", "No Taleqani, azul médio AUC 0,91; azul do fundo AUC 0,74; coloração explica cerca de 50% da variação da resposta do modelo.", "Tratar cor/fundo como controles de aquisição; testar desempenho após harmonização e em centro externo."),
            ("IA em produção", "C-NMC, 43 pacientes: sensibilidade 82,6%, especificidade 95,0%. Nos 28 novos: 69,2% e 93,3%.", "A sensibilidade nos pacientes novos merece atenção; quatro casos positivos não foram sinalizados."),
            ("Generalização", "ALL-IDB1: AUC 0,94, mas sensibilidade 0% no limiar padrão; após calibração com controles, sensibilidade 87% e especificidade 90%.", "AUC alta não garante limiar clínico adequado; calibração e validação local são necessárias."),
            ("Limites de evidência", "Taleqani tem pseudo-pacientes e rótulo por campo; pixels sem escala física; métricas automáticas de contorno são frágeis.", "Usar os achados como evidência de pesquisa, sem inferir causalidade ou desempenho clínico universal."),
        ], widths=[1.22, 3.05, 2.55], font_size=8.6)

    add_heading(doc, "3. Ranking dos padrões", 1)
    add_body(doc, "O ranking combina alinhamento com a expectativa hematológica, separação por paciente/campo, consistência entre centros e apoio de atributos anotados por especialistas. Os AUCs abaixo são de padrão individual por paciente no C-NMC (101 pacientes: 60 com LLA e 41 sem LLA) ou por campo no Taleqani (2.921 campos com medidas). AUC abaixo de 0,50 pode ser compatível com a hipótese quando o sinal esperado é menor na LLA; não deve ser lida isoladamente como ausência de associação.")
    add_table(doc,
        ["Prioridade", "Padrão", "Evidência entre centros", "Concordância hematológica e ressalva"],
        [
            ("1 — alta", "Tamanho celular (diâmetro)", "AUC 0,76 C-NMC; 0,70 Taleqani. Diferença média LLA − normal: +16,74 px e +10,58 px, respectivamente.", "A direção das medidas por centro é compatível com a expectativa. O B21 calcula percentual de linfoblastos dentro de cada marca, uma probabilidade condicional diferente; os denominadores do resumo anterior precisam ser reconciliados antes de afirmar confirmação quantitativa por especialistas. Pixels não equivalem a µm."),
            ("2 — alta", "População monótona: menor variação de tamanho", "AUC 0,12 C-NMC e 0,21 Taleqani; a direção menor na LLA é coerente nos dois centros.", "Sinal forte no C-NMC; no Taleqani, benignos incluem diferentes leucócitos, o que pode ampliar a diferença."),
            ("3 — moderada/alta", "% de células grandes no campo/paciente", "AUC 0,78 C-NMC; 0,60 Taleqani.", "Direção compatível nos dois centros; magnitude varia e exige validação agrupada por paciente."),
            ("4 — moderada", "Textura fina da cromatina", "AUC 0,25 C-NMC; 0,29 Taleqani, na direção esperada de valores menores.", "No B21, 29,6% das células com marca ‘aberta’ são linfoblastos, ante 11,7% com marca ‘grosseira’. O denominador não corresponde à proporção de linfoblastos que têm cromatina aberta; interpretar como evidência complementar e reconciliar com o resumo anterior."),
            ("5 — moderada", "Contraste e heterogeneidade da cromatina", "Contraste: AUC 0,34 e 0,24. Heterogeneidade: 0,45 e 0,24.", "Tendência compatível, mas a força varia entre centros e as métricas dependem da qualidade da imagem."),
            ("6 — complementar", "% de cromatina homogênea", "AUC 0,58 C-NMC; 0,71 Taleqani.", "Direção esperada e reforça o sinal de cromatina; usar junto a medidas validadas, não isoladamente."),
            ("7 — fraca", "Áreas claras no núcleo (proxy de nucléolos)", "AUC 0,61 C-NMC; 0,53 Taleqani.", "Aproximação fraca; pode confundir nucléolos com falhas de coloração. O B21 relata 53 linfoblastos entre 3.213 células com marca ‘proeminente’ (1,6%); isso não mede a frequência da marca entre todos os linfoblastos."),
            ("Não priorizar", "Circularidade, solidez e reentrâncias automáticas", "Circularidade AUC 0,56/0,54; reentrâncias 0,41/0,45, sem direção consistente.", "Não descarta a importância clínica do núcleo irregular: indica limite da segmentação/métrica automática."),
        ], widths=[0.92, 1.5, 2.05, 2.35], font_size=7.8)
    add_body(doc, "Interpretação: os achados mais defensáveis hoje são tamanho, textura/cromatina e composição mais uniforme da população celular. Os valores não vêm de um único protocolo estatístico: a tabela reúne métricas descritivas e AUCs das análises documentadas. A equipe deve anexar intervalos de confiança por bootstrap de paciente/campo antes de tratar diferenças pequenas como conclusivas.")

    add_heading(doc, "4. Atalhos e sinais de aquisição", 1)
    add_table(doc,
        ["Sinal", "Evidência disponível", "Como tratar"],
        [
            ("Cor da célula", "No Taleqani, azul médio tem AUC 0,91; brilho médio apresenta direções diferentes entre C-NMC e Taleqani. A cor sozinha explica 50% da resposta do modelo no Taleqani.", "Não permitir que cor defina a classe. Usá-la para monitorar mudança de corante/câmera e testar robustez após harmonização."),
            ("Fundo do campo", "Azul do fundo no Taleqani tem AUC 0,74 para LLA, embora o fundo não seja atributo biológico do leucócito.", "Registrar como variável de controle e verificar se o modelo ou análise a explora."),
            ("Resolução/tamanho da foto", "No Taleqani, 39 campos benignos e 7 pró-B são 2560×1920; os demais campos descritos são 1024×768. Resolução está associada à composição diagnóstica/subtipo.", "Comparar separadamente por resolução; manter o filtro 1024×768 como análise de sensibilidade, não como correção suficiente do viés."),
            ("Número de células medidas", "No C-NMC, pacientes com LLA têm mediana de 111 células medidas contra 47 sem LLA; isso reflete a montagem do conjunto.", "Excluir como padrão preditivo biológico. Pode ser mantido como indicador de qualidade/cobertura, sem alimentar a decisão diagnóstica."),
            ("Pseudo-paciente e rótulo por campo", "Taleqani não identifica pacientes verdadeiros; rótulos pertencem ao campo, e nem todo recorte do campo positivo é blasto.", "Agrupar por paciente real quando possível e preservar a hierarquia paciente → campo → célula."),
        ], widths=[1.25, 3.0, 2.55], font_size=8.1)

    add_heading(doc, "5. Comparação com a IA", 1)
    add_heading(doc, "Desempenho do modelo em produção", 2)
    add_table(doc,
        ["Conjunto e unidade", "n", "Sensibilidade", "Especificidade", "Leitura"],
        [
            ("C-NMC, todos os pacientes", "43 (23 LLA; 20 sem)", "82,6% (19/23)", "95,0% (19/20)", "Confere com CRISP-DM §5.1; quatro LLA não sinalizadas."),
            ("C-NMC, pacientes novos", "28 (13 LLA; 15 sem)", "69,2% (9/13)", "93,3% (14/15)", "Resultado mais conservador para generalização; FN: pacientes 58, 60, 61 e 63; FP: H28."),
            ("Taleqani, campos de teste", "686 (587 LLA)", "92,7%", "100%", "A especificidade depende de apenas três pseudo-pacientes benignos."),
            ("ALL-IDB1, limiar padrão", "105 (46 LLA)", "0%", "100%", "AUC reportada 0,94, mas nenhum campo positivo ultrapassou o limiar padrão."),
            ("ALL-IDB1, limiar calibrado", "105, calibrado com 20 controles", "87%", "90%", "Mostra dependência da calibração no centro externo."),
        ], widths=[1.65, 1.05, 1.08, 1.08, 1.95], font_size=8.0)
    add_body(doc, "AUC e sensibilidade respondem a perguntas diferentes: a AUC avalia ordenação dos escores em vários limiares; sensibilidade/especificidade informam o resultado no limiar adotado. Por isso, AUC 0,94 no ALL-IDB1 coexistiu com sensibilidade zero no limiar padrão.")

    add_heading(doc, "O que a IA parece aprender e onde erra", 2)
    add_body(doc, "Nos dados integrados, morfologia sem cor explica 41% da resposta do modelo no C-NMC e 51% no Taleqani; a cor explica 7% e 50%, respectivamente. O modelo de imagem supera medidas tabulares simples em AUC (produção: 0,957 por paciente no C-NMC e 0,999 por campo no Taleqani), mas essa diferença não demonstra que os detalhes visuais sejam todos biológicos: o conjunto Taleqani contém atalhos de cor e aquisição.")
    add_body(doc, "Na análise de 607 linfócitos normais do PBC, 84 (14%) foram sinalizados pelo modelo. Entre os linfócitos com núcleo irregular, 39% receberam alarme, ante 11% dos de núcleo redondo; a cor azul também elevou alarmes (19%, ante 6% em citoplasma azul-arroxeado). Isso sugere que o modelo reconhece alguma morfologia semelhante a blastos, mas ainda confunde linfócitos normais atípicos e responde à coloração.")
    add_body(doc, "Os atributos LeukemiaAttri/WBCAtt são evidência complementar externa, não a mesma população do teste do iHealth. AUC 0,93 para atributos anotados (no estudo externo) reforça o potencial de forma nuclear e cromatina; subjetividade de marcação, diferenças de base e licença limitam a transferência direta.")

    add_heading(doc, "6. Limitações que condicionam a decisão", 1)
    for lead, rest in [
        ("Poucos pacientes independentes. ", "C-NMC reúne 43 pacientes no teste; a estimativa de sensibilidade cai nos 28 novos e os intervalos de incerteza não estão anexados ao ranking."),
        ("Pseudo-pacientes e rótulos por campo. ", "No Taleqani, identidade de paciente não está disponível e o diagnóstico do campo não determina o tipo de cada célula recortada."),
        ("Escala física ausente. ", "Diâmetro e área em pixels não podem ser comparados diretamente entre microscópios sem µm/pixel."),
        ("Aquisição correlacionada com classe. ", "Cor, fundo e resolução podem funcionar como atalhos; filtrar resolução é uma análise de sensibilidade e não elimina os demais fatores."),
        ("Automação morfológica incompleta. ", "Recortes centrados no núcleo deixam citoplasma indisponível; contorno depende de segmentação e o proxy de nucléolo é grosseiro."),
        ("Desenhos e versões não equivalentes. ", "B20 e B19 usam denominadores diferentes; B22 mistura atributos de aquisição com padrões; B23 explora adaptação ao centro destino. O B27 também registra diferenças entre números do B23 no notebook e no relatório integrado, que devem ser reconciliadas."),
        ("Observacional, sem causalidade. ", "As associações não demonstram que os padrões causem LLA nem que o modelo use um mecanismo clínico específico."),
        ("Entregas não fechadas. ", "B21 existe, mas as porcentagens por marca usam denominador condicional e não devem ser confundidas com a frequência da marca entre linfoblastos. B25 continua sem arquivo localizado. B28 tem notebook, porém os campos centrais aparecem como NaN na tabela intermediária e o ranking local não foi gravado. B29 não foi localizado como painel separado."),
    ]:
        add_bullet(doc, lead, rest)

    add_heading(doc, "7. Recomendação ao iHealth", 1)
    add_heading(doc, "O que o modelo deve aprender", 2)
    for lead, rest in [
        ("Tamanho celular relativo e validado por escala. ", "Combinar diâmetro/área com calibração em µm/pixel e agregação por paciente."),
        ("Cromatina fina e homogênea. ", "Usar heterogeneidade, textura e contraste com validação por centro e revisão dos casos discordantes."),
        ("Composição morfológica do campo. ", "Incluir proporção de células grandes e uniformidade de tamanho sem usar quantidade total de recortes como proxy do diagnóstico."),
        ("Forma nuclear clinicamente revisada. ", "Investir em segmentação/métricas que capturem contorno irregular, pois a marcação do hematologista mostra valor que a métrica automática atual não alcança."),
    ]:
        add_bullet(doc, lead, rest)
    add_heading(doc, "O que deve ser ignorado como evidência da doença", 2)
    add_body(doc, "Cor média, brilho, fundo, resolução, identidade do centro e número de células não devem funcionar como critérios diagnósticos. Podem ser registrados para controle de qualidade, detecção de mudança de domínio, harmonização e calibração. Não se recomenda apagar esses metadados: eles ajudam a identificar quando o sistema está fora das condições validadas.")
    add_heading(doc, "Dados a coletar no piloto", 2)
    add_table(doc,
        ["Dados", "Finalidade"],
        [
            ("Identificador de paciente e ligações paciente → lâmina/campo → célula; diagnóstico confirmado e subtipo", "Evitar vazamento, pseudo-replicação e rótulos de campo usados como rótulos celulares."),
            ("Escala µm/pixel, microscópio, câmera, objetiva, iluminação, corante, lote e resolução original", "Separar biologia da aquisição, converter medidas e monitorar mudanças entre centros."),
            ("Imagens do leucócito completo, com núcleo e citoplasma segmentados", "Medir relação núcleo/citoplasma, basofilia, vacúolos e atributos citoplasmáticos ausentes."),
            ("Revisão cega por hematologista, com desacordos e confiança anotados", "Validar forma nuclear, cromatina e nucléolos; medir variabilidade entre avaliadores."),
            ("Idade, sexo, hemograma e contexto clínico mínimo apropriado", "Avaliar subgrupos e reduzir ambiguidades; aplicar governança e minimização de dados."),
            ("Casos negativos diversos, reativos, outras leucemias e amostras de centros novos", "Medir alarmes falsos, limites de escopo e desempenho externo representativo."),
        ], widths=[3.0, 3.5], font_size=8.4)

    add_heading(doc, "8. Decisão recomendada e próximos marcos", 1)
    add_body(doc, "Decisão recomendada: manter o v5_ft em avaliação como apoio de triagem com supervisão humana; não apresentar seu resultado como diagnóstico autônomo nem como detector geral de leucemia. A evidência sustenta continuar o desenvolvimento, desde que o próximo ciclo priorize sensibilidade nos pacientes novos, calibração externa, auditoria de atalhos e qualidade dos rótulos.")
    add_table(doc,
        ["Marco", "Critério de conclusão"],
        [
            ("1. Fechar evidências B28/B29", "Completar ranking para todos os padrões com n, medidas por centro, intervalos de confiança e fontes; anexar painel com filtros por centro, resolução e unidade de análise."),
            ("2. Validar sem vazamento", "Separar treino/validação/teste por paciente; apresentar sensibilidade, especificidade, PPV/NPV e intervalos por paciente e centro."),
            ("3. Testar robustez", "Avaliar fotos 1024×768, centros externos e mudanças controladas de cor/fundo; quantificar desempenho com e sem variáveis de aquisição."),
            ("4. Piloto prospectivo", "Coletar pacientes independentes com escala física, metadados, imagens completas e revisão hematológica; definir previamente limiar e critérios de escalonamento humano."),
        ], widths=[1.5, 5.0], font_size=8.4)

    add_heading(doc, "Conclusão", 1)
    add_body(doc, "A hipótese mais bem sustentada é que tamanho celular, cromatina e uniformidade da população carregam sinais úteis de LLA; a forma nuclear irregular também importa clinicamente, mas precisa de melhores medidas automáticas. Os resultados do modelo são promissores em C-NMC e Taleqani, porém a queda de sensibilidade em pacientes novos, a calibração crítica em ALL-IDB1 e os atalhos de aquisição impedem concluir que o desempenho se generalize sem validação local. A recomendação é avançar com supervisão humana e um piloto prospectivo desenhado para separar sinal morfológico de laboratório, documentando incerteza e erros por paciente.")

    add_heading(doc, "Fontes do projeto", 1)
    sources = [
        ("B27 — Revisão crítica dos resultados B19–B25", ROOT / "outputs" / "B27" / "B27_revisao_critica_resultados_B19_B25.md", "Limitações, conciliação e conclusão do grupo; precisa ser atualizado para refletir os novos arquivos B21 e B28."),
        ("04_pergunta_fatores_associados.docx, seções 1–7", ROOT / "01_documentacao" / "04_pergunta_fatores_associados.docx", "Ranking preliminar, atalhos, atributos hematológicos, comparação com IA e plano de entrega."),
        ("Planilha central, abas 3, 7–10 e 12", ROOT / "outputs" / "planilhas" / "iHealth_planilha_central.xlsx", "Esperado × observado, métricas de produção, laboratórios, versões e estado do ranking."),
        ("03_CRISP-DM_iHealth.docx, seções 3.2 e 5.1–5.4", ROOT / "01_documentacao" / "03_CRISP-DM_iHealth.docx", "Perguntas abertas, desempenho do modelo e decisão sobre versões."),
        ("B24 — desempenho de produção por paciente", ROOT / "04_notebooks" / "B24_desempenho_producao_cnmc_pacientes.ipynb", "Matriz de confusão, métricas e pacientes não sinalizados."),
        ("B19 — hipótese × resultado", ROOT / "outputs" / "B19" / "B19_tabela_hipotese_resultado.csv", "Classificação das direções esperadas e observadas."),
        ("B21 — atributos marcados por hematologistas", ROOT / "04_notebooks" / "B21_atributos_hematologistas.ipynb", "Resultados por marca, com o denominador condicional explicitado no notebook."),
        ("B28 — rascunho do ranking", ROOT / "04_notebooks" / "B28_ranking_padroes.ipynb", "Notebook disponível; ranking e planilha precisam de correção antes de tratar como entrega final."),
    ]
    for label, path, desc in sources:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Inches(0.28)
        p.paragraph_format.first_line_indent = Inches(-0.16)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(label)
        set_font(r, 9.5, bold=True)
        r = p.add_run(" — " + path.relative_to(ROOT).as_posix() + " — " + desc)
        set_font(r, 9.5)
    add_body(doc, "Nota de rastreabilidade: B21 e B28 foram incorporados à revisão após a primeira versão deste relatório. O B28 permanece rascunho e a planilha central local não contém o ranking completo; B29 continua sem painel localizado. Recomendações estão identificadas como recomendações, não como resultados já observados.")

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(footer.add_run("iHealth | Relatório de recomendações  ·  "), 9, color="555555")
    add_page_field(footer)

    doc.core_properties.title = "Recomendações para o iHealth"
    doc.core_properties.subject = "Evidências, limitações e recomendações do projeto iHealth"
    doc.core_properties.author = "Equipe iHealth"
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
