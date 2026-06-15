import streamlit as st
import pandas as pd
import altair as alt

# ══════════════════════════════════════════
# ԿԱՐԳԱՎՈՐՈՒՄՆԵՐ
# ══════════════════════════════════════════
st.set_page_config(layout="wide", page_title="Accept LLC - Interactive Dashboard")

DOC_ID   = "1FrtgAX2bce8yL3HT-VTVjmmPHZXRdxAefp0pSZUfXps"
SHEET_ID = "1BYJxyKrlCgAfLTVAr26YM5I6kCqplwLjNs0Q7j7BwFk"

SHEET_URL   = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid=1042108151"
TAB_IDS_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid=0"  # Tab_IDs sheet

# Hardcoded fallback — Apps Script-ից ստացված տվյալներ
TAB_MAPPING_FALLBACK = {
    "ID 1":  "t.1achlql3urxk",
    "ID 2":  "t.e9onfh8r11me",
    "ID 3":  "t.yf0xwrvjbrlp",
    "ID 4":  "t.x35newp46od8",
    "ID 5":  "t.ee0av2l1ku",
    "ID 6":  "t.2zux63yba30u",
    "ID 7":  "t.x2h091vvil1z",
    "ID 8":  "t.16kd6rboik2b",
    "ID 9":  "t.287q3gbo5gql",
    "ID 10": "t.y5w6kcjtxpt4",
    "ID 11": "t.3jj5usyj9o8p",
    "ID 12": "t.2xnrzh5r4x2z",
}

def get_scorecard_url(candidate_id):
    """ID-ի հիման վրա վերադարձնում է Google Doc tab preview URL.
    Sheet-ի ID column-ը կարող է լինել '10', 'ID 10', 'ID10' ձևով։
    """
    raw = str(candidate_id).strip()
    # Թվային մասը հանում ենք — "ID 10" → "10", "ID10" → "10", "10" → "10"
    num = raw.replace("ID", "").strip()
    # Փնտրում ենք "ID 10" ձևով
    key = f"ID {num}"
    tab_id = TAB_MAPPING_FALLBACK.get(key)
    if tab_id:
        return f"https://docs.google.com/document/d/{DOC_ID}/preview?tab={tab_id}"
    return None

# ══════════════════════════════════════════
# CSS
# ══════════════════════════════════════════
st.markdown("""
<style>
.block-container { padding-top: 1rem; padding-bottom: 1rem; }

h1 {
    font-size: 22px !important;
    font-weight: 700 !important;
    color: #6c757d !important;
    margin-bottom: 5px !important;
}
h3 {
    font-size: 20px !important;
    font-weight: 700 !important;
    color: #28a745 !important;
    margin-bottom: 10px !important;
}

[data-testid="stColumn"]:nth-of-type(2) {
    position: -webkit-sticky;
    position: sticky;
    top: 10px;
    align-self: start;
    z-index: 99;
}

/* Header բար */
.candidate-header {
    background: #f8f9fa;
    border: 1px solid #dee2e6;
    border-radius: 6px;
    padding: 8px 14px;
    margin-bottom: 8px;
    margin-top: 4px;
}

/* Հարցեր scroll բլոկ */
.qa-scroll-box {
    background: #ffffff;
    border: 1px dashed #ced4da;
    border-radius: 6px;
    padding: 10px 14px;
    height: 200px;
    overflow-y: auto;
    margin-bottom: 8px;
}

/* Scorecard iframe wrapper */
.scorecard-iframe-wrapper {
    width: 100%;
    height: 370px;
    border: 1px solid #dee2e6;
    border-radius: 6px;
    overflow: hidden;
    margin-bottom: 4px;
}
.scorecard-iframe-wrapper iframe {
    width: 100%;
    height: 100%;
    border: none;
}

/* QA ոճ */
.qa-row {
    display: flex;
    gap: 10px;
    padding: 6px 0;
    border-bottom: 1px dashed #e9ecef;
    font-size: 12.5px;
    line-height: 1.5;
}
.qa-num { min-width: 22px; font-weight: 700; color: #28a745; text-align: right; flex-shrink: 0; }
.qa-q   { color: #6c757d; font-weight: 600; display: block; }
.qa-a   { color: #111; font-weight: 700; display: block; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════
# ՏՎՅԱԼՆԵՐԻ ԲԵՌՆՈՒՄ
# ══════════════════════════════════════════
@st.cache_data(ttl=30)
def load_data(url):
    df = pd.read_csv(url)
    if 'ID' not in df.columns and len(df.columns) > 0:
        df.rename(columns={df.columns[0]: 'ID'}, inplace=True)
    df = df.fillna("—")
    return df

try:
    df = load_data(SHEET_URL)
except Exception as e:
    st.error(f"Չհաջողվեց կապվել Google Sheet-ին: {e}")
    st.stop()

questions = list(df.columns[3:])

# ══════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════
if "selected_q"    not in st.session_state:
    st.session_state.selected_q    = questions[0]
if "selected_a"    not in st.session_state:
    st.session_state.selected_a    = "Բոլորը"
if "last_click_id" not in st.session_state:
    st.session_state.last_click_id = df['ID'].iloc[0] if not df.empty else None

# ══════════════════════════════════════════
# LAYOUT
# ══════════════════════════════════════════
left_col, right_col = st.columns([11, 9])

# ──────────────────────────────────────────
# ԱՋ ՍՅՈՒՆԱԿ
# ──────────────────────────────────────────
with right_col:
    st.markdown("<h3>📝 Sales Interview Analytics — Scorecards</h3>", unsafe_allow_html=True)

    # Ֆիլտր
    if st.session_state.selected_a != "Բոլորը":
        filtered_df = df[df[st.session_state.selected_q] == st.session_state.selected_a]
    else:
        filtered_df = df

    id_list = list(filtered_df['ID'].dropna().unique())

    # Filter notification + Clear
    if st.session_state.selected_a != "Բոլորը":
        notif_col, clear_col = st.columns([5, 1])
        with notif_col:
            short_q = st.session_state.selected_q[:45] + ("..." if len(st.session_state.selected_q) > 45 else "")
            st.markdown(
                f'<div style="background:#e8f5e9;border:1px solid #28a745;border-radius:6px;'
                f'padding:6px 12px;font-size:13px;color:#155724;">'
                f'🔍 <b>{st.session_state.selected_a}</b> — <i>{short_q}</i></div>',
                unsafe_allow_html=True
            )
        with clear_col:
            if st.button("❌ Clear", key="clear_filter_btn"):
                st.session_state.selected_a    = "Բոլորը"
                st.session_state.last_click_id = df['ID'].iloc[0] if not df.empty else None
                st.rerun()

    # Dropdown
    if id_list:
        if st.session_state.last_click_id in id_list:
            default_index = id_list.index(st.session_state.last_click_id)
        else:
            default_index = 0
            st.session_state.last_click_id = id_list[0]

        selected_id = st.selectbox(
            "ID", id_list,
            index=default_index,
            label_visibility="collapsed"
        )
        st.session_state.last_click_id = selected_id
        candidate_row = df[df['ID'] == st.session_state.last_click_id].iloc[0]
    else:
        st.warning("Այս ֆիլտրով թեկնածու չի գտնվել։")
        candidate_row = None

    if candidate_row is not None:
        cid  = candidate_row.get("ID", "")
        name = candidate_row.get("NAME", "—")
        date = candidate_row.get("DATA", "—")

        # ── 1. Header բար
        st.markdown(
            f'<div class="candidate-header">'
            f'<span style="font-size:14px;font-weight:bold;color:#28a745;">📌 Թեկնածու #{cid}</span>'
            f'&nbsp;&nbsp;<span style="font-size:13px;color:#6c757d;font-weight:600;">{name}</span>'
            f'&nbsp;·&nbsp;<span style="font-size:12px;color:#adb5bd;">{date}</span>'
            f'</div>',
            unsafe_allow_html=True
        )

        # ── 2. Հարցեր + Պատասխաններ (scroll 200px)
        qa_html = ""
        for i, q in enumerate(questions, start=1):
            val = candidate_row.get(q, "—")
            qa_html += (
                f'<div class="qa-row">'
                f'<span class="qa-num">{i}.</span>'
                f'<div><span class="qa-q">{q}</span>'
                f'<span class="qa-a">➡️ {val}</span></div>'
                f'</div>'
            )
        st.markdown(f'<div class="qa-scroll-box">{qa_html}</div>', unsafe_allow_html=True)

        # ── 3. Scorecard — Google Doc tab (iframe)
        scorecard_url = get_scorecard_url(str(cid).strip())

        st.markdown(
            f'<div style="font-size:13px;font-weight:700;color:#6c757d;margin:2px 0 6px 0;">'
            f'📄 Scorecard — {name}</div>',
            unsafe_allow_html=True
        )

        if scorecard_url:
            st.markdown(
                f'<div class="scorecard-iframe-wrapper">'
                f'<iframe src="{scorecard_url}" allowfullscreen></iframe>'
                f'</div>',
                unsafe_allow_html=True
            )
        else:
            st.info(f"⚠️ ID {cid}-ի Scorecard tab-ը դեռ ավելացված չէ Google Doc-ում։")

# ──────────────────────────────────────────
# ՁԱԽ ՍՅՈՒՆԱԿ — Դիագրամներ
# ──────────────────────────────────────────
with left_col:
    st.markdown("<h1>Accept LLC — Automated Dashboard</h1>", unsafe_allow_html=True)
    st.caption(f"Բազայում ընդհանուր դիմորդների քանակը՝ {len(df)} հոգի")
    st.markdown("---")

    accept_colors = ['#6c757d', '#28a745', '#20c997', '#a3cfbb', '#adb5bd', '#ced4da', '#e9ecef']

    for idx, question in enumerate(questions):
        st.markdown(f"#### 📊 {question}")

        q_data = df[['ID', question]].copy()
        q_data = q_data[q_data[question] != "—"]
        if q_data.empty:
            st.warning("Պատասխաններ չկան։")
            continue

        summary = q_data[question].value_counts().reset_index()
        summary.columns = ['Պատասխան', 'Քանակ']
        summary['Տոկոս'] = (summary['Քանակ'] / summary['Քանակ'].sum() * 100).round(1)

        id_mapping = (
            q_data.groupby(question)['ID']
            .apply(lambda x: ', '.join(x.astype(str)))
            .reset_index()
        )
        id_mapping.columns = ['Պատասխան', 'ID_ներ']
        summary = summary.merge(id_mapping, on='Պատասխան')
        summary['Տոկոս_Տեքստ'] = summary['Տոկոս'].astype(str) + '%'

        click_select = alt.selection_point(fields=['Պատասխան'], name=f"select_{idx}")

        color_scale = alt.Color(
            "Պատասխան:N",
            scale=alt.Scale(range=accept_colors),
            legend=alt.Legend(title="Տարբերակներ", labelLimit=130, titleLimit=130)
        )

        base_chart = alt.Chart(summary).encode(
            theta=alt.Theta("Քանակ:Q", stack=True),
            color=color_scale,
            opacity=alt.condition(click_select, alt.value(1.0), alt.value(0.4)),
            tooltip=[
                alt.Tooltip('Պատասխան:N', title='Պատասխան'),
                alt.Tooltip('Քանակ:Q',    title='Քանակ'),
                alt.Tooltip('Տոկոս:Q',    title='Տոկոս', format='.1f'),
                alt.Tooltip('ID_ներ:N',   title='ID-ներ'),
            ]
        )

        pie_segments = base_chart.mark_arc(
            innerRadius=0, outerRadius=85,
            stroke="#fff", strokeWidth=1.5
        )
        pie_labels = base_chart.mark_text(
            radius=50, size=10, fill="white", fontWeight="bold"
        ).encode(text="Տոկոս_Տեքստ:N")

        final_chart = (pie_segments + pie_labels).add_params(click_select).properties(
            width=360, height=190,
            padding={"left": 10, "top": 10, "right": 10, "bottom": 10}
        ).configure_view(strokeWidth=0)

        event = st.altair_chart(final_chart, use_container_width=False, on_select="rerun")

        if event and 'selection' in event and event['selection']:
            for _, selected_rows in event['selection'].items():
                if selected_rows and isinstance(selected_rows[0], dict) and 'Պատասխան' in selected_rows[0]:
                    chosen_ans = selected_rows[0]['Պատասխան']
                    st.session_state.selected_q    = question
                    st.session_state.selected_a    = chosen_ans
                    matched_ids = q_data[q_data[question] == chosen_ans]['ID'].values
                    if len(matched_ids) > 0:
                        st.session_state.last_click_id = matched_ids[0]
                    st.rerun()

        st.markdown("<div style='margin-bottom:15px;'></div>", unsafe_allow_html=True)