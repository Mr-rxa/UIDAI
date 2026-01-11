import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --------------------------------
# PAGE CONFIG
# --------------------------------
st.set_page_config(
    page_title="Aadhaar Coverage Gap Dashboard",
    layout="wide"
)

# --------------------------------
# LOAD & MERGE DATA
# --------------------------------
@st.cache_data
def load_data():
    files = [
        r"C:\Users\sharm\Downloads\UIDAI\api_data_aadhar_enrolment_0_500000.csv",
        r"C:\Users\sharm\Downloads\UIDAI\api_data_aadhar_enrolment_500000_1000000.csv",
        r"C:\Users\sharm\Downloads\UIDAI\api_data_aadhar_enrolment_1000000_1006029.csv"
    ]
    
    df_list = [pd.read_csv(f) for f in files]
    df = pd.concat(df_list, ignore_index=True)

    # Clean text columns
    df['state'] = df['state'].str.upper().str.strip()
    df['district'] = df['district'].str.upper().str.strip()

    # Create metrics
    df['child_enrolment'] = df['age_0_5'] + df['age_5_17']
    df['adult_enrolment'] = df['age_18_greater']
    df['coverage_gap'] = df['adult_enrolment'] - df['child_enrolment']

    # Aggregate district-wise
    district_df = df.groupby(
        ['state', 'district'], as_index=False
    )[['child_enrolment', 'adult_enrolment', 'coverage_gap']].sum()

    return district_df

df = load_data()

# --------------------------------
# TITLE
# --------------------------------
st.title("📊 Aadhaar Child Coverage Gap Dashboard")
st.markdown(
    """
    This dashboard highlights **districts where child Aadhaar enrolment (0–17) 
    is significantly lower than adult enrolment (18+)**.
    """
)

# --------------------------------
# STATE FILTER
# --------------------------------
state = st.selectbox(
    "Select State",
    ["All"] + sorted(df['state'].unique())
)

if state != "All":
    df = df[df['state'] == state]

# --------------------------------
# METRICS
# --------------------------------
col1, col2, col3 = st.columns(3)

col1.metric("Districts Analysed", df['district'].nunique())
col2.metric("Avg Coverage Gap", int(df['coverage_gap'].mean()))
col3.metric("Max Coverage Gap", int(df['coverage_gap'].max()))

st.divider()

# --------------------------------
# TOP GAP DISTRICTS
# --------------------------------
st.subheader("🚨 Districts with Highest Child–Adult Aadhaar Gap")

top_gap = df.sort_values(
    'coverage_gap', ascending=False
).head(10)

st.dataframe(
    top_gap[['state', 'district', 'coverage_gap']],
    use_container_width=True
)

# --------------------------------
# BAR PLOT
# --------------------------------
st.subheader("📉 Top 10 Coverage Gap Districts")

fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(
    data=top_gap,
    y='district',
    x='coverage_gap',
    palette='Reds_r',
    ax=ax
)

ax.set_xlabel("Coverage Gap (Adult − Child)")
ax.set_ylabel("District")
st.pyplot(fig)

st.divider()

# --------------------------------
# CHILD vs ADULT COMPARISON
# --------------------------------
st.subheader("👶🧑 Child vs Adult Aadhaar Enrolment")

compare_df = df[['district', 'child_enrolment', 'adult_enrolment']].head(10)
compare_df = compare_df.melt(
    id_vars='district',
    var_name='Category',
    value_name='Enrolment'
)

fig2, ax2 = plt.subplots(figsize=(8, 5))
sns.barplot(
    data=compare_df,
    x='district',
    y='Enrolment',
    hue='Category',
    ax=ax2
)

ax2.set_xticklabels(ax2.get_xticklabels(), rotation=45)
st.pyplot(fig2)

st.divider()

# --------------------------------
# DOWNLOAD
# --------------------------------
st.download_button(
    "📥 Download District Coverage Gap Report",
    df.to_csv(index=False),
    file_name="district_aadhaar_coverage_gap.csv"
)

st.caption("UIDAI Data Hackathon | Simple Coverage Gap Analysis")
