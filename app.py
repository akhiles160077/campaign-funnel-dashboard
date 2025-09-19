import streamlit as st
import pandas as pd
from typing import Dict, List, Tuple, Set

st.set_page_config(
    page_title="Campaign Funnel Uploader",
    page_icon="📧",
    layout="wide",
)

# ---------- Styles ----------
st.markdown(
    """
    <style>
    .section-box { border: 1px solid #e6e6e6; border-radius: 12px; padding: 16px; background: #ffffff; }
    .campaign-box { border: 2px dashed #aac4ff; border-radius: 12px; padding: 16px; background: #f7faff; margin-bottom: 16px; }
    .metric-card { background: #f6f9ff; padding: 12px; border-radius: 10px; border: 1px solid #e0e7ff; }
    .warning-box { background: #fff8e1; border-left: 4px solid #ffb300; padding: 12px; border-radius: 8px; }
    .success-box { background: #e8f5e9; border-left: 4px solid #43a047; padding: 12px; border-radius: 8px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Helpers ----------
def read_user_ids(file) -> Set[str]:
    if file is None:
        return set()
    try:
        df = pd.read_csv(file)
        # try common column names, else use first column
        cols = [c for c in df.columns]
        user_col_candidates = [
            c for c in cols if str(c).strip().lower() in ["user_id", "userid", "id", "uid"]
        ]
        user_col = user_col_candidates[0] if user_col_candidates else cols[0]
        ids = (
            df[user_col]
            .astype(str)
            .str.strip()
            .replace({"nan": ""})
        )
        ids = [x for x in ids.tolist() if x != ""]
        return set(ids)
    except Exception:
        return set()

def read_tagging_data(file) -> Dict[str, str]:
    """Read tagging CSV and return dict mapping user_id to curriculum/subject tag"""
    if file is None:
        return {}
    try:
        df = pd.read_csv(file)
        cols = [c for c in df.columns]
        
        # Find user_id column - prioritize exact match for user_id
        user_col_candidates = [
            c for c in cols if str(c).strip().lower() in ["user_id", "userid", "id", "uid"]
        ]
        user_col = user_col_candidates[0] if user_col_candidates else cols[0]
        
        # Find tag/curriculum column - prioritize curriculum_sub_tagging
        tag_col_candidates = [
            c for c in cols if str(c).strip().lower() in [
                "curriculum_sub_tagging", "curriculum", "tag", "subject", "subject_line", "category"
            ]
        ]
        tag_col = tag_col_candidates[0] if tag_col_candidates else (cols[1] if len(cols) > 1 else cols[0])
        
        # Clean and create mapping
        df_clean = df[[user_col, tag_col]].copy()
        df_clean[user_col] = df_clean[user_col].astype(str).str.strip()
        df_clean[tag_col] = df_clean[tag_col].astype(str).str.strip()
        
        # Remove rows where user_id is empty/nan
        df_clean = df_clean[df_clean[user_col] != "nan"]
        df_clean = df_clean[df_clean[user_col] != ""]
        
        return dict(zip(df_clean[user_col], df_clean[tag_col]))
    except Exception as e:
        st.error(f"Error reading tagging data: {e}")
        return {}

def compute_funnel_with_tags(sent_ids: Set[str], open_ids: Set[str], click_ids: Set[str], tagging_data: Dict[str, str]):
    total_sent = len(sent_ids)
    total_open = len(open_ids & sent_ids) if sent_ids else len(open_ids)
    total_click = len(click_ids & sent_ids) if sent_ids else len(click_ids)

    # Rates based on sent as denominator if available
    def pct(n, d):
        return 0.0 if d == 0 else round(100.0 * n / d, 2)

    open_rate = pct(total_open, total_sent if total_sent > 0 else total_open)
    click_rate = pct(total_click, total_sent if total_sent > 0 else total_click)
    ctor = pct(total_click, total_open) if total_open > 0 else 0.0

    # Calculate tag distributions
    def get_tag_distribution(user_ids: Set[str]) -> Dict[str, int]:
        if not tagging_data:
            return {}
        
        tag_counts = {}
        for user_id in user_ids:
            tag = tagging_data.get(user_id, "Untagged")
            if tag == "nan" or tag == "":
                tag = "Untagged"
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
        return tag_counts

    # Get tag distributions - sent_tags should show ALL sent users by tag
    sent_tags = get_tag_distribution(sent_ids)
    
    # For open and click, we want users who both (sent AND opened/clicked) 
    actual_open_ids = open_ids & sent_ids if sent_ids else open_ids
    actual_click_ids = click_ids & sent_ids if sent_ids else click_ids
    
    open_tags = get_tag_distribution(actual_open_ids)
    click_tags = get_tag_distribution(actual_click_ids)

    return {
        "sent": total_sent,
        "open": total_open,
        "click": total_click,
        "open_rate": open_rate,
        "click_rate": click_rate,
        "ctor": ctor,
        "sent_tags": sent_tags,
        "open_tags": open_tags,
        "click_tags": click_tags,
    }

# ---------- State ----------
if "campaign_count" not in st.session_state:
    st.session_state.campaign_count = 4

st.title("📧 Campaign Funnel Uploader")
st.caption("Upload per-campaign CSVs of user IDs for Sent, Open, Click, and Curriculum Tagging. Name each campaign and see conversion rates with tag distributions.")

with st.sidebar:
    st.header("Settings")
    st.session_state.campaign_count = st.slider("Number of campaigns", 1, 8, st.session_state.campaign_count)
    st.write("**CSV Requirements:**")
    st.write("• Sent/Open/Click CSVs: Must contain user_id column")
    st.write("• Tagging CSV: Must contain 'user_id' and 'curriculum_sub_tagging' columns")
    st.write("• Tagging values: 'curriculum' vs 'non curriculum'")

# ---------- Campaign Blocks ----------
campaign_results: List[Tuple[str, Dict]] = []

cols = st.columns(2)
for idx in range(st.session_state.campaign_count):
    col = cols[idx % 2]
    with col:
        with st.expander(f"Campaign {idx + 1}", expanded=True):
            st.markdown('<div class="campaign-box">', unsafe_allow_html=True)
            name = st.text_input("Campaign Name", key=f"name_{idx}", placeholder=f"Campaign {idx + 1}")
            
            # File uploaders in 2x2 grid
            upload_cols = st.columns(2)
            with upload_cols[0]:
                sent_file = st.file_uploader("📤 Sent CSV", type="csv", key=f"sent_{idx}")
                open_file = st.file_uploader("📧 Open CSV", type="csv", key=f"open_{idx}")
            with upload_cols[1]:
                click_file = st.file_uploader("🖱️ Click CSV", type="csv", key=f"click_{idx}")
                tagging_file = st.file_uploader("🏷️ Tagging CSV", type="csv", key=f"tagging_{idx}")

            sent_ids = read_user_ids(sent_file)
            open_ids = read_user_ids(open_file)
            click_ids = read_user_ids(click_file)
            tagging_data = read_tagging_data(tagging_file)

            # Warnings
            if (open_ids - sent_ids):
                st.markdown('<div class="warning-box">⚠️ Some opens not in sent. They will be excluded from rates based on sent.</div>', unsafe_allow_html=True)
            if (click_ids - sent_ids):
                st.markdown('<div class="warning-box">⚠️ Some clicks not in sent. They will be excluded from rates based on sent.</div>', unsafe_allow_html=True)
            if tagging_data and sent_ids:
                tagged_users = set(tagging_data.keys())
                untagged_count = len(sent_ids - tagged_users)
                tagged_count = len(sent_ids & tagged_users)
                if untagged_count > 0:
                    st.markdown(f'<div class="warning-box">ℹ️ {tagged_count} users tagged, {untagged_count} users in sent list have no tagging data (will show as "Untagged")</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="success-box">✅ All {tagged_count} sent users have tagging data!</div>', unsafe_allow_html=True)
            elif tagging_data:
                st.markdown(f'<div class="warning-box">ℹ️ Tagging file loaded with {len(tagging_data)} users, but no sent data to match against</div>', unsafe_allow_html=True)

            m = compute_funnel_with_tags(sent_ids, open_ids, click_ids, tagging_data)
            
            # Main metrics
            mcols = st.columns(6)
            mcols[0].markdown(f"<div class='metric-card'><b>Sent</b><br>{m['sent']:,}</div>", unsafe_allow_html=True)
            mcols[1].markdown(f"<div class='metric-card'><b>Open</b><br>{m['open']:,}</div>", unsafe_allow_html=True)
            mcols[2].markdown(f"<div class='metric-card'><b>Click</b><br>{m['click']:,}</div>", unsafe_allow_html=True)
            mcols[3].markdown(f"<div class='metric-card'><b>Open Rate</b><br>{m['open_rate']}%</div>", unsafe_allow_html=True)
            mcols[4].markdown(f"<div class='metric-card'><b>Click Rate</b><br>{m['click_rate']}%</div>", unsafe_allow_html=True)
            mcols[5].markdown(f"<div class='metric-card'><b>CTOR</b><br>{m['ctor']}%</div>", unsafe_allow_html=True)

            # Tag distributions
            if tagging_data and any([m['sent_tags'], m['open_tags'], m['click_tags']]):
                st.markdown("**📊 Curriculum/Subject Distribution:**")
                
                # Get all unique tags
                all_tags = set()
                all_tags.update(m['sent_tags'].keys())
                all_tags.update(m['open_tags'].keys())
                all_tags.update(m['click_tags'].keys())
                
                if all_tags:
                    tag_df_rows = []
                    for tag in sorted(all_tags):
                        sent_count = m['sent_tags'].get(tag, 0)
                        open_count = m['open_tags'].get(tag, 0)
                        click_count = m['click_tags'].get(tag, 0)
                        
                        # Calculate rates for this tag
                        tag_open_rate = round(100.0 * open_count / sent_count, 2) if sent_count > 0 else 0.0
                        tag_click_rate = round(100.0 * click_count / sent_count, 2) if sent_count > 0 else 0.0
                        tag_ctor = round(100.0 * click_count / open_count, 2) if open_count > 0 else 0.0
                        
                        tag_df_rows.append({
                            "Tag": tag,
                            "Sent": sent_count,
                            "Open": open_count,
                            "Click": click_count,
                            "Open%": tag_open_rate,
                            "Click%": tag_click_rate,
                            "CTOR%": tag_ctor,
                        })
                    
                    tag_df = pd.DataFrame(tag_df_rows)
                    st.dataframe(tag_df, width="stretch", height=min(200, 35 * len(tag_df_rows) + 35))

            st.markdown('</div>', unsafe_allow_html=True)

            campaign_results.append((name or f"Campaign {idx + 1}", m))

# ---------- Overview ----------
st.markdown("---")
st.subheader("📈 Campaign Overview")

if campaign_results:
    df_rows = []
    for name, m in campaign_results:
        df_rows.append({
            "Campaign": name,
            "Sent": m["sent"],
            "Open": m["open"],
            "Click": m["click"],
            "Open Rate %": m["open_rate"],
            "Click Rate %": m["click_rate"],
            "CTOR %": m["ctor"],
        })
    overview_df = pd.DataFrame(df_rows)
    st.dataframe(overview_df, width="stretch")

    # Aggregate tag analysis
    has_tags = any(m.get('sent_tags') for _, m in campaign_results)
    if has_tags:
        st.markdown("---")
        st.subheader("🏷️ Aggregated Tag Performance")
        
        # Combine all tag data across campaigns
        combined_tags = {}
        for name, m in campaign_results:
            if not m.get('sent_tags'):
                continue
                
            for tag in m['sent_tags'].keys():
                if tag not in combined_tags:
                    combined_tags[tag] = {"sent": 0, "open": 0, "click": 0}
                
                combined_tags[tag]["sent"] += m['sent_tags'].get(tag, 0)
                combined_tags[tag]["open"] += m['open_tags'].get(tag, 0)
                combined_tags[tag]["click"] += m['click_tags'].get(tag, 0)
        
        if combined_tags:
            agg_rows = []
            for tag, counts in combined_tags.items():
                open_rate = round(100.0 * counts["open"] / counts["sent"], 2) if counts["sent"] > 0 else 0.0
                click_rate = round(100.0 * counts["click"] / counts["sent"], 2) if counts["sent"] > 0 else 0.0
                ctor = round(100.0 * counts["click"] / counts["open"], 2) if counts["open"] > 0 else 0.0
                
                agg_rows.append({
                    "Curriculum/Subject": tag,
                    "Total Sent": counts["sent"],
                    "Total Open": counts["open"],
                    "Total Click": counts["click"],
                    "Open Rate %": open_rate,
                    "Click Rate %": click_rate,
                    "CTOR %": ctor,
                })
            
            agg_df = pd.DataFrame(agg_rows)
            st.dataframe(agg_df, width="stretch")

    # Tips
    if not overview_df.empty:
        st.markdown("<div class='success-box'><b>💡 Tips:</b> Sort columns to compare campaigns. Higher CTOR means more clicks per open. Use tag distributions to identify best-performing curriculum/subjects.</div>", unsafe_allow_html=True) 