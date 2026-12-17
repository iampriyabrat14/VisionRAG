"""Generate VisionRAG complete documentation PDF -- ASCII safe."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, Image as RLImage, KeepTogether,
)
from reportlab.lib.colors import HexColor
import os

OUTPUT = os.path.join(os.path.dirname(__file__), "VisionRAG_Documentation.pdf")

NAVY   = HexColor("#1a1a2e")
BLUE   = HexColor("#2563eb")
CYAN   = HexColor("#0891b2")
GREEN  = HexColor("#059669")
PURPLE = HexColor("#7c3aed")
ORANGE = HexColor("#d97706")
GREY   = HexColor("#6b7280")
LGREY  = HexColor("#f3f4f6")
WHITE  = HexColor("#ffffff")
RED    = HexColor("#dc2626")


# -- Styles ------------------------------------------------------------------
def S(name, **kw):
    return ParagraphStyle(name, **kw)

H1   = S("H1",   fontSize=24, fontName="Helvetica-Bold",  textColor=NAVY,  spaceAfter=6,  spaceBefore=0)
H3   = S("H3",   fontSize=13, fontName="Helvetica-Bold",  textColor=NAVY,  spaceAfter=6,  spaceBefore=0)
H4   = S("H4",   fontSize=11, fontName="Helvetica-Bold",  textColor=GREY,  spaceAfter=4,  spaceBefore=0)
BODY = S("Body", fontSize=10, fontName="Helvetica",        leading=17,      spaceAfter=6,  spaceBefore=0,
         textColor=HexColor("#1f2937"), alignment=TA_JUSTIFY)
BULL = S("Bull", fontSize=10, fontName="Helvetica",        leading=16,      spaceAfter=4,  leftIndent=14,
         textColor=HexColor("#1f2937"))
CODE = S("Code", fontSize=8,  fontName="Courier",          leading=13,      spaceAfter=1,  leftIndent=8,
         textColor=HexColor("#1e293b"), backColor=HexColor("#f1f5f9"))
CAP  = S("Cap",  fontSize=9,  fontName="Helvetica-Oblique",textColor=GREY,  alignment=TA_CENTER, spaceAfter=8)
NOTE = S("Note", fontSize=9,  fontName="Helvetica-Oblique",textColor=GREY,  leftIndent=12, spaceAfter=4)

CT   = S("CT",  fontSize=34, fontName="Helvetica-Bold", textColor=WHITE, alignment=TA_CENTER, leading=42)
CS   = S("CS",  fontSize=14, fontName="Helvetica",       textColor=HexColor("#bfdbfe"), alignment=TA_CENTER, leading=22)
CM   = S("CM",  fontSize=11, fontName="Helvetica",       textColor=HexColor("#93c5fd"), alignment=TA_CENTER, leading=18)
FOOT = S("Ft",  fontSize=8,  fontName="Helvetica",       textColor=GREY,  alignment=TA_CENTER)


# -- Helpers ------------------------------------------------------------------
def sp(h=8):
    return Spacer(1, h)

def hr(color=BLUE, t=1):
    return HRFlowable(width="100%", thickness=t, color=color, spaceAfter=10, spaceBefore=8)

def section_header(num, title, sub=""):
    label = ("%s  " % num) + title if num else title
    inner = [sp(4), Paragraph(label, H1)]
    if sub:
        inner.append(Paragraph(sub, H4))
    inner.append(HRFlowable(width="100%", thickness=2, color=BLUE, spaceAfter=12, spaceBefore=6))
    return [sp(10), KeepTogether(inner)]

def h3(text):
    return [sp(10), Paragraph(text, H3)]

def bullets(items):
    return [Paragraph("> " + item, BULL) for item in items]

def code(*lines):
    out = [sp(4)]
    for ln in lines:
        safe = ln.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        out.append(Paragraph(safe, CODE))
    out.append(sp(4))
    return out

def info_box(label, body, bg=HexColor("#eff6ff"), border=BLUE):
    tbl = Table(
        [[Paragraph("<b>%s</b>" % label,
                    S("ib", fontSize=10, fontName="Helvetica-Bold", textColor=border)),
          Paragraph(body,
                    S("ibb", fontSize=9.5, fontName="Helvetica",
                      textColor=HexColor("#1f2937"), leading=15))]],
        colWidths=[36*mm, 120*mm],
        style=TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), bg),
            ("LINEAFTER",     (0, 0), (0, -1), 1.5, border),
            ("TOPPADDING",    (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING",   (0, 0), (0, 0), 10),
            ("LEFTPADDING",   (1, 0), (1, 0), 10),
        ]),
    )
    return [tbl, sp(8)]

def step_row(num, title, desc, color=BLUE):
    tbl = Table(
        [[Paragraph(str(num), S("fn", fontSize=14, fontName="Helvetica-Bold",
                                textColor=WHITE, alignment=TA_CENTER)),
          Paragraph("<b>%s</b><br/><font size='9' color='#6b7280'>%s</font>" % (title, desc),
                    S("fd", fontSize=10, fontName="Helvetica", textColor=NAVY, leading=16))]],
        colWidths=[14*mm, 142*mm],
        style=TableStyle([
            ("BACKGROUND",    (0, 0), (0, 0), color),
            ("BACKGROUND",    (1, 0), (1, 0), HexColor("#f8fafc")),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING",    (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING",   (0, 0), (0, 0), 4),
            ("LEFTPADDING",   (1, 0), (1, 0), 10),
            ("BOX",           (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
        ]),
    )
    return [tbl, sp(5)]

def grid_table(header_row, rows, col_widths, hdr_color=NAVY):
    data = [header_row] + rows
    tbl = Table(data, colWidths=col_widths)
    tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), hdr_color),
        ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [WHITE, LGREY]),
        ("GRID",          (0, 0), (-1, -1), 0.4, HexColor("#d1d5db")),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 6),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    return tbl


# ===========================================================================
def build():
    doc = SimpleDocTemplate(
        OUTPUT, pagesize=A4,
        rightMargin=18*mm, leftMargin=18*mm,
        topMargin=18*mm, bottomMargin=18*mm,
        title="VisionRAG -- Complete Documentation",
        author="Priyabrat Dalbehera",
    )
    story = []

    # -- COVER ----------------------------------------------------------------
    cover = Table(
        [[Paragraph("VisionRAG", CT)],
         [sp(6)],
         [Paragraph("Multimodal Document Intelligence", CS)],
         [Paragraph("Extract  *  Embed  *  Query", CS)],
         [sp(20)],
         [Paragraph("Complete Technical Documentation", CM)],
         [sp(6)],
         [Paragraph("GPT-4o Vision  |  pgvector  |  FastAPI  |  Streamlit  |  Docker", CM)],
         [sp(40)],
         [Paragraph("Author: Priyabrat Dalbehera  |  GenAI Engineer", CM)],
         [Paragraph("GitHub: github.com/iampriyabrat14/VisionRAG", CM)],
         [Paragraph("Date: May 2026", CM)],
        ],
        colWidths=[A4[0] - 36*mm],
        style=TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), NAVY),
            ("TOPPADDING",    (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING",   (0, 0), (-1, -1), 20),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 20),
        ]),
    )
    story.append(cover)
    story.append(PageBreak())

    # -- TABLE OF CONTENTS -----------------------------------------------------
    story += section_header("", "Table of Contents")
    toc = [
        ("1",  "Problem Statement",            "3"),
        ("2",  "Project Overview",             "4"),
        ("3",  "Architecture and System Design","5"),
        ("4",  "Technology Stack",             "6"),
        ("5",  "End-to-End Flow -- Upload",    "7"),
        ("6",  "End-to-End Flow -- Query",     "8"),
        ("7",  "Database Design",              "9"),
        ("8",  "API Reference",                "10"),
        ("9",  "Module Breakdown",             "11"),
        ("10", "Testing Strategy",             "12"),
        ("11", "Deployment Guide",             "13"),
        ("12", "Key Design Decisions",         "14"),
        ("13", "Challenges and Solutions",     "15"),
        ("14", "Roadmap",                      "16"),
    ]
    toc_data = [[Paragraph("<b>%s.</b>  %s" % (n, t), BODY),
                 Paragraph(pg, S("pg", fontSize=10, fontName="Helvetica",
                                 alignment=TA_CENTER, textColor=BLUE))]
                for n, t, pg in toc]
    toc_tbl = Table(toc_data, colWidths=[140*mm, 20*mm])
    toc_tbl.setStyle(TableStyle([
        ("ROWBACKGROUNDS",  (0, 0), (-1, -1), [WHITE, LGREY]),
        ("BOTTOMPADDING",   (0, 0), (-1, -1), 5),
        ("TOPPADDING",      (0, 0), (-1, -1), 5),
        ("LEFTPADDING",     (0, 0), (0, -1),  8),
        ("LINEBELOW",       (0, -1), (-1, -1), 0.5, GREY),
    ]))
    story.append(toc_tbl)
    story.append(PageBreak())

    # -- 1. PROBLEM STATEMENT --------------------------------------------------
    story += section_header("1", "Problem Statement",
                             "Why VisionRAG exists and what gap it fills")
    story += info_box(
        "Core Problem",
        "Most RAG systems only work on clean text files. Real-world enterprise data is "
        "completely different: scanned invoices, image-based PDFs, lab reports, filled "
        "forms, screenshots. Traditional OCR garbles layout, loses table structure, and "
        "misses context. No standard open-source solution combines vision-based extraction "
        "with production-grade vector search.",
        bg=HexColor("#fef2f2"), border=RED,
    )
    story += h3("The Three Unsolved Problems:")
    story += bullets([
        "<b>Problem 1 -- Extraction Gap:</b> Standard text extraction (pdfminer, PyPDF2) "
        "fails on scanned documents. OCR tools (Tesseract) lose table structure and "
        "key-value relationships. Invoices, medical reports, and forms become garbled text.",
        "<b>Problem 2 -- Vector DB Complexity:</b> Most RAG tutorials use FAISS or "
        "ChromaDB -- in-memory, development-only tools. Production teams need a vector "
        "store that is transactional, persistent, and ops-friendly. pgvector runs inside "
        "PostgreSQL, the database every team already operates.",
        "<b>Problem 3 -- Hallucination Without Grounding:</b> Generic LLM answers have "
        "no traceability. Enterprise users need to know exactly which document and page "
        "an answer came from -- especially in legal, financial, and medical contexts.",
    ])
    story.append(sp(8))
    story += h3("Who Faces This Problem:")
    story.append(grid_table(
        ["Industry", "Document Type", "Pain Point"],
        [["Finance / Banking",  "Invoices, Statements",     "Manual data extraction, no audit trail"],
         ["Healthcare",         "Lab Reports, Prescriptions","Critical values buried in scanned PDFs"],
         ["Legal",              "Contracts, Court Orders",   "Hours of manual document review"],
         ["HR / Compliance",    "KYC Forms, Applications",   "Cannot query across thousands of forms"],
         ["Logistics",          "Bills of Lading, Receipts", "Cross-document reconciliation"]],
        [42*mm, 52*mm, 66*mm],
    ))
    story.append(sp(10))
    story += info_box(
        "Solution",
        "VisionRAG solves all three problems: GPT-4o Vision replaces OCR for "
        "layout-aware extraction; pgvector provides production-grade vector search "
        "inside PostgreSQL; every answer includes exact document and page citations "
        "for full traceability.",
        bg=HexColor("#f0fdf4"), border=GREEN,
    )
    story.append(PageBreak())

    # -- 2. PROJECT OVERVIEW ---------------------------------------------------
    story += section_header("2", "Project Overview",
                             "What VisionRAG is and what it delivers")
    story.append(Paragraph(
        "VisionRAG is a production-ready Retrieval-Augmented Generation (RAG) system "
        "built for visual documents. It combines multimodal AI (GPT-4o Vision) with "
        "production vector search (pgvector) to let users upload any document -- scanned "
        "PDFs, invoices, lab reports, screenshots -- and ask natural language questions "
        "with grounded, cited answers.",
        BODY,
    ))
    story.append(sp(6))
    story += info_box(
        "One Sentence",
        "Upload any document >> GPT-4o Vision reads it >> embeddings stored in pgvector "
        ">> ask a question >> get a grounded answer with exact source citations.",
        bg=HexColor("#eff6ff"), border=BLUE,
    )
    story += h3("Key Capabilities:")
    story += bullets([
        "Supports scanned PDFs (multi-page), PNG, JPG, screenshots -- any visual document",
        "GPT-4o Vision extracts text, tables, key-value pairs preserving layout",
        "Semantic search using cosine similarity over 1536-dimension embeddings",
        "HNSW index for fast retrieval at any dataset size",
        "Source citations on every answer -- document name + page number + relevance score",
        "Multi-document support -- query across all uploaded files simultaneously",
        "REST API (FastAPI) + Streamlit UI + Docker Compose for full deployment",
        "6 unit tests with mocked dependencies for CI-ready quality gates",
    ])
    story.append(sp(6))
    story += h3("Supported Document Types:")
    story.append(grid_table(
        ["Document Type", "Examples", "Extraction Method"],
        [["Scanned Invoice",   "GST invoices, receipts, purchase orders",  "GPT-4o Vision direct"],
         ["Image-based PDF",   "Bank statements, annual reports",           "PyMuPDF >> PNG >> Vision"],
         ["Medical Reports",   "Lab CBC, prescriptions, discharge summaries","GPT-4o Vision direct"],
         ["KYC / Forms",       "Application forms, agreements",             "GPT-4o Vision direct"],
         ["Screenshots",       "UI dashboards, emails, web pages",          "GPT-4o Vision direct"],
         ["Research Papers",   "PDFs with charts and tables",               "PyMuPDF >> PNG >> Vision"]],
        [38*mm, 74*mm, 48*mm],
    ))
    story.append(PageBreak())

    # -- 3. ARCHITECTURE -------------------------------------------------------
    story += section_header("3", "Architecture and System Design",
                             "How the system is structured")
    arch = os.path.join(os.path.dirname(__file__), "assets", "architecture.png")
    if os.path.exists(arch):
        story.append(RLImage(arch, width=162*mm, height=97*mm))
        story.append(Paragraph("Figure 1 -- VisionRAG System Architecture", CAP))
    story.append(sp(6))
    story += h3("Layer Breakdown:")
    story.append(grid_table(
        ["Layer", "Component", "Responsibility"],
        [["User Layer",       "Browser / API Client",         "Initiates upload and query requests"],
         ["Frontend Layer",   "Streamlit (port 8501)",         "File upload UI, Q&A interface, document management"],
         ["Backend Layer",    "FastAPI + uvicorn (port 8000)", "REST API, request routing, orchestration"],
         ["Vision Layer",     "GPT-4o Vision",                "Extracts structured content from images/PDFs"],
         ["Embedding Layer",  "text-embedding-3-small",        "Converts text to 1536-dim float vectors"],
         ["Search Layer",     "pgvector + HNSW index",         "Cosine similarity search over stored embeddings"],
         ["Generation Layer", "GPT-4o Chat",                   "Generates grounded answer from retrieved context"],
         ["Storage Layer",    "PostgreSQL 16",                 "Stores content, embeddings, metadata persistently"]],
        [36*mm, 48*mm, 76*mm],
    ))
    story.append(PageBreak())

    # -- 4. TECH STACK ---------------------------------------------------------
    story += section_header("4", "Technology Stack",
                             "Every tool used and why it was chosen")
    story.append(grid_table(
        ["Component", "Technology", "Version", "Why Chosen"],
        [["Vision LLM",        "GPT-4o Vision",            "Latest", "Best layout understanding; handles tables, forms, mixed content"],
         ["Embeddings",        "text-embedding-3-small",   "Latest", "1536-dim vectors; best cost/performance ratio; 62 languages"],
         ["Answer Generation", "GPT-4o Chat",              "Latest", "Grounded generation with system prompt constraints"],
         ["Vector Database",   "pgvector (PostgreSQL ext.)","0.3.2", "Production-grade; runs in PostgreSQL; no separate service"],
         ["Database",          "PostgreSQL 16",            "16",     "ACID compliant; battle-tested; supports pgvector extension"],
         ["Vector Index",      "HNSW",                     "--",     "Works at any dataset size; better recall than IVFFlat"],
         ["API Framework",     "FastAPI",                  "0.115",  "Async; auto Swagger docs; Pydantic validation"],
         ["ASGI Server",       "uvicorn",                  "0.30",   "High-performance ASGI; supports hot-reload in dev"],
         ["Frontend",          "Streamlit",                "1.38",   "Rapid UI; tabs, file uploader, sliders built-in"],
         ["PDF Processing",    "PyMuPDF (fitz)",           "1.24",   "No poppler dependency; fast; accurate page-to-image rendering"],
         ["Container",         "Docker + Compose",         "Latest", "One-command local setup; reproducible environments"],
         ["Testing",           "pytest + unittest.mock",   "8.3",    "Fast; widely supported; easy mocking of external APIs"],
         ["Linting",           "ruff",                     "--",     "10-100x faster than flake8; drop-in replacement"]],
        [30*mm, 38*mm, 16*mm, 76*mm],
    ))
    story.append(PageBreak())

    # -- 5. UPLOAD FLOW --------------------------------------------------------
    story += section_header("5", "End-to-End Flow -- Document Upload",
                             "What happens from file selection to indexed embedding")
    story += info_box(
        "Trigger",
        "User selects a file (PDF/PNG/JPG) in the Streamlit UI and clicks 'Index Document'.",
        bg=HexColor("#eff6ff"), border=BLUE,
    )
    for n, t, d, c in [
        (1, "File Upload (Streamlit)",
         "User picks file via st.file_uploader(). Streamlit sends multipart POST to FastAPI /upload.", BLUE),
        (2, "File Type Detection (FastAPI)",
         "FastAPI checks content_type. Supported: image/png, image/jpeg, application/pdf. Returns 400 otherwise.", BLUE),
        (3, "PDF to Image Conversion (PyMuPDF)",
         "For PDFs: PyMuPDF renders each page as PNG at 200 DPI. Each page becomes an independent image for Vision.", PURPLE),
        (4, "GPT-4o Vision Extraction",
         "Each page image is base64-encoded and sent to GPT-4o Vision with a structured extraction prompt. "
         "Output: structured text preserving tables, key-value pairs, and layout. No OCR -- Vision understands context.", PURPLE),
        (5, "Text Embedding (OpenAI)",
         "Extracted text is sent to text-embedding-3-small. Returns a 1536-dimensional float vector "
         "representing semantic meaning.", ORANGE),
        (6, "Store to pgvector (PostgreSQL)",
         "INSERT into documents table: filename, page_num, content (text), embedding (vector). "
         "HNSW index auto-updates for fast future retrieval.", GREEN),
        (7, "Success Response",
         "FastAPI returns: {filename, pages_processed, status: 'indexed'}. Streamlit shows success message.", GREEN),
    ]:
        story += step_row(n, t, d, c)
    story.append(sp(6))
    story += code(
        "# Example API response after upload",
        "{",
        '  "filename": "invoice.pdf",',
        '  "pages_processed": 3,',
        '  "status": "indexed"',
        "}",
    )
    story.append(PageBreak())

    # -- 6. QUERY FLOW ---------------------------------------------------------
    story += section_header("6", "End-to-End Flow -- Query and Answer",
                             "What happens from question to grounded answer with citations")
    story += info_box(
        "Trigger",
        "User types a question in the Streamlit UI and clicks 'Get Answer'.",
        bg=HexColor("#eff6ff"), border=BLUE,
    )
    for n, t, d, c in [
        (1, "Question Input (Streamlit)",
         "User enters question. Streamlit POSTs to FastAPI /query with {question, top_k}.", BLUE),
        (2, "Query Embedding (OpenAI)",
         "The question is embedded using text-embedding-3-small. Same model as documents -- ensures vector space alignment.", ORANGE),
        (3, "Vector Similarity Search (pgvector)",
         "pgvector computes cosine distance between query vector and all stored embeddings. "
         "HNSW index returns top-k most similar chunks. Score = 1 - cosine_distance.", BLUE),
        (4, "Context Assembly",
         "Top-k results formatted as numbered context blocks with source labels: "
         "[Source 1: invoice.pdf, page 2]. All blocks concatenated into a single context string.", NAVY),
        (5, "GPT-4o Answer Generation",
         "System prompt enforces grounding: 'Answer ONLY from provided excerpts. "
         "Cite source document and page for every fact.' Temperature=0.2 for consistency.", GREEN),
        (6, "Citations and Response",
         "FastAPI returns: answer text, citations list (source, page, score), context chunks preview. "
         "Streamlit renders answer + source cards.", GREEN),
    ]:
        story += step_row(n, t, d, c)
    story.append(sp(6))
    story += code(
        "# Example API response",
        "{",
        '  "answer": "The invoice number is INV-2026-0512 (Source 1: demo_invoice.pdf, page 1).",',
        '  "citations": [',
        '    {"source": "demo_invoice.pdf", "page": 1, "score": 0.4398},',
        '    {"source": "demo_invoice.pdf", "page": 1, "score": 0.4379}',
        '  ],',
        '  "context_chunks": ["INVOICE\\n\\nTechVentures Pvt. Ltd.\\nInvoice No. INV-2026-0512..."]',
        "}",
    )
    story.append(PageBreak())

    # -- 7. DATABASE DESIGN ----------------------------------------------------
    story += section_header("7", "Database Design",
                             "pgvector schema and indexing strategy")
    story += h3("Table: documents")
    story.append(grid_table(
        ["Column", "Type", "Description"],
        [["id",         "SERIAL PK",      "Auto-increment primary key"],
         ["filename",   "TEXT NOT NULL",   "Original uploaded filename"],
         ["page_num",   "INT NOT NULL",    "Page number (1-indexed; 1 for images)"],
         ["content",    "TEXT NOT NULL",   "Extracted text from GPT-4o Vision"],
         ["embedding",  "vector(1536)",    "OpenAI text-embedding-3-small output"],
         ["created_at", "TIMESTAMP",       "Insertion timestamp (default: NOW())"]],
        [28*mm, 34*mm, 98*mm],
    ))
    story.append(sp(10))
    story += code(
        "-- Full schema (app/db/schema.sql)",
        "CREATE EXTENSION IF NOT EXISTS vector;",
        "",
        "CREATE TABLE IF NOT EXISTS documents (",
        "    id          SERIAL PRIMARY KEY,",
        "    filename    TEXT NOT NULL,",
        "    page_num    INT  NOT NULL DEFAULT 0,",
        "    content     TEXT NOT NULL,",
        "    embedding   vector(1536),",
        "    created_at  TIMESTAMP DEFAULT NOW()",
        ");",
        "",
        "-- HNSW index: works at any dataset size (unlike IVFFlat which needs 100+ rows)",
        "CREATE INDEX IF NOT EXISTS documents_embedding_idx",
        "ON documents USING hnsw (embedding vector_cosine_ops);",
    )
    story.append(sp(8))
    story += info_box(
        "Why HNSW over IVFFlat?",
        "IVFFlat requires a minimum of 'lists' rows (default 100) to build clusters. "
        "With fewer rows it returns 0 results silently -- a dangerous production bug. "
        "HNSW (Hierarchical Navigable Small World) builds a graph index that works "
        "correctly with any number of rows and provides better recall at comparable speed.",
        bg=HexColor("#fefce8"), border=ORANGE,
    )
    story.append(PageBreak())

    # -- 8. API REFERENCE ------------------------------------------------------
    story += section_header("8", "API Reference",
                             "All FastAPI endpoints with request/response schemas")
    for method, path, desc, req, resp in [
        ("GET",    "/health",               "Health check",
         "None", '{"status": "ok"}'),
        ("POST",   "/upload",               "Upload and index a document",
         "multipart/form-data: file (PDF/PNG/JPG)",
         '{"filename": "invoice.pdf", "pages_processed": 3, "status": "indexed"}'),
        ("POST",   "/query",                "Ask a question across all documents",
         '{"question": "string", "top_k": 5}',
         '{"answer": "...", "citations": [...], "context_chunks": [...]}'),
        ("GET",    "/documents",            "List all indexed documents",
         "None", '{"documents": ["file1.pdf"], "count": 1}'),
        ("DELETE", "/documents/{filename}", "Delete a document and its embeddings",
         "Path param: filename",
         '{"deleted": "file.pdf", "status": "ok"}'),
    ]:
        mcol = {"GET": GREEN, "POST": BLUE, "DELETE": RED}.get(method, GREY)
        row = Table(
            [[Paragraph(method, S("m", fontSize=9, fontName="Helvetica-Bold",
                                  textColor=WHITE, alignment=TA_CENTER)),
              Paragraph("<b>%s</b>" % path, S("p", fontSize=10, fontName="Courier", textColor=NAVY)),
              Paragraph(desc, BODY)]],
            colWidths=[16*mm, 58*mm, 86*mm],
            style=TableStyle([
                ("BACKGROUND",    (0, 0), (0, 0), mcol),
                ("BACKGROUND",    (1, 0), (-1, -1), LGREY),
                ("TOPPADDING",    (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING",   (0, 0), (-1, -1), 6),
                ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
            ]),
        )
        story.append(row)
        note_row = Table(
            [[Paragraph("<b>Request:</b> %s" % req, NOTE),
              Paragraph("<b>Response:</b> %s" % (resp[:80] + ("..." if len(resp) > 80 else "")), NOTE)]],
            colWidths=[82*mm, 78*mm],
            style=TableStyle([("TOPPADDING",(0,0),(-1,-1),2),("BOTTOMPADDING",(0,0),(-1,-1),2)]),
        )
        story.append(note_row)
        story.append(sp(7))
    story.append(PageBreak())

    # -- 9. MODULE BREAKDOWN ---------------------------------------------------
    story += section_header("9", "Module Breakdown",
                             "What every file does and why")
    for path, color, title, desc in [
        ("app/vision/extractor.py",    PURPLE,
         "Core Vision Module",
         "Sends base64-encoded images to GPT-4o Vision API. extract_from_image() takes "
         "a file path; extract_from_bytes() takes raw bytes + MIME type. Both return "
         "structured extracted text. Uses a strict extraction prompt to preserve table "
         "structure and key-value pairs."),
        ("app/vision/pdf_to_image.py", PURPLE,
         "PDF Renderer",
         "Uses PyMuPDF (fitz) to render each PDF page as PNG at 200 DPI. "
         "Returns a generator of (page_number, png_bytes) tuples. Chosen over "
         "pdf2image because it has no poppler dependency -- easier Docker setup."),
        ("app/embeddings/embedder.py", ORANGE,
         "Embedding Wrapper",
         "Wraps OpenAI text-embedding-3-small. embed_text() for single strings, "
         "embed_batch() for lists. Strips newlines before embedding (OpenAI recommendation). "
         "Returns 1536-dim float list."),
        ("app/db/vector_store.py",     GREEN,
         "pgvector Data Layer",
         "All database operations: init_schema(), insert_document(), search(), "
         "get_all_filenames(), delete_document(). Uses register_vector(conn) from "
         "pgvector-python for type adaptation. init_schema() skips vector registration "
         "to avoid chicken-and-egg error before extension is created."),
        ("app/db/schema.sql",          GREEN,
         "Database Schema",
         "Creates pgvector extension, documents table, and HNSW index. Run once "
         "at startup via init_schema(). Idempotent -- uses IF NOT EXISTS throughout."),
        ("app/rag/chain.py",           BLUE,
         "RAG Chain",
         "Orchestrates the full query pipeline: embed query >> vector search >> "
         "assemble context blocks with source labels >> GPT-4o answer generation "
         "at temperature=0.2 >> return answer + citations."),
        ("app/api/routes.py",          BLUE,
         "FastAPI Router",
         "Defines all 5 endpoints. /upload handles both PDF and image branches. "
         "Uses FastAPI's UploadFile for streaming file uploads. Input validated "
         "with Pydantic BaseModel for /query."),
        ("app/main.py",                BLUE,
         "FastAPI Application",
         "Creates FastAPI app with lifespan context manager that calls init_schema() "
         "on startup. Loads .env via dotenv. Adds CORS middleware for Streamlit access."),
        ("frontend/app.py",            CYAN,
         "Streamlit UI",
         "Three-tab interface: Upload (file uploader + index button), Ask Questions "
         "(text input + slider + answer display + citations), Manage Documents "
         "(list + delete). Calls FastAPI via requests library."),
    ]:
        row = Table(
            [[Paragraph(path, S("mp", fontSize=8.5, fontName="Courier", textColor=color)),
              Paragraph("<b>%s</b><br/><font size='9' color='#374151'>%s</font>" % (title, desc),
                        S("md", fontSize=9.5, fontName="Helvetica", textColor=NAVY, leading=15))]],
            colWidths=[50*mm, 110*mm],
            style=TableStyle([
                ("BACKGROUND",    (0, 0), (0, 0), HexColor("#f8fafc")),
                ("LINEAFTER",     (0, 0), (0, -1), 2, color),
                ("TOPPADDING",    (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING",   (0, 0), (0, 0), 8),
                ("LEFTPADDING",   (1, 0), (1, 0), 10),
                ("BOX",           (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
            ]),
        )
        story.append(row)
        story.append(sp(6))
    story.append(PageBreak())

    # -- 10. TESTING -----------------------------------------------------------
    story += section_header("10", "Testing Strategy",
                             "Unit tests, mocking approach, and CI readiness")
    story.append(Paragraph(
        "VisionRAG uses pytest with unittest.mock to test all core logic without "
        "making real API calls or database connections. The conftest.py sets dummy "
        "environment variables so the OpenAI client initializes cleanly in test mode.",
        BODY,
    ))
    story.append(sp(6))
    story.append(grid_table(
        ["Test File", "Test Name", "What It Verifies"],
        [["tests/test_extractor.py",    "test_extract_from_bytes_returns_content",
          "GPT-4o Vision mock returns extracted text correctly"],
         ["tests/test_extractor.py",    "test_extract_strips_whitespace",
          "Leading/trailing whitespace removed from extracted text"],
         ["tests/test_extractor.py",    "test_extract_sends_correct_mime",
          "Correct MIME type passed in the image_url payload"],
         ["tests/test_vector_store.py", "test_insert_document",
          "INSERT SQL is executed with correct parameters"],
         ["tests/test_vector_store.py", "test_search_returns_results",
          "Search returns correctly structured result dicts"],
         ["tests/test_vector_store.py", "test_get_all_filenames",
          "DISTINCT filenames returned as plain list"]],
        [44*mm, 64*mm, 52*mm],
    ))
    story.append(sp(8))
    story += code(
        "# Run all tests",
        "pytest tests/ -v",
        "",
        "# Expected output:",
        "tests/test_extractor.py::test_extract_from_bytes_returns_content  PASSED",
        "tests/test_extractor.py::test_extract_strips_whitespace           PASSED",
        "tests/test_extractor.py::test_extract_sends_correct_mime          PASSED",
        "tests/test_vector_store.py::test_insert_document                  PASSED",
        "tests/test_vector_store.py::test_search_returns_results           PASSED",
        "tests/test_vector_store.py::test_get_all_filenames                PASSED",
        "6 passed in 3.19s",
    )
    story.append(PageBreak())

    # -- 11. DEPLOYMENT --------------------------------------------------------
    story += section_header("11", "Deployment Guide",
                             "Docker and local setup instructions")
    story += h3("Option A -- Docker Compose (Recommended):")
    story += code(
        "git clone https://github.com/iampriyabrat14/VisionRAG",
        "cd VisionRAG",
        "cp .env.example .env          # Add your OPENAI_API_KEY",
        "docker-compose up --build     # Starts postgres + api + frontend",
        "",
        "# Access:",
        "# API + Swagger:  http://localhost:8000/docs",
        "# Streamlit UI:   http://localhost:8501",
    )
    story += h3("Option B -- Local (Python + Docker for postgres only):")
    story += code(
        "# Start only postgres (port 5433 avoids local PG conflict)",
        "docker-compose up -d postgres",
        "",
        "# Create virtual environment",
        "python -m venv venv",
        "venv\\Scripts\\activate        # Windows",
        "pip install -r requirements.txt",
        "",
        "# Start FastAPI",
        "uvicorn app.main:app --reload --port 8000",
        "",
        "# Start Streamlit (new terminal)",
        "streamlit run frontend/app.py --server.port 8501",
    )
    story += h3("Environment Variables:")
    story.append(grid_table(
        ["Variable", "Description", "Example"],
        [["OPENAI_API_KEY",    "OpenAI API key (required)",   "sk-proj-..."],
         ["POSTGRES_HOST",     "Postgres hostname",            "postgres (Docker) / localhost"],
         ["POSTGRES_PORT",     "Postgres port",               "5432 (Docker) / 5433 (local)"],
         ["POSTGRES_DB",       "Database name",               "visionrag"],
         ["POSTGRES_USER",     "Database user",               "postgres"],
         ["POSTGRES_PASSWORD", "Database password",           "postgres"]],
        [44*mm, 62*mm, 54*mm],
    ))
    story.append(PageBreak())

    # -- 12. KEY DESIGN DECISIONS ----------------------------------------------
    story += section_header("12", "Key Design Decisions",
                             "Architectural choices and the reasoning behind them")
    for title, color, desc in [
        ("GPT-4o Vision over OCR", PURPLE,
         "Traditional OCR (Tesseract) treats documents as pixel grids. GPT-4o Vision "
         "understands document semantics -- it knows a table header relates to its columns, "
         "that 'Total:' followed by a number is a key-value pair. This semantic understanding "
         "makes extraction dramatically more accurate on complex documents like invoices and lab reports."),
        ("pgvector over FAISS / ChromaDB", GREEN,
         "FAISS is in-memory -- data is lost on restart without extra serialization code. "
         "ChromaDB is a separate service with its own ops overhead. pgvector runs as a "
         "PostgreSQL extension -- same backup, monitoring, and access control as your "
         "application database. For production teams, one fewer service to operate."),
        ("HNSW over IVFFlat index", BLUE,
         "IVFFlat requires a minimum number of rows equal to its 'lists' parameter (default 100) "
         "before the index is useful. At development scale, IVFFlat returns 0 results silently -- "
         "a dangerous bug. HNSW builds a navigable graph that works correctly from row 1, "
         "with better recall at production scale too."),
        ("temperature=0.2 for answer generation", ORANGE,
         "RAG systems need factual consistency. High temperature produces creative but potentially "
         "incorrect answers. 0.2 keeps answers close to source context while allowing natural "
         "language fluency. System prompt also enforces strict grounding."),
        ("PyMuPDF over pdf2image", CYAN,
         "pdf2image requires poppler -- a C library that needs separate installation on every "
         "platform and complicates Docker images. PyMuPDF is a pure Python wheel with no system "
         "dependencies, making Docker builds simpler and faster."),
        ("Lifespan for schema init", BLUE,
         "FastAPI's lifespan context manager is the correct place for startup tasks like "
         "init_schema(). It runs before the first request and after the last -- ensuring the "
         "DB schema exists before any endpoint is hit, and cleanup happens on shutdown."),
    ]:
        row = Table(
            [[Paragraph("<b>%s</b>" % title,
                        S("dt", fontSize=10, fontName="Helvetica-Bold", textColor=color)),
              Paragraph(desc, S("dd", fontSize=9.5, fontName="Helvetica",
                                textColor=HexColor("#1f2937"), leading=15))]],
            colWidths=[46*mm, 114*mm],
            style=TableStyle([
                ("LINEAFTER",     (0, 0), (0, -1), 2, color),
                ("BACKGROUND",    (0, 0), (-1, -1), HexColor("#f8fafc")),
                ("TOPPADDING",    (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING",   (0, 0), (0, 0), 10),
                ("LEFTPADDING",   (1, 0), (1, 0), 12),
                ("BOX",           (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
            ]),
        )
        story.append(row)
        story.append(sp(7))
    story.append(PageBreak())

    # -- 13. CHALLENGES --------------------------------------------------------
    story += section_header("13", "Challenges and Solutions",
                             "Real problems encountered and how they were solved")
    for prob, detail, sol in [
        ("IVFFlat index returning 0 results",
         "pgvector's IVFFlat index silently returns 0 results when the table has fewer "
         "rows than the 'lists' parameter (default 100). No error is thrown.",
         "Switched to HNSW index which works correctly at any dataset size. "
         "Documented the root cause so future developers understand the constraint."),
        ("Docker network -- 'api' hostname not resolving locally",
         "When running Streamlit locally (not in Docker), requests to http://api:8000 "
         "fail because 'api' is a Docker service name, only resolvable inside Docker network.",
         "Set API_URL = 'http://localhost:8000' for local mode, "
         "'http://api:8000' for Docker mode. Documented the distinction clearly."),
        ("Port 5432 conflict with local PostgreSQL",
         "Windows machine had a local postgres.exe Windows service on 5432. "
         "Docker postgres mapped to the same port, causing psycopg2 to hit the wrong "
         "instance with different credentials.",
         "Remapped Docker postgres to port 5433 in docker-compose.yml. "
         "Updated .env with POSTGRES_PORT=5433. Both databases now coexist."),
        ("register_vector() called before pgvector extension exists",
         "init_schema() called _get_conn() which called register_vector(conn). "
         "But the vector extension does not exist yet -- schema.sql creates it. "
         "Chicken-and-egg startup failure.",
         "Added register_vec=False parameter to _get_conn(). "
         "init_schema() connects without vector registration, runs schema.sql "
         "to create the extension, then all subsequent connections register normally."),
        ("OpenAI client initializing at module level in tests",
         "OpenAI() constructor throws if OPENAI_API_KEY is not set. "
         "Module-level client = OpenAI() caused import failures during pytest collection.",
         "Added tests/conftest.py that sets os.environ['OPENAI_API_KEY'] = 'test-dummy-key' "
         "before any module is imported. All API calls are mocked so the dummy key is safe."),
    ]:
        row = Table(
            [[Paragraph("<b>Challenge:</b> %s" % prob,
                        S("cp", fontSize=10, fontName="Helvetica-Bold", textColor=RED)),],
             [Table(
                [[Paragraph("<b>Problem:</b> %s" % detail, NOTE)],
                 [Paragraph("<b>Solution:</b> %s" % sol,
                            S("cs", fontSize=9, fontName="Helvetica",
                              textColor=HexColor("#064e3b"), leftIndent=12))]],
                colWidths=[158*mm],
                style=TableStyle([("TOPPADDING",(0,0),(-1,-1),2),("BOTTOMPADDING",(0,0),(-1,-1),2)]),
             )],
            ],
            colWidths=[160*mm],
            style=TableStyle([
                ("BACKGROUND",    (0, 0), (-1, 0), HexColor("#fff1f2")),
                ("BACKGROUND",    (0, 1), (-1, 1), HexColor("#f0fdf4")),
                ("LEFTPADDING",   (0, 0), (-1, -1), 10),
                ("TOPPADDING",    (0, 0), (-1, 0), 7),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 7),
                ("BOX",           (0, 0), (-1, -1), 0.8, HexColor("#e2e8f0")),
            ]),
        )
        story.append(row)
        story.append(sp(9))
    story.append(PageBreak())

    # -- 14. ROADMAP -----------------------------------------------------------
    story += section_header("14", "Roadmap", "What comes next")
    for phase, color, items in [
        ("Short Term (1-2 weeks)", BLUE, [
            "Batch upload -- process multiple files in one request",
            "Table extraction into structured JSON (not just text)",
            "Export Q&A session as PDF report",
            "Rate limiting per session to prevent API cost abuse",
        ]),
        ("Medium Term (1 month)", ORANGE, [
            "Deploy to AWS ECS Fargate with RDS PostgreSQL",
            "Add reranker (cross-encoder) for better retrieval precision",
            "LangSmith tracing for full query observability",
            "Multi-model support -- swap GPT-4o for Gemini or Claude",
        ]),
        ("Long Term (3 months)", GREEN, [
            "Add evaluation pipeline (RAGAS faithfulness + relevancy scores)",
            "Terraform infrastructure-as-code for AWS deployment",
            "Role-based access control -- per-user document namespaces",
            "Slack/Teams bot integration for document Q&A in chat",
        ]),
    ]:
        story.append(sp(6))
        story.append(Paragraph("<b>%s</b>" % phase,
                               S("ph", fontSize=11, fontName="Helvetica-Bold",
                                 textColor=color, spaceAfter=4)))
        story += bullets(items)

    story.append(sp(20))
    story.append(HRFlowable(width="100%", thickness=2, color=NAVY,
                             spaceAfter=8, spaceBefore=8))
    story.append(Paragraph(
        "VisionRAG -- Complete Technical Documentation  |  "
        "github.com/iampriyabrat14/VisionRAG  |  "
        "Author: Priyabrat Dalbehera",
        FOOT,
    ))

    doc.build(story)
    print("PDF created: %s" % OUTPUT)


if __name__ == "__main__":
    build()
