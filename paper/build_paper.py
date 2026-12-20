from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak,
    FrameBreak, Table, TableStyle, NextPageTemplate, KeepTogether, Flowable
)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.pdfbase.pdfmetrics import stringWidth
from pathlib import Path

OUT = Path(__file__).resolve().parent / "Secure_File_Sharing_Conference_Paper.pdf"
PAGE_W, PAGE_H = letter
LEFT = 0.62 * inch
RIGHT = 0.62 * inch
GAP = 0.22 * inch
COL_W = (PAGE_W - LEFT - RIGHT - GAP) / 2
BOTTOM = 0.58 * inch
TOP = 0.54 * inch

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="PaperTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=15.0, leading=17, alignment=TA_CENTER, spaceAfter=4))
styles.add(ParagraphStyle(name="Author", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9, leading=11, alignment=TA_CENTER, spaceAfter=1))
styles.add(ParagraphStyle(name="Affiliation", parent=styles["Normal"], fontName="Helvetica", fontSize=8, leading=9.5, alignment=TA_CENTER, spaceAfter=4))
styles.add(ParagraphStyle(name="Abstract", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.7, leading=9.2, alignment=TA_JUSTIFY, spaceAfter=3))
styles.add(ParagraphStyle(name="AbstractLabel", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8, leading=9, alignment=TA_LEFT, spaceBefore=2, spaceAfter=2))
styles.add(ParagraphStyle(name="Keyword", parent=styles["Normal"], fontName="Helvetica", fontSize=7.5, leading=9, alignment=TA_LEFT, spaceAfter=0))
styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=9.1, leading=10.5, alignment=TA_LEFT, spaceBefore=4.5, spaceAfter=2, keepWithNext=True))
styles.add(ParagraphStyle(name="Subsection", parent=styles["Heading3"], fontName="Helvetica-BoldOblique", fontSize=7.8, leading=9, alignment=TA_LEFT, spaceBefore=3, spaceAfter=1.5, keepWithNext=True))
styles.add(ParagraphStyle(name="Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.35, leading=9.05, alignment=TA_JUSTIFY, spaceAfter=3.2, allowWidows=0, allowOrphans=0))
styles.add(ParagraphStyle(name="Caption", parent=styles["Normal"], fontName="Helvetica", fontSize=6.8, leading=8, alignment=TA_CENTER, spaceBefore=1.5, spaceAfter=3))
styles.add(ParagraphStyle(name="TableHead", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=6.4, leading=7.4, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="TableCell", parent=styles["Normal"], fontName="Helvetica", fontSize=6.35, leading=7.35, alignment=TA_LEFT))
styles.add(ParagraphStyle(name="Ref", parent=styles["Normal"], fontName="Helvetica", fontSize=6.4, leading=7.65, alignment=TA_LEFT, leftIndent=9, firstLineIndent=-9, spaceAfter=2.2))
styles.add(ParagraphStyle(name="Note", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=6.3, leading=7.4, alignment=TA_LEFT, spaceAfter=2))


def P(text, style="Body"):
    return Paragraph(text, styles[style])


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 6.5)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawString(LEFT, PAGE_H - 0.31 * inch, "INFORMATICS ENGINEERING STUDY PROGRAM  |  CRYPTOGRAPHY AND DATA SECURITY")
    canvas.drawRightString(PAGE_W - RIGHT, 0.30 * inch, f"SFS Conference Paper  |  {doc.page}")
    canvas.setStrokeColor(colors.HexColor("#B8C3CC"))
    canvas.setLineWidth(0.45)
    canvas.line(LEFT, PAGE_H - 0.37 * inch, PAGE_W - RIGHT, PAGE_H - 0.37 * inch)
    canvas.restoreState()


def architecture_drawing():
    d = Drawing(COL_W, 128)
    blue = colors.HexColor("#1E4965")
    light = colors.HexColor("#EAF1F5")
    pale = colors.HexColor("#F5F7F9")
    d.add(String(3, 117, "SENDER", fontName="Helvetica-Bold", fontSize=7, fillColor=blue))
    # Sender: 4 sequential blocks
    box_w, box_h, gap = 57, 38, 4
    xs = [3, 3 + box_w + gap, 3 + 2*(box_w+gap), 3 + 3*(box_w+gap)]
    sender_labels = ["Input file", "AES-256-GCM\n+ fresh file key", "RSA-OAEP\nwraps AES key", "RSA-PSS\nsigns envelope"]
    for x, label in zip(xs, sender_labels):
        d.add(Rect(x, 70, box_w, box_h, rx=3, ry=3, fillColor=light, strokeColor=blue, strokeWidth=0.7))
        lines = label.split("\n")
        for j, line in enumerate(lines):
            d.add(String(x + box_w/2, 94 - j*10, line, textAnchor="middle", fontName="Helvetica", fontSize=6.1, fillColor=colors.HexColor("#1D2B34")))
    for x in xs[:-1]:
        d.add(Line(x+box_w, 89, x+box_w+gap-1, 89, strokeColor=blue, strokeWidth=0.8))
        d.add(Polygon([x+box_w+gap-2, 92, x+box_w+gap+1, 89, x+box_w+gap-2, 86], fillColor=blue, strokeColor=blue))
    d.add(String(3, 56, "RECIPIENT", fontName="Helvetica-Bold", fontSize=7, fillColor=blue))
    # Recipient: flow right-to-left represented by left to right receiving steps
    recipient_labels = [".sfs package", "Verify sender\nfingerprint + PSS", "RSA-OAEP\nunwrap key", "AES-GCM verify\n+ decrypt"]
    for x, label in zip(xs, recipient_labels):
        d.add(Rect(x, 9, box_w, 38, rx=3, ry=3, fillColor=pale, strokeColor=blue, strokeWidth=0.7))
        lines = label.split("\n")
        for j, line in enumerate(lines):
            d.add(String(x + box_w/2, 33 - j*10, line, textAnchor="middle", fontName="Helvetica", fontSize=6.1, fillColor=colors.HexColor("#1D2B34")))
    for x in xs[:-1]:
        d.add(Line(x+box_w, 28, x+box_w+gap-1, 28, strokeColor=blue, strokeWidth=0.8))
        d.add(Polygon([x+box_w+gap-2, 31, x+box_w+gap+1, 28, x+box_w+gap-2, 25], fillColor=blue, strokeColor=blue))
    d.add(String(COL_W-3, 2, "Output is written only after all checks pass", textAnchor="end", fontName="Helvetica-Oblique", fontSize=5.8, fillColor=colors.HexColor("#555555")))
    return d


def make_table(data, widths, repeatRows=1):
    tbl = Table(data, colWidths=widths, repeatRows=repeatRows, hAlign="LEFT")
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1E4965")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#7D8D98")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 3),
        ("RIGHTPADDING", (0,0), (-1,-1), 3),
        ("TOPPADDING", (0,0), (-1,-1), 3),
        ("BOTTOMPADDING", (0,0), (-1,-1), 3),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F0F4F7")]),
    ]))
    return tbl


class PaperDoc(BaseDocTemplate):
    def __init__(self, filename):
        super().__init__(filename, pagesize=letter, leftMargin=LEFT, rightMargin=RIGHT, topMargin=TOP, bottomMargin=BOTTOM,
                         title="Design and Evaluation of a Hybrid-Cryptography Secure File Sharing Prototype",
                         author="Samara Wardasadiya", subject="Cryptography and Information Security Final Project")
        top_frame = Frame(LEFT, 7.86*inch, PAGE_W-LEFT-RIGHT, 2.50*inch, leftPadding=3, rightPadding=3, topPadding=1, bottomPadding=2, id="title")
        left_first = Frame(LEFT, BOTTOM, COL_W, 7.28*inch, leftPadding=2, rightPadding=5, topPadding=2, bottomPadding=1, id="left_first")
        right_first = Frame(LEFT+COL_W+GAP, BOTTOM, COL_W, 7.28*inch, leftPadding=5, rightPadding=2, topPadding=2, bottomPadding=1, id="right_first")
        self.addPageTemplates([
            PageTemplate(id="First", frames=[top_frame, left_first, right_first], onPage=header_footer),
            PageTemplate(id="Later", frames=[
                Frame(LEFT, BOTTOM, COL_W, PAGE_H-BOTTOM-0.60*inch, leftPadding=2, rightPadding=5, topPadding=3, bottomPadding=1, id="left"),
                Frame(LEFT+COL_W+GAP, BOTTOM, COL_W, PAGE_H-BOTTOM-0.60*inch, leftPadding=5, rightPadding=2, topPadding=3, bottomPadding=1, id="right"),
            ], onPage=header_footer),
        ])

story = []
# Page 1 title / abstract region
story += [
    P("Design and Evaluation of a Hybrid-Cryptography<br/>Secure File Sharing Prototype", "PaperTitle"),
    P("Samara Wardasadiya", "Author"),
    P("Department of Informatics Engineering, Faculty of Engineering, University of Mataram, Indonesia<br/>Student ID: F1D02410023", "Affiliation"),
    P("<b>Abstract - </b>This paper presents the design, implementation, and evaluation of a command-line secure file sharing prototype that protects a file for one intended recipient while authenticating its sender. The system uses hybrid cryptography: AES-256 in Galois/Counter Mode (GCM) encrypts file contents and authenticates selected metadata; RSA-OAEP with SHA-256 wraps a fresh per-file AES key for the recipient; and RSA-PSS with SHA-256 signs the complete package. The recipient verifies the sender public-key fingerprint and signature before key unwrapping and authenticated decryption. The implementation uses Python and the <i>cryptography</i> library, with a JSON/Base64 package format and a documented trust model. Ten automated tests passed, covering normal text, binary and empty-file round trips, tampering, wrong keys, malformed fields, nonce length, and unsafe filename metadata. A five-repetition benchmark measured end-to-end processing at 1 KiB, 100 KiB, and 1 MiB. For a 1 MiB input, mean encryption and decryption times were 13.921 ms and 14.799 ms in the recorded environment. The results demonstrate a functional educational prototype while identifying limitations including in-memory processing, public-key trust distribution, replay handling, and lack of post-quantum security.", "Abstract"),
    P("<b>Keywords - </b>secure file sharing, AES-GCM, RSA-OAEP, RSA-PSS, hybrid encryption", "Keyword"),
    FrameBreak(),
    P("I. INTRODUCTION", "Section"),
    P("File exchange is a routine activity in education and organizations, yet a file sent through an untrusted channel may be disclosed, modified, or falsely attributed to a sender. A secure file-sharing mechanism therefore needs more than confidentiality: it should also detect modification and provide a way to authenticate the origin of a package. The project brief asks for an individual cryptography-based prototype, an explicit threat analysis, functional and security testing, performance evidence, user documentation, and a four-page conference-style paper.", "Body"),
    P("This work implements a small sender-to-recipient file-sharing workflow. The sender encrypts a file for one recipient, signs the resulting package, and transfers the package independently of the private keys. The recipient first authenticates the sender using a trusted public key, then decrypts the content using the matching private key. This ordering avoids releasing plaintext from a package whose signature is invalid.", "Body"),
    P("The contributions are: (1) a working hybrid-encryption command-line application; (2) a package format that binds algorithms and metadata to both authenticated encryption and a digital signature; (3) negative tests for tampering and key mismatch; and (4) reproducible local benchmark measurements. The prototype intentionally does not claim to be a production service.", "Body"),
    P("II. RELATED WORK", "Section"),
    P("AES is a standardized symmetric block cipher for protecting electronic data [1]. GCM combines encryption and authentication, and its security depends critically on nonce uniqueness for each key [2]. RFC 5116 describes the authenticated-encryption-with-associated-data (AEAD) interface and clarifies that associated data is authenticated but remains visible [4]. SFS uses the public package header as GCM associated data and generates a fresh AES key for each file.", "Body"),
    P("RSA encryption and signature schemes are specified in PKCS #1 [3]. The <i>cryptography</i> documentation recommends OAEP for new RSA encryption use and PSS for new RSA signature use [7], [8]. SFS applies OAEP only to the small random AES key, not to the file itself, while PSS authenticates the complete envelope. NIST key-management guidance emphasizes protection of keying material and related management processes [5]. OWASP similarly highlights secure key generation, storage, distribution, and rotation as essential operational controls [6].", "Body"),
    NextPageTemplate("Later"), PageBreak(),
]

# Page 2 method and architecture
story += [
    P("III. PROPOSED METHOD", "Section"),
    P("A. Threat Model and Requirements", "Subsection"),
    P("The adversary is assumed able to observe, copy, replay, replace, or modify a stored or transferred package and to know the algorithms and public keys. The adversary is not assumed to possess either party's private key. Sender and recipient public keys must be authenticated independently of the package, for example by an in-person fingerprint check or a trusted institutional directory. This assumption is important: a digital signature establishes that a corresponding private key signed the data, but does not by itself prove the human identity behind that key.", "Body"),
    P("The principal requirements are file confidentiality, integrity of encrypted content and selected metadata, sender authentication relative to a trusted public key, recipient-key binding, rejection of malformed packages, and safe output handling. Replay prevention, certificate validation, key revocation, network transport, and endpoint compromise are outside the implemented scope.", "Body"),
    P("B. Architecture and Data Flow", "Subsection"),
    P("Fig. 1 summarizes the sender and recipient paths. A new 256-bit AES key is generated for each encryption. AES-GCM uses a 96-bit random nonce and a 128-bit authentication tag. The sender authenticates the package header as additional authenticated data. The AES key is wrapped with the recipient's RSA public key using OAEP, MGF1, and SHA-256. The sender then signs the canonical envelope fields with RSA-PSS, MGF1, SHA-256, and maximum salt length.", "Body"),
    architecture_drawing(),
    P("Fig. 1. Sender and recipient processing flow in the SFS prototype.", "Caption"),
    P("C. Package Construction and Verification", "Subsection"),
    P("The SFS1 JSON envelope contains format and version identifiers, algorithm identifiers, visible metadata, the GCM nonce, the RSA-wrapped AES key, Base64 ciphertext, and an RSA-PSS signature. Metadata includes the basename of the original filename, byte length, UTC creation time, and SHA-256 fingerprints of the sender and recipient public keys. The fingerprint is calculated over the DER SubjectPublicKeyInfo representation.", "Body"),
    P("To avoid ambiguous serialization, package fields are encoded for signing as canonical JSON with sorted keys and compact separators. The signature covers all envelope fields except the signature itself, including the encrypted payload, wrapped key, nonce, algorithm identifiers, and metadata. The GCM AAD is the canonical header consisting of the format, version, algorithms, and metadata. This means modification of signed envelope fields is detected by RSA-PSS; the GCM tag independently authenticates the plaintext and AAD during decryption.", "Body"),
    P("D. Recipient Processing and Key Management", "Subsection"),
    P("The recipient parses and validates the exact field set, version, algorithm identifiers, Base64 fields, metadata types, and nonce length. It compares the supplied trusted sender public-key fingerprint with the signed metadata and verifies RSA-PSS before attempting RSA decryption. It then compares the recipient private key's public fingerprint with the package metadata, unwraps the AES key using RSA-OAEP, and performs AES-GCM authenticated decryption. Plaintext is written only after all checks pass.", "Body"),
    P("The default key-generation command creates 3072-bit RSA keys with public exponent 65537. Private keys are stored as PKCS#8 PEM and can be encrypted using a passphrase. Public keys are shareable, but their fingerprints must be checked through a trusted channel. The prototype does not implement a certificate authority, secure vault, rotation workflow, or revocation list; these controls are required for deployment beyond a classroom demonstration [5], [6].", "Body"),
]
alg_rows = [
    [P("Mechanism", "TableHead"), P("Parameters", "TableHead"), P("Purpose", "TableHead")],
    [P("AES-GCM", "TableCell"), P("256-bit key; 96-bit nonce; 128-bit tag", "TableCell"), P("File confidentiality and authenticated integrity", "TableCell")],
    [P("RSA-OAEP", "TableCell"), P("3072-bit RSA; SHA-256; MGF1-SHA-256", "TableCell"), P("Encrypts the per-file AES key for recipient", "TableCell")],
    [P("RSA-PSS", "TableCell"), P("3072-bit RSA; SHA-256; MGF1-SHA-256", "TableCell"), P("Authenticates the envelope and detects modification", "TableCell")],
    [P("SHA-256", "TableCell"), P("SHA-256 over DER SubjectPublicKeyInfo", "TableCell"), P("Creates public-key fingerprints", "TableCell")],
]
story += [KeepTogether([P("TABLE I. CRYPTOGRAPHIC MECHANISMS", "Caption"), make_table(alg_rows, [0.73*inch, 1.28*inch, COL_W-2.01*inch])]),
          P("A fresh per-file AES key limits each random nonce to one encryption invocation under that key. Reusing a GCM nonce with the same key is unsafe; the implementation therefore generates a new AES key and nonce for every file operation [2], [4].", "Body"),
          NextPageTemplate("Later"), PageBreak()]

# Page 3 results and discussion
story += [
    P("IV. RESULTS AND DISCUSSION", "Section"),
    P("A. Functional and Security Testing", "Subsection"),
    P("The implementation was executed with Python 3.14.4 and cryptography 51.0.1. Ten automated unit tests passed. Valid round trips recovered exact text, binary, and empty-file content. Negative tests rejected modified ciphertext and metadata, an incorrect sender key, an incorrect recipient key, missing or extra fields, a nonce of invalid length, and a filename containing path-traversal components. A separate command-line smoke test generated sender and recipient key pairs, encrypted a sample file, verified its signature, decrypted it, and confirmed byte-for-byte equality using a file comparison command.", "Body"),
    P("TABLE II. FUNCTIONAL AND SECURITY TEST RESULTS", "Caption"),
]
test_rows = [
    [P("Test group", "TableHead"), P("Cases", "TableHead"), P("Observed result", "TableHead")],
    [P("Normal operation", "TableCell"), P("Text, binary, empty-file round trips", "TableCell"), P("PASS: exact bytes recovered", "TableCell")],
    [P("Tampering", "TableCell"), P("Ciphertext and metadata modification", "TableCell"), P("PASS: signature rejected", "TableCell")],
    [P("Key mismatch", "TableCell"), P("Wrong sender / recipient keys", "TableCell"), P("PASS: rejected", "TableCell")],
    [P("Input validation", "TableCell"), P("Missing/extra field, nonce, unsafe filename", "TableCell"), P("PASS: parser rejected input", "TableCell")],
    [P("Overall", "TableCell"), P("10 automated tests", "TableCell"), P("10/10 PASS", "TableCell")],
]
story += [make_table(test_rows, [0.85*inch, 1.32*inch, COL_W-2.17*inch]),
          Spacer(1, 3),
          P("B. Performance Benchmark", "Subsection"),
          P("The benchmark measured end-to-end package encryption and decryption, including AES-GCM, RSA-OAEP, RSA-PSS signing and verification, and JSON/Base64 processing. A single temporary RSA-3072 sender/recipient key pair was reused across five repetitions per data size; each individual file encryption still generated a fresh AES key and nonce. The environment reported Python 3.14.4, cryptography 51.0.1, Windows 11 (build 10.0.26300), and 12 logical CPUs. The processor was AMD64 Family 25 Model 68 Stepping 1 (AuthenticAMD).", "Body"),
          P("TABLE III. MEAN END-TO-END PERFORMANCE (FIVE RUNS)", "Caption")]
bench_rows = [
    [P("Input", "TableHead"), P("Package", "TableHead"), P("Encrypt", "TableHead"), P("Decrypt", "TableHead")],
    [P("1 KiB", "TableCell"), P("2,928 B", "TableCell"), P("2.198 ms", "TableCell"), P("2.080 ms", "TableCell")],
    [P("100 KiB", "TableCell"), P("138,100 B", "TableCell"), P("2.683 ms", "TableCell"), P("2.767 ms", "TableCell")],
    [P("1 MiB", "TableCell"), P("1,399,670 B", "TableCell"), P("13.921 ms", "TableCell"), P("14.799 ms", "TableCell")],
]
story += [make_table(bench_rows, [0.66*inch, 0.9*inch, 0.9*inch, COL_W-2.46*inch]),
          FrameBreak(),
          P("For a 1 MiB file, mean encryption throughput was 43.236 MiB/s and mean decryption throughput was 49.748 MiB/s. The small 1 KiB case shows proportionally larger fixed cryptographic and serialization overhead. At 1 MiB, the JSON package occupied 1,399,670 bytes, reflecting Base64 expansion and envelope metadata. These measurements are local observations from five runs, not confidence intervals or a general benchmark claim.", "Body"),
          P("C. Security Interpretation", "Subsection"),
          P("The tests provide evidence that the implemented code follows the expected normal and negative paths for the tested cases. The ordering of signature verification before decryption is a deliberate fail-closed control. The sender fingerprint check prevents a package from being accepted under an unrelated public key, while the recipient fingerprint check prevents accidental use of a different private key. AES-GCM provides confidentiality and authenticated integrity for each file; RSA-PSS adds sender-key authentication to the envelope. These properties depend on correct key custody and trusted public-key distribution [2]-[6].", "Body"),
          P("D. Limitations", "Subsection"),
          P("The current version loads the whole file into memory and stores ciphertext as Base64 in JSON; it is therefore inefficient for very large files. The package exposes filenames, size, timestamps, and key fingerprints. Replay is not prevented, and there is no message-expiration service, certificate validation, key revocation, multi-recipient sharing, or forward secrecy. RSA is not post-quantum. Finally, the prototype's tests do not constitute a formal cryptographic proof or an exhaustive security audit. A production system should add streaming encryption, authenticated key discovery, certificate or directory validation, replay controls, secure key storage, and operational key rotation.", "Body"),
          NextPageTemplate("Later"), PageBreak()]

# Page 4 conclusion + references
story += [
    P("V. CONCLUSION", "Section"),
    P("This paper presented SFS, an implemented secure file-sharing prototype combining AES-256-GCM, RSA-OAEP, RSA-PSS, and SHA-256 key fingerprints. The sender creates a fresh AES key per file, encrypts the file, wraps the AES key for the intended recipient, and signs the complete envelope. The recipient verifies the sender key and signature before unwrapping the AES key and authenticating the ciphertext. The implementation passed all ten automated tests and a separate end-to-end command-line smoke test. The local five-run benchmark recorded 13.921 ms mean encryption and 14.799 ms mean decryption for a 1 MiB file.", "Body"),
    P("The results satisfy the prototype's functional objectives but do not establish readiness for production use. Future work should add streaming support, multiple recipients, replay protection, certificate-based identity validation, key revocation and rotation, stronger operational controls, and evaluation across additional hardware platforms. The trustworthiness of sender identity remains dependent on the out-of-band authentication of public keys.", "Body"),
    P("A further improvement is to define a versioned interoperable container and add explicit limits for package size and parsing resource use. Deployment evaluation should include larger datasets, multiple machines, key-loss and recovery procedures, authenticated key discovery, and independent review of error handling. The current benchmark is intended to be reproducible, not to imply that the measured times will generalize to other devices.", "Body"),
    P("The repository accompanies the paper with the CLI source, dependency manifest, sample input, unit tests, benchmark script, actual test log, benchmark JSON, and the threat model. The implementation used AI assistance for drafting and development; the student remains responsible for source verification, understanding, reproducing tests, and complying with the course disclosure requirement.", "Body"),
    FrameBreak(),
    P("REFERENCES", "Section"),
    P("[1] National Institute of Standards and Technology, <i>Advanced Encryption Standard (AES)</i>, FIPS PUB 197-upd1, May 2023. doi: 10.6028/NIST.FIPS.197-upd1.", "Ref"),
    P("[2] M. Dworkin, <i>Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC</i>, NIST SP 800-38D, Nov. 2007. doi: 10.6028/NIST.SP.800-38D.", "Ref"),
    P("[3] K. Moriarty, B. Kaliski, J. Jonsson, and A. Rusch, <i>PKCS #1: RSA Cryptography Specifications Version 2.2</i>, RFC 8017, Nov. 2016. doi: 10.17487/RFC8017.", "Ref"),
    P("[4] D. McGrew, <i>An Interface and Algorithms for Authenticated Encryption</i>, RFC 5116, Jan. 2008. doi: 10.17487/RFC5116.", "Ref"),
    P("[5] E. Barker, <i>Recommendation for Key Management: Part 1 - General</i>, NIST SP 800-57 Part 1 Rev. 5, May 2020. doi: 10.6028/NIST.SP.800-57pt1r5.", "Ref"),
    P("[6] OWASP Foundation, “Cryptographic Storage Cheat Sheet,” <i>OWASP Cheat Sheet Series</i>. [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html. Accessed: Dec. 18, 2026.", "Ref"),
    P("[7] The Python Cryptographic Authority, “Authenticated encryption,” <i>cryptography</i> documentation. [Online]. Available: https://cryptography.io/en/stable/hazmat/primitives/aead/. Accessed: Dec. 18, 2026.", "Ref"),
    P("[8] The Python Cryptographic Authority, “RSA,” <i>cryptography</i> documentation. [Online]. Available: https://cryptography.io/en/stable/hazmat/primitives/asymmetric/rsa/. Accessed: Dec. 18, 2026.", "Ref"),
    Spacer(1, 5),
    P("Reproducibility note: GitHub repository URL: https://github.com/samarawards/Hybrid-Cryptography. Local release tag: v1.0.0. Source code, user manual, tests, benchmark output, and threat model accompany this paper. Replace the student-ID placeholder and repository URL before submission.", "Note"),
]

if __name__ == "__main__":
    doc = PaperDoc(str(OUT))
    doc.build(story)
    print(OUT)
