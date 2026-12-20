from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE

OUT = Path(__file__).resolve().parent / "Secure_File_Sharing_Conference_Paper.docx"

NAVY = "1E4965"
PALE = "EAF1F5"
ALT = "F0F4F7"
BORDER = "7D8D98"


def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tcPr.append(shd)
    shd.set(qn('w:fill'), fill)


def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in('w:tcBorders')
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        if edge in kwargs:
            tag = 'w:{}'.format(edge)
            element = tcBorders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                tcBorders.append(element)
            for key in ['val', 'sz', 'space', 'color']:
                if key in kwargs[edge]:
                    element.set(qn('w:' + key), str(kwargs[edge][key]))


def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)


def set_cell_margins(cell, top=45, start=55, bottom=45, end=55):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in('w:tcMar')
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar')
        tcPr.append(tcMar)
    for m, v in [('top', top), ('start', start), ('bottom', bottom), ('end', end)]:
        node = tcMar.find(qn('w:' + m))
        if node is None:
            node = OxmlElement('w:' + m)
            tcMar.append(node)
        node.set(qn('w:w'), str(v))
        node.set(qn('w:type'), 'dxa')


def set_table_borders(table, color=BORDER, size='4'):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = tblPr.first_child_found_in('w:tblBorders')
    if borders is None:
        borders = OxmlElement('w:tblBorders')
        tblPr.append(borders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        tag = 'w:' + edge
        el = borders.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            borders.append(el)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), size)
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), color)


def set_table_widths(table, widths):
    table.autofit = False
    total_twips = int(sum(widths) * 1440)
    tblPr = table._tbl.tblPr
    tblW = tblPr.find(qn('w:tblW'))
    if tblW is None:
        tblW = OxmlElement('w:tblW')
        tblPr.append(tblW)
    tblW.set(qn('w:w'), str(total_twips))
    tblW.set(qn('w:type'), 'dxa')
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement('w:gridCol')
        col.set(qn('w:w'), str(int(width * 1440)))
        grid.append(col)
    for row in table.rows:
        for idx, width in enumerate(widths):
            cell = row.cells[idx]
            cell.width = Inches(width)
            tcPr = cell._tc.get_or_add_tcPr()
            tcW = tcPr.find(qn('w:tcW'))
            if tcW is None:
                tcW = OxmlElement('w:tcW')
                tcPr.append(tcW)
            tcW.set(qn('w:w'), str(int(width * 1440)))
            tcW.set(qn('w:type'), 'dxa')


def set_run_font(run, size=9.0, bold=False, italic=False, color='111111', name='Times New Roman'):
    run.font.name = name
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)


def set_paragraph(p, size=9.0, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=2.2,
                  line=1.03, keep=False, left=0, first=0, font='Times New Roman'):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep
    pf.left_indent = Inches(left)
    pf.first_line_indent = Inches(first)
    p.alignment = align
    for r in p.runs:
        set_run_font(r, size=size, name=font)


def add_text(doc, text, size=9.0, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
             before=0, after=2.2, line=1.03, keep=False, left=0, first=0, color='111111'):
    p = doc.add_paragraph()
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold, italic=italic, color=color)
    set_paragraph(p, size, align, before, after, line, keep, left, first)
    return p


def add_rich(doc, fragments, size=9.0, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
             before=0, after=2.2, line=1.03, keep=False, left=0, first=0):
    p = doc.add_paragraph()
    for text, bold, italic in fragments:
        r = p.add_run(text)
        set_run_font(r, size=size, bold=bold, italic=italic)
    set_paragraph(p, size, align, before, after, line, keep, left, first)
    return p


def add_heading(doc, text, level='section'):
    if level == 'section':
        return add_text(doc, text, size=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                        before=4.0, after=1.6, line=1.0, keep=True)
    return add_text(doc, text, size=8.7, bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                    before=2.6, after=1.2, line=1.0, keep=True)


def add_caption(doc, text):
    return add_text(doc, text, size=6.9, align=WD_ALIGN_PARAGRAPH.CENTER,
                    before=1, after=1.5, line=1.0, keep=True)


def add_data_table(doc, data, widths, font_size=6.1):
    table = doc.add_table(rows=len(data), cols=len(data[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_widths(table, widths)
    set_table_borders(table)
    for i, row_data in enumerate(data):
        row = table.rows[i]
        if i == 0:
            set_repeat_table_header(row)
        for j, value in enumerate(row_data):
            cell = row.cells[j]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell, top=35, start=45, bottom=35, end=45)
            if i == 0:
                set_cell_shading(cell, NAVY)
            elif i % 2 == 0:
                set_cell_shading(cell, ALT)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(value)
            set_run_font(r, size=font_size, bold=(i == 0), color='FFFFFF' if i == 0 else '111111')
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.line_spacing = 0.5
    spacer.add_run(' ').font.size = Pt(1)
    return table


def add_architecture_diagram(doc):
    add_text(doc, 'SENDER', size=6.5, bold=True, color=NAVY,
             align=WD_ALIGN_PARAGRAPH.LEFT, before=1, after=1, line=1.0, keep=True)
    labels1 = ['Input file', 'AES-256-GCM\n+ fresh file key', 'RSA-OAEP\nwraps AES key', 'RSA-PSS\nsigns envelope']
    labels2 = ['.sfs package', 'Verify sender\nfingerprint + PSS', 'RSA-OAEP\nunwrap key', 'AES-GCM verify\n+ decrypt']
    widths = [0.74, 0.08, 0.74, 0.08, 0.74, 0.08, 0.74]
    t = doc.add_table(rows=1, cols=7)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_table_widths(t, widths)
    for idx, cell in enumerate(t.rows[0].cells):
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cell, top=65, start=25, bottom=65, end=25)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        if idx % 2 == 0:
            box_idx = idx // 2
            set_cell_shading(cell, PALE)
            set_cell_border(cell, top={'val':'single','sz':'8','color':NAVY}, bottom={'val':'single','sz':'8','color':NAVY}, left={'val':'single','sz':'8','color':NAVY}, right={'val':'single','sz':'8','color':NAVY})
            for k, line in enumerate(labels1[box_idx].split('\n')):
                if k:
                    p.add_run().add_break()
                r = p.add_run(line)
                set_run_font(r, size=5.2, color='1D2B34')
        else:
            r = p.add_run('➜')
            set_run_font(r, size=6.1, bold=True, color=NAVY)
    add_text(doc, 'RECIPIENT', size=6.5, bold=True, color=NAVY,
             align=WD_ALIGN_PARAGRAPH.LEFT, before=1.5, after=1, line=1.0, keep=True)
    t2 = doc.add_table(rows=1, cols=7)
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    t2.autofit = False
    set_table_widths(t2, widths)
    for idx, cell in enumerate(t2.rows[0].cells):
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cell, top=65, start=20, bottom=65, end=20)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        if idx % 2 == 0:
            box_idx = idx // 2
            set_cell_shading(cell, 'F5F7F9')
            set_cell_border(cell, top={'val':'single','sz':'8','color':NAVY}, bottom={'val':'single','sz':'8','color':NAVY}, left={'val':'single','sz':'8','color':NAVY}, right={'val':'single','sz':'8','color':NAVY})
            for k, line in enumerate(labels2[box_idx].split('\n')):
                if k:
                    p.add_run().add_break()
                r = p.add_run(line)
                set_run_font(r, size=5.0, color='1D2B34')
        else:
            r = p.add_run('➜')
            set_run_font(r, size=6.1, bold=True, color=NAVY)
    add_text(doc, 'Output is written only after all checks pass.', size=5.4, italic=True,
             align=WD_ALIGN_PARAGRAPH.RIGHT, after=0, line=1.0, color='555555')
    add_caption(doc, 'Fig. 1. Sender and recipient processing flow in the SFS prototype.')


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run('SFS Conference Paper  |  ')
    set_run_font(run, size=6, color='555555')
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText'); instrText.set(qn('xml:space'), 'preserve'); instrText.text = ' PAGE '
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1); run._r.append(instrText); run._r.append(fldChar2)


def set_columns(section, count=2, space=360):
    sectPr = section._sectPr
    cols = sectPr.xpath('./w:cols')
    if cols:
        cols = cols[0]
    else:
        cols = OxmlElement('w:cols')
        sectPr.append(cols)
    cols.set(qn('w:num'), str(count))
    cols.set(qn('w:space'), str(space))
    cols.set(qn('w:sep'), '0')


def column_break(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    p.add_run().add_break(WD_BREAK.COLUMN)


def page_break(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    p.add_run().add_break(WD_BREAK.PAGE)


def setup_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11)
    sec.top_margin = Inches(0.58)
    sec.bottom_margin = Inches(0.55)
    sec.left_margin = Inches(0.62)
    sec.right_margin = Inches(0.62)
    sec.header_distance = Inches(0.25)
    sec.footer_distance = Inches(0.25)
    sec.different_first_page_header_footer = False

    # Document defaults
    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'
    normal._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    normal.font.size = Pt(9.0)
    normal.paragraph_format.space_after = Pt(3.0)
    normal.paragraph_format.line_spacing = 1.03

    header = sec.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.LEFT
    rr = header.add_run('INFORMATICS ENGINEERING STUDY PROGRAM  |  CRYPTOGRAPHY AND DATA SECURITY')
    set_run_font(rr, size=6, color='555555')
    pPr = header._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single'); bottom.set(qn('w:sz'), '4'); bottom.set(qn('w:space'), '3'); bottom.set(qn('w:color'), 'B8C3CC')
    pBdr.append(bottom); pPr.append(pBdr)
    add_page_number(sec.footer.paragraphs[0])
    return doc


def build():
    doc = setup_doc()

    # Full-width title and abstract block.
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(17)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run('Design and Evaluation of a Hybrid-Cryptography\nSecure File Sharing Prototype')
    set_run_font(r, size=14.6, bold=True)

    add_text(doc, 'Samara Wardasadiya', size=8.8, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
             after=1, line=1.0)
    add_text(doc, 'Department of Informatics Engineering, Faculty of Engineering, University of Mataram, Indonesia\nStudent ID: F1D02410023',
             size=7.2, align=WD_ALIGN_PARAGRAPH.CENTER, after=3.5, line=1.0)

    abstract = ('This paper presents the design, implementation, and evaluation of a command-line secure file sharing prototype that protects a file for one intended recipient while authenticating its sender. The system uses hybrid cryptography: AES-256 in Galois/Counter Mode (GCM) encrypts file contents and authenticates selected metadata; RSA-OAEP with SHA-256 wraps a fresh per-file AES key for the recipient; and RSA-PSS with SHA-256 signs the complete package. The recipient verifies the sender public-key fingerprint and signature before key unwrapping and authenticated decryption. The implementation uses Python and the cryptography library, with a JSON/Base64 package format and a documented trust model. Ten automated tests passed, covering normal text, binary and empty-file round trips, tampering, wrong keys, malformed fields, nonce length, and unsafe filename metadata. A five-repetition benchmark measured end-to-end processing at 1 KiB, 100 KiB, and 1 MiB. For a 1 MiB input, mean encryption and decryption times were 13.921 ms and 14.799 ms in the recorded environment. The results demonstrate a functional educational prototype while identifying limitations including in-memory processing, public-key trust distribution, replay handling, and lack of post-quantum security.')
    add_rich(doc, [('Abstract - ', True, False), (abstract, False, False)], size=7.6,
             after=2.5, line=1.0)
    add_rich(doc, [('Keywords - ', True, False), ('secure file sharing, AES-GCM, RSA-OAEP, RSA-PSS, hybrid encryption', False, False)],
             size=7.4, align=WD_ALIGN_PARAGRAPH.LEFT, after=4, line=1.0)

    # Continuous section change to IEEE-style two-column body.
    body_sec = doc.add_section(WD_SECTION.CONTINUOUS)
    body_sec.page_width = Inches(8.5); body_sec.page_height = Inches(11)
    body_sec.top_margin = Inches(0.58); body_sec.bottom_margin = Inches(0.55)
    body_sec.left_margin = Inches(0.62); body_sec.right_margin = Inches(0.62)
    body_sec.header_distance = Inches(0.25); body_sec.footer_distance = Inches(0.25)
    body_sec.header.is_linked_to_previous = True
    body_sec.footer.is_linked_to_previous = True
    set_columns(body_sec, 2, 330)

    # Page 1 body.
    add_heading(doc, 'I. INTRODUCTION')
    add_text(doc, 'File exchange is a routine activity in education and organizations, yet a file sent through an untrusted channel may be disclosed, modified, or falsely attributed to a sender. A secure file-sharing mechanism therefore needs more than confidentiality: it should also detect modification and provide a way to authenticate the origin of a package. The project brief asks for an individual cryptography-based prototype, an explicit threat analysis, functional and security testing, performance evidence, user documentation, and a four-page conference-style paper.')
    add_text(doc, 'This work implements a small sender-to-recipient file-sharing workflow. The sender encrypts a file for one recipient, signs the resulting package, and transfers the package independently of the private keys. The recipient first authenticates the sender using a trusted public key, then decrypts the content using the matching private key. This ordering avoids releasing plaintext from a package whose signature is invalid.')
    add_text(doc, 'The contributions are: (1) a working hybrid-encryption command-line application; (2) a package format that binds algorithms and metadata to both authenticated encryption and a digital signature; (3) negative tests for tampering and key mismatch; and (4) reproducible local benchmark measurements. The prototype intentionally does not claim to be a production service.')

    column_break(doc)
    add_heading(doc, 'II. RELATED WORK')
    add_text(doc, 'AES is a standardized symmetric block cipher for protecting electronic data [1]. GCM combines encryption and authentication, and its security depends critically on nonce uniqueness for each key [2]. RFC 5116 describes the authenticated-encryption-with-associated-data (AEAD) interface and clarifies that associated data is authenticated but remains visible [4]. SFS uses the public package header as GCM associated data and generates a fresh AES key for each file.')
    add_text(doc, 'RSA encryption and signature schemes are specified in PKCS #1 [3]. The cryptography documentation recommends OAEP for new RSA encryption use and PSS for new RSA signature use [7], [8]. SFS applies OAEP only to the small random AES key, not to the file itself, while PSS authenticates the complete envelope. NIST key-management guidance emphasizes protection of keying material and related management processes [5]. OWASP similarly highlights secure key generation, storage, distribution, and rotation as essential operational controls [6].')

    # Page 2.
    page_break(doc)
    add_heading(doc, 'III. PROPOSED METHOD')
    add_heading(doc, 'A. Threat Model and Requirements', 'sub')
    add_text(doc, "The adversary is assumed able to observe, copy, replay, replace, or modify a stored or transferred package and to know the algorithms and public keys. The adversary is not assumed to possess either party's private key. Sender and recipient public keys must be authenticated independently of the package, for example by an in-person fingerprint check or a trusted institutional directory. This assumption is important: a digital signature establishes that a corresponding private key signed the data, but does not by itself prove the human identity behind that key.")
    add_text(doc, 'The principal requirements are file confidentiality, integrity of encrypted content and selected metadata, sender authentication relative to a trusted public key, recipient-key binding, rejection of malformed packages, and safe output handling. Replay prevention, certificate validation, key revocation, network transport, and endpoint compromise are outside the implemented scope.')
    add_heading(doc, 'B. Architecture and Data Flow', 'sub')
    add_text(doc, "Fig. 1 summarizes the sender and recipient paths. A new 256-bit AES key is generated for each encryption. AES-GCM uses a 96-bit random nonce and a 128-bit authentication tag. The sender authenticates the package header as additional authenticated data. The AES key is wrapped with the recipient's RSA public key using OAEP, MGF1, and SHA-256. The sender then signs the canonical envelope fields with RSA-PSS, MGF1, SHA-256, and maximum salt length.")
    add_architecture_diagram(doc)
    column_break(doc)
    add_heading(doc, 'C. Package Construction and Verification', 'sub')
    add_text(doc, 'The SFS1 JSON envelope contains format and version identifiers, algorithm identifiers, visible metadata, the GCM nonce, the RSA-wrapped AES key, Base64 ciphertext, and an RSA-PSS signature. Metadata includes the basename of the original filename, byte length, UTC creation time, and SHA-256 fingerprints of the sender and recipient public keys. The fingerprint is calculated over the DER SubjectPublicKeyInfo representation.')
    add_text(doc, 'To avoid ambiguous serialization, package fields are encoded for signing as canonical JSON with sorted keys and compact separators. The signature covers all envelope fields except the signature itself, including the encrypted payload, wrapped key, nonce, algorithm identifiers, and metadata. The GCM AAD is the canonical header consisting of the format, version, algorithms, and metadata. This means modification of signed envelope fields is detected by RSA-PSS; the GCM tag independently authenticates the plaintext and AAD during decryption.')
    add_heading(doc, 'D. Recipient Processing and Key Management', 'sub')
    add_text(doc, 'The recipient parses and validates the exact field set, version, algorithm identifiers, Base64 fields, metadata types, and nonce length. It compares the supplied trusted sender public-key fingerprint with the signed metadata and verifies RSA-PSS before attempting RSA decryption. It then compares the recipient private key\'s public fingerprint with the package metadata, unwraps the AES key using RSA-OAEP, and performs AES-GCM authenticated decryption. Plaintext is written only after all checks pass.')
    add_text(doc, 'The default key-generation command creates 3072-bit RSA keys with public exponent 65537. Private keys are stored as PKCS#8 PEM and can be encrypted using a passphrase. Public keys are shareable, but their fingerprints must be checked through a trusted channel. The prototype does not implement a certificate authority, secure vault, rotation workflow, or revocation list; these controls are required for deployment beyond a classroom demonstration [5], [6].')
    add_caption(doc, 'TABLE I. CRYPTOGRAPHIC MECHANISMS')
    add_data_table(doc, [
        ['Mechanism', 'Parameters', 'Purpose'],
        ['AES-GCM', '256-bit key; 96-bit nonce; 128-bit tag', 'File confidentiality and authenticated integrity'],
        ['RSA-OAEP', '3072-bit RSA; SHA-256; MGF1-SHA-256', 'Encrypts the per-file AES key for recipient'],
        ['RSA-PSS', '3072-bit RSA; SHA-256; MGF1-SHA-256', 'Authenticates the envelope and detects modification'],
        ['SHA-256', 'SHA-256 over DER SubjectPublicKeyInfo', 'Creates public-key fingerprints'],
    ], [0.68, 1.12, 1.50], font_size=6.5)
    add_text(doc, 'A fresh per-file AES key limits each random nonce to one encryption invocation under that key. Reusing a GCM nonce with the same key is unsafe; the implementation therefore generates a new AES key and nonce for every file operation [2], [4].', size=6.9, after=1.5)

    # Page 3.
    page_break(doc)
    add_heading(doc, 'IV. RESULTS AND DISCUSSION')
    add_heading(doc, 'A. Functional and Security Testing', 'sub')
    add_text(doc, 'The implementation was executed with Python 3.14.4 and cryptography 51.0.1. Ten automated unit tests passed. Valid round trips recovered exact text, binary, and empty-file content. Negative tests rejected modified ciphertext and metadata, an incorrect sender key, an incorrect recipient key, missing or extra fields, a nonce of invalid length, and a filename containing path-traversal components. A separate command-line smoke test generated sender and recipient key pairs, encrypted a sample file, verified its signature, decrypted it, and confirmed byte-for-byte equality using a file comparison command.')
    add_caption(doc, 'TABLE II. FUNCTIONAL AND SECURITY TEST RESULTS')
    add_data_table(doc, [
        ['Test group', 'Cases', 'Observed result'],
        ['Normal operation', 'Text, binary, empty-file round trips', 'PASS: exact bytes recovered'],
        ['Tampering', 'Ciphertext and metadata modification', 'PASS: signature rejected'],
        ['Key mismatch', 'Wrong sender / recipient keys', 'PASS: rejected'],
        ['Input validation', 'Missing/extra field, nonce, unsafe filename', 'PASS: parser rejected input'],
        ['Overall', '10 automated tests', '10/10 PASS'],
    ], [0.72, 1.20, 1.38], font_size=6.5)
    add_heading(doc, 'B. Performance Benchmark', 'sub')
    add_text(doc, 'The benchmark measured end-to-end package encryption and decryption, including AES-GCM, RSA-OAEP, RSA-PSS signing and verification, and JSON/Base64 processing. A single temporary RSA-3072 sender/recipient key pair was reused across five repetitions per data size; each individual file encryption still generated a fresh AES key and nonce. The environment reported Python 3.14.4, cryptography 51.0.1, Windows 11 (build 10.0.26300), and 12 logical CPUs. The processor was AMD64 Family 25 Model 68 Stepping 1 (AuthenticAMD).')
    add_caption(doc, 'TABLE III. MEAN END-TO-END PERFORMANCE (FIVE RUNS)')
    add_data_table(doc, [
        ['Input', 'Package', 'Encrypt', 'Decrypt'],
        ['1 KiB', '2,928 B', '2.198 ms', '2.080 ms'],
        ['100 KiB', '138,100 B', '2.683 ms', '2.767 ms'],
        ['1 MiB', '1,399,670 B', '13.921 ms', '14.799 ms'],
    ], [0.52, 0.72, 0.90, 0.90], font_size=6.5)
    column_break(doc)
    add_text(doc, 'For a 1 MiB file, mean encryption throughput was 43.236 MiB/s and mean decryption throughput was 49.748 MiB/s. The small 1 KiB case shows proportionally larger fixed cryptographic and serialization overhead. At 1 MiB, the JSON package occupied 1,399,670 bytes, reflecting Base64 expansion and envelope metadata. These measurements are local observations from five runs, not confidence intervals or a general benchmark claim.')
    add_heading(doc, 'C. Security Interpretation', 'sub')
    add_text(doc, 'The tests provide evidence that the implemented code follows the expected normal and negative paths for the tested cases. The ordering of signature verification before decryption is a deliberate fail-closed control. The sender fingerprint check prevents a package from being accepted under an unrelated public key, while the recipient fingerprint check prevents accidental use of a different private key. AES-GCM provides confidentiality and authenticated integrity for each file; RSA-PSS adds sender-key authentication to the envelope. These properties depend on correct key custody and trusted public-key distribution [2]-[6].')
    add_heading(doc, 'D. Limitations', 'sub')
    add_text(doc, "The current version loads the whole file into memory and stores ciphertext as Base64 in JSON; it is therefore inefficient for very large files. The package exposes filenames, size, timestamps, and key fingerprints. Replay is not prevented, and there is no message-expiration service, certificate validation, key revocation, multi-recipient sharing, or forward secrecy. RSA is not post-quantum. Finally, the prototype's tests do not constitute a formal cryptographic proof or an exhaustive security audit. A production system should add streaming encryption, authenticated key discovery, certificate or directory validation, replay controls, secure key storage, and operational key rotation.")

    # Page 4.
    page_break(doc)
    add_heading(doc, 'V. CONCLUSION')
    add_text(doc, 'This paper presented SFS, an implemented secure file-sharing prototype combining AES-256-GCM, RSA-OAEP, RSA-PSS, and SHA-256 key fingerprints. The sender creates a fresh AES key per file, encrypts the file, wraps the AES key for the intended recipient, and signs the complete envelope. The recipient verifies the sender key and signature before unwrapping the AES key and authenticating the ciphertext. The implementation passed all ten automated tests and a separate end-to-end command-line smoke test. The local five-run benchmark recorded 13.921 ms mean encryption and 14.799 ms mean decryption for a 1 MiB file.')
    add_text(doc, 'The results satisfy the prototype\'s functional objectives but do not establish readiness for production use. Future work should add streaming support, multiple recipients, replay protection, certificate-based identity validation, key revocation and rotation, stronger operational controls, and evaluation across additional hardware platforms. The trustworthiness of sender identity remains dependent on the out-of-band authentication of public keys.')
    add_text(doc, 'A further improvement is to define a versioned interoperable container and add explicit limits for package size and parsing resource use. Deployment evaluation should include larger datasets, multiple machines, key-loss and recovery procedures, authenticated key discovery, and independent review of error handling. The current benchmark is intended to be reproducible, not to imply that the measured times will generalize to other devices.')
    add_text(doc, 'The repository accompanies the paper with the CLI source, dependency manifest, sample input, unit tests, benchmark script, actual test log, benchmark JSON, and the threat model. The implementation used AI assistance for drafting and development; the student remains responsible for source verification, understanding, reproducing tests, and complying with the course disclosure requirement.')

    column_break(doc)
    add_heading(doc, 'REFERENCES')
    references = [
        '[1] National Institute of Standards and Technology, Advanced Encryption Standard (AES), FIPS PUB 197-upd1, May 2023. doi: 10.6028/NIST.FIPS.197-upd1.',
        '[2] M. Dworkin, Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC, NIST SP 800-38D, Nov. 2007. doi: 10.6028/NIST.SP.800-38D.',
        '[3] K. Moriarty, B. Kaliski, J. Jonsson, and A. Rusch, PKCS #1: RSA Cryptography Specifications Version 2.2, RFC 8017, Nov. 2016. doi: 10.17487/RFC8017.',
        '[4] D. McGrew, An Interface and Algorithms for Authenticated Encryption, RFC 5116, Jan. 2008. doi: 10.17487/RFC5116.',
        '[5] E. Barker, Recommendation for Key Management: Part 1 - General, NIST SP 800-57 Part 1 Rev. 5, May 2020. doi: 10.6028/NIST.SP.800-57pt1r5.',
        '[6] OWASP Foundation, “Cryptographic Storage Cheat Sheet,” OWASP Cheat Sheet Series. [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html. Accessed: Dec. 18, 2026.',
        '[7] The Python Cryptographic Authority, “Authenticated encryption,” cryptography documentation. [Online]. Available: https://cryptography.io/en/stable/hazmat/primitives/aead/. Accessed: Dec. 18, 2026.',
        '[8] The Python Cryptographic Authority, “RSA,” cryptography documentation. [Online]. Available: https://cryptography.io/en/stable/hazmat/primitives/asymmetric/rsa/. Accessed: Dec. 18, 2026.',
    ]
    for ref in references:
        add_text(doc, ref, size=6.8, align=WD_ALIGN_PARAGRAPH.LEFT,
                 after=1.25, line=1.0, left=0.11, first=-0.11)
    add_text(doc, 'Reproducibility note: GitHub repository URL: https://github.com/samarawards/Hybrid-Cryptography. Local release tag: v1.0.0. Source code, user manual, tests, benchmark output, and threat model accompany this paper. Replace the student-ID placeholder and repository URL before submission.',
             size=6.5, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=0.5, line=1.0)

    # Core properties and metadata.
    props = doc.core_properties
    props.title = 'Design and Evaluation of a Hybrid-Cryptography Secure File Sharing Prototype'
    props.subject = 'Cryptography and Information Security Individual Final Project'
    props.author = 'Samara Wardasadiya'
    props.keywords = 'secure file sharing, AES-GCM, RSA-OAEP, RSA-PSS, cryptography'
    doc.save(OUT)
    print(OUT)


if __name__ == '__main__':
    build()
