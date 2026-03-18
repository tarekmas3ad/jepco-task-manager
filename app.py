import streamlit as st
import pandas as pd
import os
from datetime import datetime

# إعدادات الصفحة - تحديث الأيقونة لتناسب JEPCO
st.set_page_config(page_title="AMI Projects Management", layout="wide", page_icon="💡")

DATA_FILE = "tasks_db.csv"

def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame(columns=["التاريخ", "المهمة", "وصف المهمة", "الحالة", "الإنجاز", "أين نحن الآن", "ملاحظات المدير"])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

if 'tasks' not in st.session_state:
    st.session_state.tasks = load_data()

st.title("⚡ نظام إدارة المهام والتنسيق الإداري - JEPCO")
st.markdown("---")

# --- القائمة الجانبية: إضافة مهمة جديدة ---
with st.sidebar:
    st.header("➕ إضافة مهمة جديدة")
    with st.form("add_form", clear_on_submit=True):
        t_name = st.text_input("عنوان المهمة")
        t_desc = st.text_area("وصف المهمة (تفاصيل تقنية)")
        t_status = st.selectbox("الحالة", ["قيد الانتظار", "قيد التنفيذ", "مكتملة", "متوقفة"])
        t_progress = st.slider("الإنجاز %", 0, 100, 5)
        t_now = st.text_area("أين نحن الآن؟ (آخر تحديث)")
        
        if st.form_submit_button("حفظ المهمة"):
            if t_name:
                new_date = datetime.now().strftime("%Y-%m-%d")
                new_row = {
                    "التاريخ": new_date, "المهمة": t_name, "وصف المهمة": t_desc, 
                    "الحالة": t_status, "الإنجاز": t_progress, "أين نحن الآن": t_now, 
                    "ملاحظات المدير": ""
                }
                st.session_state.tasks = pd.concat([st.session_state.tasks, pd.DataFrame([new_row])], ignore_index=True)
                save_data(st.session_state.tasks)
                st.success("تمت الإضافة بنجاح!")
                st.rerun()

# --- عرض الإحصائيات الذكية ---
df = st.session_state.tasks
if not df.empty:
    c1, c2, c3 = st.columns(3)
    c1.metric("إجمالي المهام", len(df))
    c2.metric("مكتملة ✅", len(df[df['الحالة'] == 'مكتملة']))
    c3.metric("تحتاج متابعة ⚠️", len(df[df['الحالة'] == 'متوقفة']))

st.markdown("---")

# --- عرض الجدول الرئيسي (باستخدام التحديثات الجديدة) ---
st.subheader("📋 لوحة المتابعة")
st.dataframe(
    df,
    column_config={
        "الإنجاز": st.column_config.ProgressColumn(format="%d%%", min_value=0, max_value=100),
        "التاريخ": st.column_config.DateColumn("التاريخ"),
    },
    width="stretch", # هذا هو التعديل الذي طلبته الرسالة التحذيرية
    hide_index=False
)

st.markdown("---")

# --- قسم التعديل وملاحظات المدير ---
if not df.empty:
    st.subheader("🛠️ إدارة المهمة و ملاحظات الإدارة")
    task_index = st.selectbox("اختر المهمة للتعديل:", df.index, format_func=lambda x: f"مهمة رقم {x}: {df.iloc[x]['المهمة']}")
    
    col_edit1, col_edit2 = st.columns(2)
    with col_edit1:
        u_status = st.selectbox("تحديث الحالة", ["قيد الانتظار", "قيد التنفيذ", "مكتملة", "متوقفة"], index=["قيد الانتظار", "قيد التنفيذ", "مكتملة", "متوقفة"].index(df.at[task_index, 'الحالة']))
        u_progress = st.slider("تحديث الإنجاز %", 0, 100, int(df.at[task_index, 'الإنجاز']))
        u_now = st.text_area("أين نحن الآن؟ (تحديث الحالة الحالية)", value=df.at[task_index, 'أين نحن الآن'])
    
    with col_edit2:
        u_manager_notes = st.text_area("ملاحظات المدير (خاصة بالمدير)", value=str(df.at[task_index, 'ملاحظات المدير']) if pd.notna(df.at[task_index, 'ملاحظات المدير']) else "")

    if st.button("حفظ التغييرات"):
        st.session_state.tasks.at[task_index, 'الحالة'] = u_status
        st.session_state.tasks.at[task_index, 'الإنجاز'] = u_progress
        st.session_state.tasks.at[task_index, 'أين نحن الآن'] = u_now
        st.session_state.tasks.at[task_index, 'ملاحظات المدير'] = u_manager_notes
        save_data(st.session_state.tasks)
        st.success("تم التحديث!")
        st.rerun()

    if st.button("🗑️ حذف هذه المهمة نهائياً"):
        st.session_state.tasks = st.session_state.tasks.drop(task_index).reset_index(drop=True)
        save_data(st.session_state.tasks)
        st.warning("تم حذف المهمة بنجاح.")
        st.rerun()

# زر تحميل التقرير للمدير
if not df.empty:
    csv = df.to_csv(index=False).encode('utf-8-sig')
    st.download_button("📥 تحميل التقرير (Excel Format)", data=csv, file_name=f'AMI_Report_{datetime.now().strftime("%Y-%m-%d")}.csv')