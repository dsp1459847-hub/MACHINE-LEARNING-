import streamlit as st
import pandas as pd
from collections import Counter
import datetime

# --- 1. पेज स्टाइलिंग ---
st.set_page_config(page_title="MAYA AI: Pure Maths", layout="wide")
st.markdown("<h1 style='text-align: center; color: #1a73e8;'>📊 MAYA AI: Gap & Frequency Logic</h1>", unsafe_allow_html=True)

# --- 2. डेटा प्रोसेसिंग ---
def process_excel_data(df, shift_columns):
    temp_list = []
    for index, row in df.iterrows():
        try:
            dt = pd.to_datetime(row.iloc[1]).date()
            for s_name in shift_columns:
                val = str(row[s_name]).strip()
                if val.isdigit():
                    temp_list.append({'date': dt, 'shift': s_name, 'num': int(val)})
        except: continue
    return pd.DataFrame(temp_list)

# --- 3. शुद्ध गणितीय गणना (No AI, Only Maths) ---
def get_math_logic(clean_df, target_shift):
    shift_data = clean_df[clean_df['shift'] == target_shift].sort_values('date')
    if len(shift_data) < 20: return "Low Data", "Low Data"
    
    all_nums = shift_data['num'].values
    
    # A. Hot Numbers (सबसे ज्यादा बार आने वाले - पिछले 45 दिन)
    counts = Counter(all_nums[-45:])
    hot = [f"{n:02d}" for n, c in counts.most_common(10)]
    
    # B. Due/Gap Numbers (जो सबसे लंबे समय से नहीं आए)
    # हम 00-99 की लिस्ट चेक करेंगे कि कौन सा नंबर आखिरी बार कब आया था
    last_seen = {}
    for n in range(100):
        found = False
        for i in range(len(all_nums)-1, -1, -1):
            if all_nums[i] == n:
                last_seen[n] = len(all_nums) - i # Gap distance
                found = True
                break
        if not found: last_seen[n] = 999 # कभी नहीं आया
        
    # सबसे बड़े गैप वाले टॉप 10 नंबर (Overdue)
    due = sorted(last_seen.items(), key=lambda x: x[1], reverse=True)[:10]
    due_nums = [f"{n:02d}" for n, gap in due]
    
    target_str = "🔥 **HOT:** " + ", ".join(hot) + "\n\n" + "⏳ **DUE:** " + ", ".join(due_nums)
    
    # C. Skip Numbers (जो अभी-अभी आए हैं और रिपीट होने के चांस कम हैं)
    recent = [f"{n:02d}" for n in all_nums[-20:]]
    skip_str = ", ".join(set(recent))
    
    return target_str, skip_str

# --- 4. UI Dashboard ---
uploaded_file = st.file_uploader("📂 अपनी Excel फाइल अपलोड करें", type=['xlsx'])

if uploaded_file:
    df = pd.read_excel(uploaded_file)
    shift_cols = list(df.columns[2:9]) # C1 to I1
    clean_df = process_excel_data(df, shift_cols)
    
    if st.button("🚀 गणितीय चार्ट तैयार करें"):
        row_target = {"Type": "🎯 TARGET (Hot/Due)", "Date": "Today"}
        row_skip = {"Type": "❌ SKIP (Recent)", "Date": "Today"}
        
        for name in shift_cols:
            t_logic, s_logic = get_math_logic(clean_df, name)
            row_target[name] = t_logic
            row_skip[name] = s_logic
            
        st.write("---")
        st.subheader("✅ टारगेट चार्ट (गणित के आधार पर)")
        st.table(pd.DataFrame([row_target]))
        
        st.subheader("❌ स्किप चार्ट (इनके रिपीट होने की संभावना कम है)")
        st.table(pd.DataFrame([row_skip]))
        
        st.info("💡 यहाँ 'HOT' वो हैं जो फॉर्म में हैं, और 'DUE' वो हैं जिनका समय अब आ गया है।")
else:
    st.info("डेटा अपलोड करें।")
  
