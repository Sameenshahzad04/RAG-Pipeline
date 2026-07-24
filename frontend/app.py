import streamlit as st
import requests
from datetime import datetime

st.set_page_config(page_title="RAG Pipeline", page_icon="🧠", layout="wide")

DEFAULT_BASE_URL = "http://localhost:8000"

# Initialize session_state
for key, default in {
    "base_url": DEFAULT_BASE_URL,
    "confirm_delete_id": None,
    "selected_doc_id": None,
    "show_upload": False,
    "documents": [],
    "documents_fetched_at": None,
    "needs_refresh": False,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

STATUS_STYLE = {
    "uploaded":   {"color": "#8b9eff", "bg": "rgba(139,158,255,0.15)", "icon": "●"},
    "processing": {"color": "#f5c445", "bg": "rgba(245,196,69,0.15)",  "icon": "◐"},
    "ready":      {"color": "#3ddc97", "bg": "rgba(61,220,151,0.15)",  "icon": "✓"},
    "failed":     {"color": "#ff5c7a", "bg": "rgba(255,92,122,0.15)",  "icon": "✕"},
}
FILE_ICON = {"pdf": "📕", "docx": "📘", "txt": "📄"}

# --------------------------------------------------------------------------
# CSS
# --------------------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    #MainMenu, footer, header { visibility: hidden; }
    section[data-testid="stSidebar"] { display: none; }

    .stApp { background: #0b0d16; color: #e6e8f0; }
    .block-container { padding: 1.2rem 1.8rem 2rem 1.8rem; max-width: 1300px; }

    .topbar {
        display: flex; align-items: center; justify-content: space-between;
        padding: 0.8rem 1.2rem; border-radius: 14px;
        background: linear-gradient(135deg, rgba(124,110,255,0.14), rgba(61,220,151,0.05));
        border: 1px solid rgba(124,110,255,0.22); margin-bottom: 1.1rem;
    }
    .topbar h1 {
        margin: 0; font-size: 1.35rem; font-weight: 800;
        background: linear-gradient(90deg, #a78bfa, #7dd3fc 60%, #3ddc97);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .topbar .sub { color: #8a8fa3; font-size: 0.78rem; margin-top: 0.1rem; }

    /* Card */
    .card {
        background: #10121e;
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 1rem 1rem 0.5rem 1rem;
        margin-bottom: 0.5rem;
        transition: border-color 0.15s ease, transform 0.1s ease;
    }
    .card:hover { border-color: rgba(124,110,255,0.45); }
    .card.selected { border-color: #7c6eff; background: rgba(124,110,255,0.08); }

    /* Native st.container(border=True) styled as a card — this is what actually
       keeps buttons INSIDE the visual box, unlike a raw markdown <div>. */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #10121e !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 14px !important;
        transition: border-color 0.15s ease;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: rgba(124,110,255,0.45) !important;
    }

    .card-icon { font-size: 2.1rem; margin-bottom: 0.3rem; }
    .card-name {
        font-size: 0.88rem; font-weight: 600; color: #f0f1f7;
        overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
        margin-bottom: 0.3rem;
    }
    .card-meta { font-size: 0.72rem; color: #7f8499; margin-bottom: 0.5rem; font-family: 'JetBrains Mono', monospace; }

    .status-pill {
        display: inline-flex; align-items: center; gap: 0.3rem;
        padding: 0.18rem 0.55rem; border-radius: 999px;
        font-size: 0.7rem; font-weight: 700; margin-bottom: 0.6rem;
    }

    .stButton > button { border-radius: 9px; font-weight: 500; font-size: 0.75rem; }
    div[data-testid="stFileUploader"] {
        border-radius: 12px; background: rgba(255,255,255,0.02);
        border: 1px dashed rgba(124,110,255,0.35);
    }

    .preview-wrap {
        background: #10121e; border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px; padding: 1.2rem 1.4rem; margin-top: 1.2rem;
    }
    .error-box {
        background: rgba(255,92,122,0.08); border: 1px solid rgba(255,92,122,0.3);
        border-radius: 10px; padding: 0.7rem 0.9rem; color: #ffb3c0;
        font-size: 0.83rem; font-family: 'JetBrains Mono', monospace;
        white-space: pre-wrap; margin-top: 0.6rem;
    }
    .meta-row { font-size: 0.82rem; color: #9aa0b4; display: inline-block; margin-right: 1.3rem; }
    .meta-row b { color: #e6e8f0; }

    .table-count {
        display: inline-flex; align-items: center; gap: 0.3rem;
        padding: 0.25rem 0.6rem; border-radius: 8px;
        background: rgba(124,110,255,0.15);
        border: 1px solid rgba(124,110,255,0.3);
        color: #a78bfa; font-size: 0.75rem; font-weight: 600;
        margin-left: 0.5rem;
    }

    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-thumb { background: rgba(124,110,255,0.3); border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------------------------------
# API HELPERS
# --------------------------------------------------------------------------
def api_url(path: str) -> str:
    return f"{st.session_state.base_url.rstrip('/')}{path}"


def fetch_documents(force_refresh=False):
    """Fetch documents with caching."""
    if not force_refresh and st.session_state.documents_fetched_at:
        age = (datetime.now() - st.session_state.documents_fetched_at).total_seconds()
        if age < 60 and st.session_state.documents:
            return st.session_state.documents, None
    
    try:
        r = requests.get(api_url("/api/documents/"), timeout=8)
        r.raise_for_status()
        docs = r.json()
        st.session_state.documents = docs
        st.session_state.documents_fetched_at = datetime.now()
        return docs, None
    except requests.exceptions.ConnectionError:
        return None, "connection"
    except Exception as e:
        return None, f"other:{e}"


# Cached, but keyed on (doc_id, status) rather than a blind TTL: when a
# document's status changes (e.g. "processing" -> "ready"), the cache key
# changes and forces exactly one fresh fetch. Repeated clicks on the same
# doc with unchanged status are served instantly from cache instead of
# re-hitting the backend on every Streamlit rerun.
@st.cache_data(show_spinner=False)
def fetch_document_tables(doc_id: int, status: str):
    """Fetch table details via backend API (Approach B)."""
    try:
        response = requests.get(api_url(f"/api/documents/{doc_id}/tables"))
        if response.status_code == 200:
            return response.json()
        st.error(f"Failed to fetch tables: {response.status_code}")
        return []
    except Exception as e:
        st.error(f"API connection error: {e}")
        return []

def invalidate_cache():
    """Clear document cache."""
    st.session_state.documents = []
    st.session_state.documents_fetched_at = None


def upload_document(file):
    try:
        files = {"file": (file.name, file.getvalue(), file.type or "application/octet-stream")}
        r = requests.post(api_url("/api/documents/upload"), files=files, timeout=60)
        if r.status_code >= 400:
            try:
                detail = r.json().get("detail", r.text)
            except Exception:
                detail = r.text
            return None, detail
        return r.json(), None
    except requests.exceptions.ConnectionError:
        return None, "Backend unreachable."
    except Exception as e:
        return None, str(e)


def delete_document(doc_id: int):
    try:
        r = requests.delete(api_url(f"/api/documents/{doc_id}"), timeout=30)
        if r.status_code >= 400:
            try:
                detail = r.json().get("detail", r.text)
            except Exception:
                detail = r.text
            return None, detail
        return r.json(), None
    except Exception as e:
        return None, str(e)


def fmt_size(n):
    if n is None:
        return "-"
    for unit in ["B", "KB", "MB", "GB"]:
        if n < 1024:
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def fmt_date(iso_str):
    if not iso_str:
        return "-"
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%b %d, %Y · %H:%M")
    except Exception:
        return iso_str


# --------------------------------------------------------------------------
# TOP BAR
# --------------------------------------------------------------------------
top_l, top_r = st.columns([4, 1.3])
with top_l:
    st.markdown("""
    <div class="topbar">
        <div>
            <h1>🧠 RAG Pipeline</h1>
            <div class="sub">Document ingestion console</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
with top_r:
    st.markdown("<div style='height:0.15rem'></div>", unsafe_allow_html=True)
    if st.button("⬆️ Upload document", use_container_width=True, type="primary"):
        st.session_state.show_upload = not st.session_state.show_upload

if st.session_state.show_upload:
    with st.container():
        uploaded_file = st.file_uploader("Upload", type=["pdf", "docx", "txt"], label_visibility="collapsed")
        c1, c2 = st.columns([1, 5])
        with c1:
            if uploaded_file is not None and st.button("🚀 Upload now", type="primary"):
                with st.spinner("Uploading..."):
                    result, err = upload_document(uploaded_file)
                if err:
                    st.error(f"Upload failed: {err}")
                else:
                    st.success("Uploaded ✓")
                    st.session_state.show_upload = False
                    invalidate_cache()

# --------------------------------------------------------------------------
# LOAD DOCUMENTS
# --------------------------------------------------------------------------
documents, error = fetch_documents(force_refresh=st.session_state.needs_refresh)
st.session_state.needs_refresh = False

if error == "connection":
    st.markdown("""
    <div class="preview-wrap">
        <b>🔌 Backend unreachable.</b><br><br>
        1. Is <code>uvicorn main:app --reload</code> running?<br>
        2. Open <code>http://localhost:8000/docs</code> directly<br>
        3. Check CORS allows <code>http://localhost:8501</code>
    </div>
    """, unsafe_allow_html=True)
    with st.expander("⚙️ Backend URL"):
        st.session_state.base_url = st.text_input("Backend URL", value=st.session_state.base_url)
        if st.button("Retry"):
            invalidate_cache()
    st.stop()
elif error:
    st.error(f"Backend error: {error}")
    st.stop()

documents = documents or []

# Defensive guard: the /api/documents/ endpoint should return a flat list of
# document dicts. If the backend ever returns something malformed (e.g. a
# nested list), surface it clearly instead of crashing the whole app.
_bad_entries = [d for d in documents if not isinstance(d, dict)]
if _bad_entries:
    st.warning(
        f"⚠️ Backend returned {len(_bad_entries)} malformed document entr"
        f"{'y' if len(_bad_entries) == 1 else 'ies'} (expected a dict, got "
        f"{type(_bad_entries[0]).__name__}). Check get_all_documents() in "
        f"document_handler.py — it may be wrapping the result in an extra list."
    )
    documents = [d for d in documents if isinstance(d, dict)]

# --------------------------------------------------------------------------
# SEARCH / FILTER
# --------------------------------------------------------------------------
sc1, sc2 = st.columns([4, 1.3])
with sc1:
    search_term = st.text_input("Search", placeholder="🔍 Search documents...", label_visibility="collapsed")
with sc2:
    status_filter = st.selectbox("Status", ["All", "uploaded", "processing", "ready", "failed"], label_visibility="collapsed")

filtered = documents
if search_term:
    filtered = [d for d in filtered if search_term.lower() in d.get("original_filename", "").lower()]
if status_filter != "All":
    filtered = [d for d in filtered if d.get("status") == status_filter]

st.markdown(f"<p style='color:#7f8499; font-size:0.82rem; margin: 0.3rem 0 0.8rem 0;'>{len(filtered)} of {len(documents)} documents</p>", unsafe_allow_html=True)

# --------------------------------------------------------------------------
# GRID
# --------------------------------------------------------------------------
if not filtered:
    st.markdown('<div class="preview-wrap" style="text-align:center; color:#6b7086;">📭 No documents</div>', unsafe_allow_html=True)

COLS_PER_ROW = 4
for row_start in range(0, len(filtered), COLS_PER_ROW):
    row_docs = filtered[row_start:row_start + COLS_PER_ROW]
    cols = st.columns(COLS_PER_ROW)
    for col, doc in zip(cols, row_docs):
        doc_id = doc["id"]
        status = doc.get("status", "uploaded")
        s = STATUS_STYLE.get(status, STATUS_STYLE["uploaded"])
        icon = FILE_ICON.get(doc.get("file_type", "").lower(), "📄")
        is_selected = st.session_state.selected_doc_id == doc_id

        with col:
            # st.container(border=True) is a REAL DOM parent, so anything
            # written inside this `with` block (including the buttons below)
            # renders physically inside the card, not after it.
            with st.container(border=True):
                st.markdown(f"""
                    <div class="card-icon">{icon}</div>
                    <div class="card-name" title="{doc.get('original_filename','')}">{doc.get('original_filename','unknown')}</div>
                    <div class="card-meta">{doc.get('file_type','?').upper()} · {fmt_size(doc.get('file_size'))}</div>
                    <span class="status-pill" style="color:{s['color']}; background:{s['bg']};">{s['icon']} {status}</span>
                """, unsafe_allow_html=True)

                btn_col1, btn_col2 = st.columns(2)
                with btn_col1:
                    if st.button("ℹ️ Details", key=f"prev_{doc_id}", use_container_width=True):
                        st.session_state.selected_doc_id = None if is_selected else doc_id
                        st.rerun()
                with btn_col2:
                    if st.session_state.confirm_delete_id == doc_id:
                        if st.button("✅ Sure?", key=f"confirm_{doc_id}", use_container_width=True):
                            with st.spinner("Deleting..."):
                                result, err = delete_document(doc_id)
                            if err:
                                st.error(f"Delete failed: {err}")
                            else:
                                st.session_state.confirm_delete_id = None
                                if st.session_state.selected_doc_id == doc_id:
                                    st.session_state.selected_doc_id = None
                                invalidate_cache()
                                st.rerun()
                    else:
                        if st.button("🗑 Delete", key=f"del_{doc_id}", use_container_width=True):
                            st.session_state.confirm_delete_id = doc_id
                            st.rerun()

# --------------------------------------------------------------------------
# PREVIEW SECTION
# --------------------------------------------------------------------------
# Get selected document matching your Document schema
# (reuses `documents` already fetched above — no need to hit the API again)
selected = next(
    (d for d in documents if d.get("id") == st.session_state.selected_doc_id),
    None,
)

if selected:
    doc_id = selected["id"]
    file_type = selected.get("file_type", "").lower()

    # Native Streamlit Container (Replaces raw HTML grid wrapper)
    with st.container(border=True):

        # --- HEADER ROW ---
        hcol1, hcol2 = st.columns([5, 1])

        with hcol1:
            st.subheader(
                f"📄 {selected.get('original_filename', 'Untitled Document')}"
            )

            # Status Indicator
            status = selected.get("status", "uploaded")
            if status == "processed":
                st.success("Status: Ready / Processed")
            elif status == "failed":
                st.error("Status: Failed")
            else:
                st.info(f"Status: {status.title()}")

        with hcol2:
            # Native Streamlit Close Button works seamlessly inside st.container
            if st.button("✕ Close", use_container_width=True):
                st.session_state.selected_doc_id = None
                st.rerun()

        # Error Box if document processing failed
        if selected.get("status") == "failed" and selected.get("error_message"):
            st.error(f"❌ Error: {selected['error_message']}")

        # --- METRICS & DATA ROW ---
        # Fetch tables from API Endpoint
        tables = fetch_document_tables(doc_id, selected.get("status", ""))
        table_count = len(tables)

        mcol1, mcol2, mcol3, mcol4 = st.columns(4)
        mcol1.metric("File Size", fmt_size(selected.get("file_size")))
        mcol2.metric("Total Pages", selected.get("total_pages", 0))
        mcol3.metric("Detected Tables", table_count)
        mcol4.metric("File Type", file_type.upper() if file_type else "N/A")

        # Metadata Row
        st.caption(
            f"**Filename:** {selected.get('original_filename')} | "
            f"**Uploaded:** {fmt_date(selected.get('created_at'))} | "
            f"**Processed:** {fmt_date(selected.get('processed_at'))}"
        )

        st.divider()
