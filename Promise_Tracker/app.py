import json
import html
from pathlib import Path
from datetime import datetime, date
import streamlit as st

st.set_page_config(
    page_title="Promise Tracker",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# Paths and storage
# =====================================================

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
COMMITMENTS_FILE = DATA_DIR / "commitments.json"
HISTORY_FILE = DATA_DIR / "history.json"

DATA_DIR.mkdir(exist_ok=True)

def load_json(path, default):
    if not path.exists():
        return default
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, type(default)) else default
    except (OSError, json.JSONDecodeError):
        return default

def save_json(path, data):
    DATA_DIR.mkdir(exist_ok=True)
    temp_path = path.with_suffix(".tmp")
    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)
    temp_path.replace(path)

def load_commitments():
    return load_json(COMMITMENTS_FILE, [])

def load_history():
    return load_json(HISTORY_FILE, [])

def parse_deadline(value):
    """Only parse explicit numeric dates; do not guess natural-language dates."""
    if not value:
        return None
    value = str(value).strip()
    formats = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d")
    for fmt in formats:
        try:
            return datetime.strptime(value[:10], fmt).date()
        except ValueError:
            continue
    return None

def effective_status(item):
    status = item.get("status", "Pending")
    due = parse_deadline(item.get("deadline"))
    if status != "Completed" and due and due < date.today():
        return "Overdue"
    return status

def status_label(status):
    return {
        "Pending": "قيد التنفيذ",
        "Completed": "مكتملة",
        "Overdue": "متأخرة"
    }.get(status, "قيد التنفيذ")

def category_label(category):
    return {
        "clear_commitment": "التزام واضح",
        "commitment_no_deadline": "التزام دون موعد",
        "request_to_me_pending": "طلب بانتظار التنفيذ",
        "conditional": "التزام مشروط",
        "shared_task": "مهمة مشتركة",
        "other_person_only": "التزام على الطرف الآخر",
        "no_commitment": "لا يوجد التزام",
        "ambiguous": "نتيجة غير مؤكدة"
    }.get(category, category or "غير محدد")

def safe_text(value, fallback="غير محدد"):
    return html.escape(str(value)) if value not in (None, "") else fallback

# =====================================================
# Styling
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;600;700;800&display=swap');

:root {
    --primary: #0997A2;
    --primary-dark: #097F8B;
    --ice-teal: #A2DBDC;
    --light-cyan: #71CCD6;
    --ocean: #48AFBF;
    --purple: #615C98;
    --background: #F7FAFB;
    --text: #26364A;
    --muted: #7D8999;
}

html, body, [class*="css"], [data-testid="stApp"] {
    font-family: 'Tajawal', sans-serif;
    direction: rtl;
}

/* Preserve Streamlit's built-in icon font */
[data-testid="stIconMaterial"],
.material-symbols-rounded,
.material-symbols-outlined {
    font-family: 'Material Symbols Rounded' !important;
    font-weight: normal !important;
    font-style: normal !important;
}
}
[data-testid="stAppViewContainer"] { background: var(--background); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] {
    direction: rtl;
    text-align: right;
    background: #FFFFFF;
    border-left: 1px solid #E8EFF1;
}
[data-testid="stSidebar"] * { font-family: 'Tajawal', sans-serif; }
[data-testid="stSidebar"] hr { border-color: #E8EFF1; margin: 1.4rem 0; }
.main .block-container { padding: 2.2rem 3rem; max-width: 1500px; }
h1, h2, h3, p, label { color: var(--text); }
h1 { font-weight: 800; font-size: 2.15rem; margin-bottom: .4rem; }
h2, h3 { font-weight: 700; }
p { line-height: 1.8; }
.sidebar-title { color: var(--text); font-size: 1.5rem; font-weight: 800; }
.sidebar-description { color: var(--muted); font-size: .9rem; line-height: 1.7; }
[data-testid="stRadio"] label { color: var(--text); font-size: 1rem; }
.stButton > button {
    background: var(--primary);
    color: white;
    border: none;
    border-radius: 10px;
    padding: .62rem 1.2rem;
    font-family: 'Tajawal', sans-serif;
    font-weight: 600;
}
.stButton > button:hover { background: var(--primary-dark); color: white; border: none; }
.welcome-text { color: var(--muted); font-size: 1rem; margin: .5rem 0 1.8rem; }
.stat-card {
    background: white; border: 1px solid #E8EFF1; border-radius: 16px;
    padding: 1.2rem 1.35rem; min-height: 118px;
    box-shadow: 0 3px 12px rgba(38,54,74,.035);
    text-align: right; position: relative; overflow: hidden;
}
.stat-card:before {
    content: ""; position: absolute; right: 0; top: 0; bottom: 0;
    width: 5px; background: var(--card-color);
}
.stat-label { color: #647386; font-size: .95rem; font-weight: 600; margin-bottom: .7rem; }
.stat-value { color: var(--text); font-size: 2rem; font-weight: 800; }
.stat-total { --card-color: #0997A2; }
.stat-pending { --card-color: #48AFBF; }
.stat-completed { --card-color: #71CCD6; }
.stat-overdue { --card-color: #615C98; }
.section-title { font-size: 1.3rem; font-weight: 800; color: var(--text); margin: 2rem 0 1rem; }
.empty-state {
    background: white; border: 1px dashed #C9D9DE; border-radius: 16px;
    padding: 1.8rem; text-align: center; color: var(--muted);
}
.item-card {
    background: white; border: 1px solid #E8EFF1; border-radius: 15px;
    padding: 1.1rem 1.3rem; margin: .5rem 0 1rem;
    box-shadow: 0 3px 12px rgba(38,54,74,.03);
}
.item-title { color: #26364A; font-size: 1.08rem; font-weight: 700; margin-bottom: .55rem; }
.item-meta { color: #718093; font-size: .9rem; line-height: 1.9; }
.pill {
    display: inline-block; padding: .22rem .7rem; border-radius: 20px;
    font-size: .82rem; font-weight: 700; margin-bottom: .5rem;
}
.pill-pending { color: #087F8B; background: #E3F5F5; }
.pill-completed { color: #28765B; background: #E6F4ED; }
.pill-overdue { color: #615C98; background: #EFEDF8; }
div[data-testid="stTextArea"] textarea { direction: auto; text-align: right; }
@media (max-width: 768px) {
    .main .block-container { padding: 1.2rem .9rem; }
    h1 { font-size: 1.75rem; }
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# Sidebar
# =====================================================

st.sidebar.markdown('<div class="sidebar-title">Promise Tracker</div>', unsafe_allow_html=True)
st.sidebar.markdown(
    '<div class="sidebar-description">حوّل المحادثات اليومية إلى التزامات قابلة للتنفيذ</div>',
    unsafe_allow_html=True
)
st.sidebar.divider()

pages = ["لوحة التحكم", "تحليل محادثة", "التزاماتي", "سجل المحادثات", "الإعدادات"]
if "selected_page" not in st.session_state:
    st.session_state["selected_page"] = "لوحة التحكم"

def go_to_analyze():
    st.session_state["selected_page"] = "تحليل محادثة"

selected_page = st.sidebar.radio("القائمة الرئيسية", pages, key="selected_page")
st.sidebar.divider()
st.sidebar.caption("Promise Tracker")

# Load latest data each rerun
commitments = load_commitments()
history = load_history()

# =====================================================
# Dashboard
# =====================================================

if selected_page == "لوحة التحكم":
    st.title("لوحة التحكم")
    st.markdown(
        '<div class="welcome-text">مرحباً بك في Promise Tracker. تابع التزاماتك ومهامك المستخرجة من المحادثات.</div>',
        unsafe_allow_html=True
    )

    statuses = [effective_status(item) for item in commitments]
    counts = {
        "total": len(commitments),
        "pending": statuses.count("Pending"),
        "completed": statuses.count("Completed"),
        "overdue": statuses.count("Overdue")
    }

    cols = st.columns(4)
    stats = [
        (cols[0], "إجمالي الالتزامات", counts["total"], "stat-total"),
        (cols[1], "قيد التنفيذ", counts["pending"], "stat-pending"),
        (cols[2], "مكتملة", counts["completed"], "stat-completed"),
        (cols[3], "متأخرة", counts["overdue"], "stat-overdue")
    ]
    for col, label, value, css_class in stats:
        with col:
            st.markdown(
                f'<div class="stat-card {css_class}"><div class="stat-label">{label}</div>'
                f'<div class="stat-value">{value}</div></div>',
                unsafe_allow_html=True
            )

    st.markdown('<div class="section-title">أحدث الالتزامات</div>', unsafe_allow_html=True)
    recent = sorted(commitments, key=lambda x: x.get("created_at", ""), reverse=True)[:5]
    if not recent:
        st.markdown('<div class="empty-state">لا توجد التزامات محفوظة حتى الآن.</div>', unsafe_allow_html=True)
    else:
        for item in recent:
            status = effective_status(item)
            pill_class = {"Pending": "pill-pending", "Completed": "pill-completed", "Overdue": "pill-overdue"}.get(status, "pill-pending")
            st.markdown(
                f'<div class="item-card"><span class="pill {pill_class}">{status_label(status)}</span>'
                f'<div class="item-title">{safe_text(item.get("action"))}</div>'
                f'<div class="item-meta">الموعد: {safe_text(item.get("deadline"), "غير محدد")} '
                f'| المسؤول: {safe_text(item.get("owner"))}</div></div>',
                unsafe_allow_html=True
            )

    st.button("تحليل محادثة جديدة", on_click=go_to_analyze)

# =====================================================
# Analyze Conversation
# =====================================================

elif selected_page == "تحليل محادثة":
    st.title("تحليل محادثة")
    st.markdown(
        '<div class="welcome-text">أدخل المحادثة وسيقوم النظام باستخراج الالتزامات والمهام التي تقع على عاتقك.</div>',
        unsafe_allow_html=True
    )

    conversation = st.text_area(
        "نص المحادثة",
        placeholder="الصق المحادثة هنا...",
        height=260,
        key="conversation_input"
    )
    st.caption("يدعم النظام المحادثات باللغة العربية والإنجليزية والمحادثات المختلطة.")

    if st.button("تحليل المحادثة", type="primary"):
        if not conversation.strip():
            st.warning("يرجى إدخال نص المحادثة أولاً.")
        else:
            try:
                from src.gemini_extractor import extract_commitment
                with st.spinner("جارٍ تحليل المحادثة..."):
                    result = extract_commitment(conversation)

                if not isinstance(result, dict):
                    raise ValueError("استجابة النموذج ليست بصيغة صحيحة.")

                st.session_state["analysis_result"] = result
                st.session_state["analyzed_conversation"] = conversation
                st.session_state["saved_analysis_id"] = None

                history = load_history()
                history_record = {
                    "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
                    "conversation": conversation,
                    "result": result,
                    "created_at": datetime.now().isoformat()
                }
                history.append(history_record)
                save_json(HISTORY_FILE, history)
                st.session_state["current_history_id"] = history_record["id"]

            except Exception as exc:
                st.error(f"تعذر تحليل المحادثة: {exc}")

    if st.session_state.get("analysis_result"):
        result = st.session_state["analysis_result"]
        category = result.get("category")
        excluded_categories = {"other_person_only", "no_commitment", "ambiguous"}

        st.divider()
        st.subheader("نتيجة التحليل")
        st.markdown(f"**تصنيف المحادثة:** {category_label(category)}")

        if category in excluded_categories:
            messages = {
                "other_person_only": "الالتزام يقع على الطرف الآخر، وليس عليك.",
                "no_commitment": "لم يتم العثور على التزام واضح.",
                "ambiguous": "لم يتمكن النظام من تحديد الالتزام أو المسؤول عنه بوضوح."
            }
            st.info(messages.get(category, "لا يوجد التزام قابل للحفظ."))
        else:
            st.markdown("### تفاصيل الالتزام")
            st.markdown(f"**المهمة:** {safe_text(result.get('action'))}")
            st.markdown(f"**المسؤول:** {safe_text(result.get('owner'))}")
            st.markdown(f"**الموعد:** {safe_text(result.get('deadline'))}")
            st.markdown(f"**الشرط:** {safe_text(result.get('condition'), 'لا يوجد')}")

            if st.session_state.get("saved_analysis_id"):
                st.success("تم حفظ هذا الالتزام بالفعل.")
            elif st.button("حفظ الالتزام", key="save_commitment"):
                commitments = load_commitments()
                history_id = st.session_state.get("current_history_id")
                duplicate = any(
                    item.get("source_history_id") == history_id
                    for item in commitments
                )
                if duplicate:
                    st.session_state["saved_analysis_id"] = history_id
                    st.info("هذا الالتزام محفوظ مسبقاً.")
                else:
                    new_item = {
                        "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
                        "source_history_id": history_id,
                        "category": result.get("category"),
                        "owner": result.get("owner"),
                        "action": result.get("action"),
                        "deadline": result.get("deadline"),
                        "condition": result.get("condition"),
                        "status": "Pending",
                        "conversation": st.session_state.get("analyzed_conversation", ""),
                        "created_at": datetime.now().isoformat()
                    }
                    commitments.append(new_item)
                    save_json(COMMITMENTS_FILE, commitments)
                    st.session_state["saved_analysis_id"] = new_item["id"]
                    st.success("تم حفظ الالتزام بنجاح.")

# =====================================================
# My Commitments
# =====================================================

elif selected_page == "التزاماتي":
    st.title("التزاماتي")
    st.markdown('<div class="welcome-text">استعرض التزاماتك وابحث عنها وحدّث حالتها أو تفاصيلها.</div>', unsafe_allow_html=True)

    commitments = load_commitments()
    search_text = st.text_input("ابحث عن التزام", placeholder="اكتب جزءاً من وصف المهمة...")
    filter_choice = st.selectbox(
        "تصفية حسب الحالة",
        ["الكل", "قيد التنفيذ", "مكتملة", "متأخرة"]
    )
    sort_choice = st.selectbox("ترتيب الالتزامات", ["الأحدث أولاً", "الأقرب موعداً"])

    filtered = []
    status_map = {"قيد التنفيذ": "Pending", "مكتملة": "Completed", "متأخرة": "Overdue"}
    for item in commitments:
        current_status = effective_status(item)
        matches_status = filter_choice == "الكل" or current_status == status_map[filter_choice]
        haystack = " ".join(str(item.get(k, "")) for k in ("action", "conversation", "owner"))
        matches_search = search_text.strip().casefold() in haystack.casefold()
        if matches_status and matches_search:
            filtered.append(item)

    if sort_choice == "الأحدث أولاً":
        filtered.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    else:
        filtered.sort(key=lambda x: parse_deadline(x.get("deadline")) or date.max)

    if not filtered:
        st.markdown('<div class="empty-state">لا توجد التزامات تطابق خيارات البحث والتصفية.</div>', unsafe_allow_html=True)

    for item in filtered:
        item_id = item.get("id")
        current_status = effective_status(item)
        pill_class = {"Pending": "pill-pending", "Completed": "pill-completed", "Overdue": "pill-overdue"}.get(current_status, "pill-pending")

        st.markdown(
            f'<div class="item-card"><span class="pill {pill_class}">{status_label(current_status)}</span>'
            f'<div class="item-title">{safe_text(item.get("action"))}</div>'
            f'<div class="item-meta">المسؤول: {safe_text(item.get("owner"))} '
            f'| الموعد: {safe_text(item.get("deadline"), "غير محدد")}<br>'
            f'الشرط: {safe_text(item.get("condition"), "لا يوجد")}<br>'
            f'التصنيف: {category_label(item.get("category"))}</div></div>',
            unsafe_allow_html=True
        )

        with st.expander("تعديل الالتزام أو إدارته", expanded=False):
            with st.form(f"edit_form_{item_id}"):
                new_action = st.text_input("وصف المهمة", value=item.get("action") or "")
                new_owner = st.text_input("المسؤول", value=item.get("owner") or "")
                new_deadline = st.text_input("الموعد", value=item.get("deadline") or "", help="أدخل الموعد كما ورد أو تاريخاً بصيغة YYYY-MM-DD.")
                new_condition = st.text_input("الشرط", value=item.get("condition") or "")
                status_options = ["Pending", "Completed"]
                current_saved_status = item.get("status", "Pending")
                default_status_index = 1 if current_saved_status == "Completed" else 0
                new_status = st.selectbox(
                    "الحالة",
                    status_options,
                    index=default_status_index,
                    format_func=lambda value: "مكتملة" if value == "Completed" else "قيد التنفيذ"
                )
                save_changes = st.form_submit_button("حفظ التعديلات")

            if save_changes:
                latest = load_commitments()
                for record in latest:
                    if record.get("id") == item_id:
                        record["action"] = new_action.strip()
                        record["owner"] = new_owner.strip()
                        record["deadline"] = new_deadline.strip() or None
                        record["condition"] = new_condition.strip() or None
                        record["status"] = new_status
                        record["updated_at"] = datetime.now().isoformat()
                        break
                save_json(COMMITMENTS_FILE, latest)
                st.success("تم تحديث الالتزام.")
                st.rerun()

            confirm_delete = st.checkbox("تأكيد حذف هذا الالتزام", key=f"confirm_delete_{item_id}")
            if st.button("حذف الالتزام", key=f"delete_{item_id}", disabled=not confirm_delete):
                latest = [record for record in load_commitments() if record.get("id") != item_id]
                save_json(COMMITMENTS_FILE, latest)
                st.success("تم حذف الالتزام.")
                st.rerun()

# =====================================================
# Conversation History
# =====================================================

elif selected_page == "سجل المحادثات":
    st.title("سجل المحادثات")
    st.markdown('<div class="welcome-text">جميع المحادثات التي حللها النظام ونتائج تصنيفها.</div>', unsafe_allow_html=True)

    history = load_history()
    if not history:
        st.markdown('<div class="empty-state">لا يوجد سجل محادثات حتى الآن.</div>', unsafe_allow_html=True)
    else:
        history.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        for record in history:
            result = record.get("result", {})
            created = record.get("created_at", "")[:16].replace("T", " ")
            with st.expander(f'{category_label(result.get("category"))} — {created}'):
                st.markdown("**نص المحادثة**")
                st.text_area(
                    "المحادثة",
                    value=record.get("conversation", ""),
                    height=150,
                    disabled=True,
                    key=f'history_text_{record.get("id")}'
                )
                st.markdown("**نتيجة التحليل**")
                st.write(f"التصنيف: {category_label(result.get('category'))}")
                st.write(f"المهمة: {result.get('action') or 'غير محددة'}")
                st.write(f"المسؤول: {result.get('owner') or 'غير محدد'}")
                st.write(f"الموعد: {result.get('deadline') or 'غير محدد'}")
                st.write(f"الشرط: {result.get('condition') or 'لا يوجد'}")

# =====================================================
# Settings
# =====================================================

elif selected_page == "الإعدادات":
    st.title("الإعدادات")
    st.markdown('<div class="welcome-text">إدارة بيانات التطبيق وتفضيلاته.</div>', unsafe_allow_html=True)

    st.subheader("تنسيق التاريخ")
    date_format_choice = st.selectbox(
        "طريقة عرض التاريخ",
        ["YYYY-MM-DD", "DD/MM/YYYY"],
        key="date_format_setting"
    )
    st.caption("يُحفظ الموعد كما أدخلته أو كما استخرجه النموذج؛ هذا الخيار لتفضيل العرض مستقبلاً.")

    st.divider()
    st.subheader("إدارة البيانات")

    with st.expander("مسح سجل المحادثات"):
        st.warning("سيؤدي ذلك إلى حذف جميع المحادثات ونتائج تحليلها من سجل التطبيق.")
        clear_history = st.checkbox("أؤكد مسح سجل المحادثات", key="confirm_clear_history")
        if st.button("مسح سجل المحادثات", disabled=not clear_history, key="clear_history_button"):
            save_json(HISTORY_FILE, [])
            st.success("تم مسح سجل المحادثات.")
            st.rerun()

    with st.expander("مسح جميع الالتزامات"):
        st.warning("سيؤدي ذلك إلى حذف جميع الالتزامات المحفوظة نهائياً.")
        clear_commitments = st.checkbox("أؤكد مسح جميع الالتزامات", key="confirm_clear_commitments")
        if st.button("مسح جميع الالتزامات", disabled=not clear_commitments, key="clear_commitments_button"):
            save_json(COMMITMENTS_FILE, [])
            st.success("تم مسح جميع الالتزامات.")
            st.rerun()

    st.divider()
    st.caption("Promise Tracker")
