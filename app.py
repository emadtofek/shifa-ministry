import os
import streamlit as st
import pandas as pd
import plotly.express as px
from supabase import create_client

# =====================================================
# 1. إعداد الاتصال - يدعم Streamlit Secrets و Environment
# =====================================================

def read_setting(name):
    try:
        value = st.secrets.get(name, "")
        if value:
            return str(value).strip()
    except Exception:
        pass
    return os.getenv(name, "").strip()


URL = read_setting("SUPABASE_URL")
KEY = read_setting("SUPABASE_KEY")
SERVICE_KEY = read_setting("SUPABASE_SERVICE_ROLE_KEY")

st.set_page_config(
    page_title="منصة شفاء | الإدارة الصحية",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. التصميم العام
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #07324d;
    --navy2: #0b4662;
    --cyan: #08a6d6;
    --teal: #078b91;
    --bg: #f3f6fa;
    --text: #18364b;
    --muted: #718096;
    --line: #e6edf3;
}

html, body, [class*="css"], button, input, textarea {
    font-family: 'Cairo', sans-serif !important;
}

.stApp {
    background: var(--bg);
    color: var(--text);
    text-align: right;
}

/* الحفاظ على ترتيب عناصر Streamlit الأصلي */
[data-testid="stAppViewContainer"] {
    direction: ltr;
}

/* جعل محتوى الصفحة عربياً */
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    direction: rtl;
    text-align: right;
}

/* اتجاه القائمة الجانبية */
section[data-testid="stSidebar"] {
    direction: rtl;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #062f49 0%, #073b55 60%, #082d46 100%);
    border-left: 1px solid rgba(255,255,255,.08);
}

section[data-testid="stSidebar"] * {
    color: #f4fbff !important;
    font-family: 'Cairo', sans-serif !important;
}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #d5e8f1 !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(255,255,255,.035);
    border-radius: 10px;
    padding: 8px 12px;
    margin: 4px 0;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(8,166,214,.22);
}

.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4, p, label, span, div {
    text-align: right;
}

h1 { color: #103c59; font-weight: 800; }
h2, h3 { color: #164b68; font-weight: 800; }

[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 17px 18px;
    box-shadow: 0 4px 15px rgba(15, 55, 80, .035);
    text-align: right;
}

[data-testid="stMetricLabel"] p {
    color: #718096 !important;
    font-weight: 700 !important;
}

[data-testid="stMetricValue"] {
    color: #103c59 !important;
    font-weight: 800 !important;
}

.stButton > button, .stFormSubmitButton > button {
    border: 0;
    border-radius: 10px;
    min-height: 43px;
    background: linear-gradient(90deg, #0797c5, #087e91);
    color: white;
    font-weight: 800;
    font-family: 'Cairo', sans-serif !important;
    transition: .2s ease;
}

.stButton > button:hover, .stFormSubmitButton > button:hover {
    background: #075f78;
    color: white;
    transform: translateY(-1px);
}

.stTextInput input, .stNumberInput input, .stDateInput input,
.stTextArea textarea, [data-baseweb="select"] {
    border-radius: 10px !important;
    font-family: 'Cairo', sans-serif !important;
}

[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"],
[role="option"], [data-testid="stSelectbox"] * {
    font-family: 'Cairo', sans-serif !important;
    direction: rtl !important;
    text-align: right !important;
}

div[data-testid="stForm"] {
    background: white;
    padding: 22px;
    border: 1px solid var(--line);
    border-radius: 16px;
    box-shadow: 0 4px 15px rgba(15, 55, 80, .035);
}

[data-testid="stDataFrame"], [data-testid="stTable"] {
    background: white;
    border: 1px solid var(--line);
    border-radius: 13px;
    overflow: hidden;
}

[data-testid="stDataFrame"] * {
    font-family: 'Cairo', sans-serif !important;
}

hr {
    border-color: #e3ebf2;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

div[data-testid="stTabs"] button {
    font-family: 'Cairo', sans-serif !important;
    font-weight: 700;
}

.shifa-header {
    background: linear-gradient(110deg, #ffffff 0%, #f9fcff 100%);
    padding: 22px 25px;
    border-radius: 17px;
    border: 1px solid #e6edf3;
    border-right: 5px solid #079fc9;
    margin-bottom: 18px;
    box-shadow: 0 5px 18px rgba(15, 55, 80, .035);
}

.shifa-header h2 {
    margin: 0;
    color: #103c59;
    font-size: 25px;
}

.shifa-header p {
    margin: 5px 0 0;
    color: #718096;
    font-size: 13px;
}

.section-title {
    color: #174b68;
    font-size: 18px;
    font-weight: 800;
    margin: 8px 0 12px;
}

.login-card {
    background: white;
    border: 1px solid #e6edf3;
    border-radius: 20px;
    padding: 28px;
    box-shadow: 0 12px 35px rgba(10, 50, 75, .08);
}

.small-note {
    color: #718096;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)

TYPE_AR = {"government": "حكومي", "private": "خاص"}
STATUS_AR = {
    "pending": "قيد الانتظار",
    "approved": "تمت الموافقة",
    "rejected": "مرفوض",
    "cancelled": "ملغي",
    "attended": "تمت المعاينة",
    "no_show": "لم تتم المعاينة"
}
CASE_AR = {"normal": "عادي", "chronic": "مزمن"}


# =====================================================
# 3. الاتصال بقاعدة البيانات
# =====================================================

def client():
    if not URL or not KEY:
        st.error(
            "بيانات Supabase غير مضبوطة. افتح إعدادات التطبيق ثم Secrets "
            "وأضف SUPABASE_URL و SUPABASE_KEY."
        )
        st.stop()

    if "supabase_client" not in st.session_state:
        st.session_state.supabase_client = create_client(URL, KEY)

    return st.session_state.supabase_client


def admin_client():
    if not URL or not SERVICE_KEY:
        raise Exception(
            "إنشاء حسابات الموظفين يحتاج SUPABASE_SERVICE_ROLE_KEY "
            "في إعدادات Secrets. لا تضع هذا المفتاح داخل الكود أو تشاركه."
        )
    return create_client(URL, SERVICE_KEY)


def run_action(fn, message):
    try:
        fn()
        st.session_state.flash = message
        st.rerun()
    except Exception as e:
        st.error(f"حدث خطأ: {getattr(e, 'message', str(e))}")


def get_data(table, columns="*"):
    return client().table(table).select(columns).execute().data or []


def rpc(name, params):
    return client().rpc(name, params).execute()


def page_header(title, description):
    st.markdown(
        f"""
        <div class="shifa-header">
            <h2>{title}</h2>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_table(rows):
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("لا توجد بيانات لعرضها حالياً.")


# =====================================================
# 4. تسجيل الدخول
# =====================================================

def login_view():
    st.markdown("<br><br>", unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.35, 1])

    with center:
        st.markdown(
            """
            <div class="login-card">
                <div style="text-align:center;font-size:42px">🏥</div>
                <h1 style="text-align:center;margin-bottom:0">منصة شفاء</h1>
                <p style="text-align:center;color:#718096">
                    نظام الإدارة والاستقبال الصحي
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.form("login_form"):
            email = st.text_input("البريد الإلكتروني")
            password = st.text_input("كلمة المرور", type="password")
            submit = st.form_submit_button(
                "تسجيل الدخول",
                use_container_width=True
            )

        if submit:
            try:
                c = client()
                result = c.auth.sign_in_with_password({
                    "email": email.strip(),
                    "password": password
                })

                user_id = result.user.id
                profile = (
                    c.table("profiles")
                    .select("*")
                    .eq("id", user_id)
                    .single()
                    .execute()
                    .data
                )

                if profile["role"] not in ["ministry_admin", "hospital_staff"]:
                    c.auth.sign_out()
                    st.error("ليس لديك صلاحية دخول لوحة الإدارة.")
                    return

                if profile["role"] == "hospital_staff" and not profile.get("hospital_id"):
                    c.auth.sign_out()
                    st.error("حساب الموظف غير مرتبط بمستشفى.")
                    return

                st.session_state.logged = True
                st.session_state.profile = profile
                st.rerun()

            except Exception as e:
                st.error(
                    "تعذر تسجيل الدخول: "
                    + str(getattr(e, "message", str(e)))
                )


# =====================================================
# 5. لوحة الوزارة الرئيسية
# =====================================================

def ministry_dashboard(c):
    page_header(
        "لوحة وزارة الصحة",
        "نظرة عامة على المستشفيات والعيادات والأطباء والحجوزات"
    )

    hospitals = get_data("hospitals")
    clinics = get_data("clinics")
    doctors = get_data("doctors")
    appointments = get_data("appointments")

    a, b, d, e = st.columns(4)
    a.metric("إجمالي المستشفيات", f"{len(hospitals):,}")
    b.metric("إجمالي العيادات", f"{len(clinics):,}")
    d.metric("إجمالي الأطباء", f"{len(doctors):,}")
    e.metric("إجمالي الحجوزات", f"{len(appointments):,}")

    st.divider()

    government_count = sum(1 for h in hospitals if h.get("type") == "government")
    private_count = sum(1 for h in hospitals if h.get("type") == "private")

    left, right = st.columns([1.35, 1])

    with left:
        st.markdown('<div class="section-title">الحجوزات حسب الحالة</div>', unsafe_allow_html=True)
        if appointments:
            counts = {}
            for item in appointments:
                status = STATUS_AR.get(item.get("status"), item.get("status", "غير معروف"))
                counts[status] = counts.get(status, 0) + 1
            chart_df = pd.DataFrame({
                "الحالة": list(counts.keys()),
                "عدد الحجوزات": list(counts.values())
            })
            fig = px.bar(
                chart_df,
                x="الحالة",
                y="عدد الحجوزات",
                text="عدد الحجوزات",
                color="الحالة",
                color_discrete_sequence=["#079fc9", "#087e91", "#164b68", "#7bbbd0"]
            )
            fig.update_layout(
                font_family="Cairo",
                plot_bgcolor="white",
                paper_bgcolor="white",
                showlegend=False,
                margin=dict(l=10, r=10, t=20, b=10),
                xaxis_title="",
                yaxis_title="عدد الحجوزات"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("ستظهر إحصائيات الحجوزات هنا بعد تسجيل الحجوزات.")

    with right:
        st.markdown('<div class="section-title">توزيع المستشفيات</div>', unsafe_allow_html=True)
        if hospitals:
            hospital_df = pd.DataFrame({
                "النوع": ["حكومي", "خاص"],
                "العدد": [government_count, private_count]
            })
            fig2 = px.pie(
                hospital_df,
                names="النوع",
                values="العدد",
                hole=0.62,
                color_discrete_sequence=["#079fc9", "#0b4662"]
            )
            fig2.update_traces(
                textposition="inside",
                textinfo="percent+label",
                marker=dict(line=dict(color="white", width=3))
            )
            fig2.update_layout(
                font_family="Cairo",
                paper_bgcolor="white",
                margin=dict(l=10, r=10, t=20, b=10),
                showlegend=False
            )
            st.plotly_chart(fig2, use_container_width=True)
            st.caption(f"حكومي: {government_count}  |  خاص: {private_count}")
        else:
            st.info("لا توجد مستشفيات مسجلة بعد.")

    st.divider()
    st.markdown('<div class="section-title">أحدث المستشفيات المضافة</div>', unsafe_allow_html=True)
    latest = [
        {
            "اسم المستشفى": h.get("name_ar", ""),
            "النوع": TYPE_AR.get(h.get("type"), ""),
            "رسوم الحجز": h.get("booking_fee", 0),
            "الحالة": "فعّال" if h.get("is_active") else "متوقف"
        }
        for h in hospitals[:8]
    ]
    show_table(latest)


# =====================================================
# 6. إدارة المستشفيات
# =====================================================

def hospitals_tab(c, govs):
    page_header("إدارة المستشفيات", "إضافة وتعديل وحذف المستشفيات الحكومية والخاصة")

    hospitals = get_data("hospitals")
    show_table([
        {
            "اسم المستشفى": h.get("name_ar"),
            "النوع": TYPE_AR.get(h.get("type"), ""),
            "رسوم الحجز": h.get("booking_fee", 0),
            "العنوان": h.get("address") or "",
            "الهاتف": h.get("phone") or "",
            "الحالة": "فعّال" if h.get("is_active") else "متوقف"
        }
        for h in hospitals
    ])

    st.divider()
    st.markdown('<div class="section-title">➕ إضافة مستشفى جديد</div>', unsafe_allow_html=True)

    if not govs:
        st.warning("أضف المحافظات إلى جدول governorates أولاً.")
        return

    typ = st.radio("نوع المستشفى", ["حكومي", "خاص"], horizontal=True, key="new_hospital_type")

    if typ == "حكومي":
        st.success("المستشفى الحكومي: رسوم الحجز مجانية.")
        fee, wallet = 0.0, None
    else:
        st.info("المستشفى الخاص: حدد رسوم الحجز ورقم المحفظة.")
        fee = st.number_input("رسوم الحجز بالريال اليمني", min_value=0.0, step=100.0, value=100.0, key="private_fee")
        wallet = st.text_input("رقم محفظة المستشفى", key="private_wallet")

    with st.form("add_hospital", clear_on_submit=True):
        name = st.text_input("اسم المستشفى")
        gov_name = st.selectbox("المحافظة", list(govs.keys()))
        district_rows = (
            c.table("districts").select("*")
            .eq("governorate_id", govs[gov_name]).execute().data or []
        )
        district_options = {d["name_ar"]: d["id"] for d in district_rows}
        district_name = st.selectbox("المديرية", ["بدون تحديد"] + list(district_options.keys()))
        address = st.text_input("العنوان")
        phone = st.text_input("رقم الهاتف")
        lat = st.text_input("خط العرض (اختياري)")
        lng = st.text_input("خط الطول (اختياري)")
        submit = st.form_submit_button("حفظ المستشفى", use_container_width=True)

    if submit:
        if not name.strip():
            st.error("أدخل اسم المستشفى.")
            return
        if typ == "خاص" and fee <= 0:
            st.error("حدد رسوماً مناسبة للمستشفى الخاص.")
            return
        try:
            latitude = float(lat) if lat.strip() else None
            longitude = float(lng) if lng.strip() else None
        except ValueError:
            st.error("خط العرض وخط الطول يجب أن يكونا أرقاماً.")
            return

        def add_hospital():
            c.table("hospitals").insert({
                "name_ar": name.strip(),
                "type": "government" if typ == "حكومي" else "private",
                "governorate_id": govs[gov_name],
                "district_id": district_options.get(district_name),
                "address": address,
                "phone": phone,
                "lat": latitude,
                "lng": longitude,
                "booking_fee": fee,
                "wallet_account": wallet
            }).execute()

        run_action(add_hospital, "تمت إضافة المستشفى بنجاح ✅")

    if hospitals:
        st.divider()
        st.markdown('<div class="section-title">✏️ تعديل أو حذف مستشفى</div>', unsafe_allow_html=True)
        h = st.selectbox("اختر المستشفى", hospitals, format_func=lambda x: x["name_ar"], key="edit_hospital")

        edit_type = st.radio(
            "نوع المستشفى",
            ["حكومي", "خاص"],
            index=0 if h["type"] == "government" else 1,
            horizontal=True,
            key=f"edit_type_{h['id']}"
        )

        if edit_type == "حكومي":
            st.success("الحجز مجاني للمستشفى الحكومي.")
            edit_fee, edit_wallet = 0.0, None
        else:
            edit_fee = st.number_input(
                "رسوم الحجز",
                min_value=0.0,
                value=float(h.get("booking_fee") or 100),
                step=100.0,
                key=f"fee_{h['id']}"
            )
            edit_wallet = st.text_input(
                "رقم المحفظة",
                value=h.get("wallet_account") or "",
                key=f"wallet_{h['id']}"
            )

        with st.form(f"edit_hospital_{h['id']}"):
            new_name = st.text_input("اسم المستشفى", value=h.get("name_ar", ""))
            new_address = st.text_input("العنوان", value=h.get("address") or "")
            new_phone = st.text_input("الهاتف", value=h.get("phone") or "")
            active = st.checkbox("المستشفى فعّال", value=bool(h.get("is_active", True)))
            save = st.form_submit_button("حفظ التعديلات")

        if save:
            if edit_type == "خاص" and edit_fee <= 0:
                st.error("حدد رسوم الحجز للمستشفى الخاص.")
                return
            run_action(
                lambda: c.table("hospitals").update({
                    "name_ar": new_name.strip(),
                    "address": new_address,
                    "phone": new_phone,
                    "type": "government" if edit_type == "حكومي" else "private",
                    "booking_fee": edit_fee,
                    "wallet_account": edit_wallet,
                    "is_active": active
                }).eq("id", h["id"]).execute(),
                "تم تعديل المستشفى بنجاح ✅"
            )

        confirm = st.checkbox("أؤكد حذف المستشفى", key=f"confirm_delete_{h['id']}")
        if st.button("🗑️ حذف المستشفى", key=f"delete_{h['id']}"):
            if confirm:
                run_action(
                    lambda: c.table("hospitals").delete().eq("id", h["id"]).execute(),
                    "تم حذف المستشفى."
                )
            else:
                st.warning("حدد مربع التأكيد أولاً.")


# =====================================================
# 7. إدارة العيادات
# =====================================================

def clinics_tab(c):
    page_header("إدارة العيادات", "إضافة العيادات وربطها بالمستشفيات")
    hospitals = get_data("hospitals", "id,name_ar")
    if not hospitals:
        st.warning("أضف مستشفى أولاً.")
        return

    h = st.selectbox("المستشفى", hospitals, format_func=lambda x: x["name_ar"], key="clinic_hospital")
    clinics = c.table("clinics").select("*").eq("hospital_id", h["id"]).execute().data or []

    show_table([
        {"العيادة": x.get("name_ar"), "الحالة": "فعالة" if x.get("is_active") else "متوقفة"}
        for x in clinics
    ])

    with st.form("add_clinic", clear_on_submit=True):
        name = st.text_input("اسم العيادة")
        active = st.checkbox("العيادة فعالة", value=True)
        submit = st.form_submit_button("إضافة العيادة")
    if submit:
        if name.strip():
            run_action(
                lambda: c.table("clinics").insert({
                    "hospital_id": h["id"], "name_ar": name.strip(), "is_active": active
                }).execute(),
                "تمت إضافة العيادة ✅"
            )
        else:
            st.error("أدخل اسم العيادة.")

    if clinics:
        selected = st.selectbox("تعديل أو حذف عيادة", clinics, format_func=lambda x: x["name_ar"], key="edit_clinic")
        with st.form(f"edit_clinic_{selected['id']}"):
            new_name = st.text_input("اسم العيادة", value=selected.get("name_ar", ""))
            new_active = st.checkbox("فعالة", value=bool(selected.get("is_active", True)))
            save = st.form_submit_button("حفظ")
        if save:
            run_action(
                lambda: c.table("clinics").update({
                    "name_ar": new_name.strip(), "is_active": new_active
                }).eq("id", selected["id"]).execute(),
                "تم تعديل العيادة."
            )
        if st.button("🗑️ حذف العيادة", key=f"delete_clinic_{selected['id']}"):
            run_action(
                lambda: c.table("clinics").delete().eq("id", selected["id"]).execute(),
                "تم حذف العيادة."
            )


# =====================================================
# 8. إدارة الأطباء
# =====================================================

def doctors_tab(c):
    page_header("إدارة الأطباء", "إضافة الأطباء وربط كل طبيب بعيادته")
    hospitals = get_data("hospitals", "id,name_ar")
    if not hospitals:
        st.warning("أضف مستشفى أولاً.")
        return

    h = st.selectbox("المستشفى", hospitals, format_func=lambda x: x["name_ar"], key="doctor_hospital")
    clinics = c.table("clinics").select("*").eq("hospital_id", h["id"]).execute().data or []
    if not clinics:
        st.warning("أضف عيادة لهذا المستشفى أولاً.")
        return

    doctors = c.table("doctors").select("*").eq("hospital_id", h["id"]).execute().data or []
    clinic_map = {x["id"]: x["name_ar"] for x in clinics}
    show_table([
        {
            "الطبيب": d.get("full_name"),
            "العيادة": clinic_map.get(d.get("clinic_id"), ""),
            "التخصص": d.get("specialty") or "",
            "السعة اليومية": d.get("daily_capacity"),
            "الحالة": "فعال" if d.get("is_active") else "متوقف"
        }
        for d in doctors
    ])

    with st.form("add_doctor", clear_on_submit=True):
        name = st.text_input("اسم الطبيب")
        clinic = st.selectbox("العيادة", clinics, format_func=lambda x: x["name_ar"])
        specialty = st.text_input("التخصص")
        capacity = st.number_input("عدد المرضى يومياً", min_value=1, value=30)
        submit = st.form_submit_button("إضافة الطبيب")
    if submit:
        if not name.strip():
            st.error("أدخل اسم الطبيب.")
        else:
            run_action(
                lambda: c.table("doctors").insert({
                    "hospital_id": h["id"],
                    "clinic_id": clinic["id"],
                    "full_name": name.strip(),
                    "specialty": specialty,
                    "daily_capacity": int(capacity)
                }).execute(),
                "تمت إضافة الطبيب ✅"
            )

    if doctors:
        d = st.selectbox("اختيار طبيب للتعديل", doctors, format_func=lambda x: x["full_name"], key="edit_doctor")
        current_index = next((i for i, x in enumerate(clinics) if x["id"] == d.get("clinic_id")), 0)
        with st.form(f"edit_doctor_{d['id']}"):
            doctor_name = st.text_input("الاسم", value=d.get("full_name", ""))
            doctor_clinic = st.selectbox("العيادة", clinics, index=current_index, format_func=lambda x: x["name_ar"])
            specialty = st.text_input("التخصص", value=d.get("specialty") or "")
            capacity = st.number_input("السعة اليومية", min_value=1, value=int(d.get("daily_capacity") or 30))
            active = st.checkbox("الطبيب فعال", value=bool(d.get("is_active", True)))
            save = st.form_submit_button("حفظ التعديلات")
        if save:
            run_action(
                lambda: c.table("doctors").update({
                    "full_name": doctor_name.strip(),
                    "clinic_id": doctor_clinic["id"],
                    "specialty": specialty,
                    "daily_capacity": int(capacity),
                    "is_active": active
                }).eq("id", d["id"]).execute(),
                "تم تعديل الطبيب."
            )
        if st.button("🗑️ حذف الطبيب", key=f"delete_doctor_{d['id']}"):
            run_action(
                lambda: c.table("doctors").delete().eq("id", d["id"]).execute(),
                "تم حذف الطبيب."
            )


# =====================================================
# 9. إدارة موظفي المستشفيات
# =====================================================

def staff_tab(c):
    page_header("إدارة موظفي المستشفيات", "إنشاء حسابات الموظفين وربط كل موظف بمستشفاه")
    hospitals = get_data("hospitals", "id,name_ar")
    if not hospitals:
        st.warning("أضف مستشفى أولاً.")
        return

    staff = c.table("profiles").select("*").eq("role", "hospital_staff").execute().data or []
    hospital_map = {h["id"]: h["name_ar"] for h in hospitals}

    show_table([
        {
            "اسم الموظف": s.get("full_name") or "",
            "الهاتف": s.get("phone") or "",
            "المستشفى": hospital_map.get(s.get("hospital_id"), "غير محدد"),
            "معرّف الحساب": str(s.get("id", ""))[:8] + "..."
        }
        for s in staff
    ])

    st.divider()
    st.markdown('<div class="section-title">➕ إنشاء حساب موظف جديد</div>', unsafe_allow_html=True)

    with st.form("create_staff", clear_on_submit=True):
        name = st.text_input("اسم الموظف")
        email = st.text_input("البريد الإلكتروني")
        password = st.text_input("كلمة المرور", type="password")
        hospital = st.selectbox("المستشفى التابع له", hospitals, format_func=lambda x: x["name_ar"])
        submit = st.form_submit_button("إنشاء حساب الموظف")

    if submit:
        if not name.strip() or not email.strip() or len(password) < 8:
            st.error("أدخل الاسم والبريد وكلمة مرور لا تقل عن 8 أحرف.")
            return

        def create_staff():
            admin = admin_client()
            result = admin.auth.admin.create_user({
                "email": email.strip(),
                "password": password,
                "email_confirm": True,
                "user_metadata": {"full_name": name.strip()}
            })
            user_id = result.user.id
            # يفترض أن trigger ينشئ صف profiles عند إنشاء مستخدم Auth.
            # إذا لم يكن لديك trigger، أنشئ صف profiles يدوياً من هنا بعد التأكد من أعمدته.
            admin.table("profiles").update({
                "role": "hospital_staff",
                "full_name": name.strip(),
                "hospital_id": hospital["id"]
            }).eq("id", user_id).execute()

        run_action(create_staff, "تم إنشاء حساب الموظف وربطه بالمستشفى بنجاح ✅")


# =====================================================
# 10. استقبال المرضى في المستشفى
# =====================================================

def reception_dashboard(c, profile):
    hospital_id = profile["hospital_id"]
    hospital = (
        c.table("hospitals").select("*")
        .eq("id", hospital_id).single().execute().data
    )

    page_header("استقبال المرضى", f"المستشفى: {hospital['name_ar']}")

    appointments = (
        c.table("appointments").select("*")
        .eq("hospital_id", hospital_id)
        .order("appointment_date", desc=True)
        .execute().data or []
    )

    pending = [x for x in appointments if x.get("status") == "pending"]
    approved = [x for x in appointments if x.get("status") == "approved"]
    attended = [x for x in appointments if x.get("status") == "attended"]
    no_show = [x for x in appointments if x.get("status") == "no_show"]

    a, b, d, e = st.columns(4)
    a.metric("طلبات جديدة", len(pending))
    b.metric("موافق عليها", len(approved))
    d.metric("تمت المعاينة", len(attended))
    e.metric("حالات غياب", len(no_show))

    st.divider()
    st.markdown('<div class="section-title">🔎 البحث عن حجز</div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    search = col1.text_input("اسم المريض أو رقم الهاتف")
    status_filter = col2.selectbox("حالة الحجز", ["الكل"] + list(STATUS_AR.values()))

    filtered = appointments
    if search.strip():
        needle = search.strip().lower()
        filtered = [
            x for x in filtered
            if needle in (
                str(x.get("patient_name") or "") +
                str(x.get("patient_phone") or "")
            ).lower()
        ]

    if status_filter != "الكل":
        selected_status = next(k for k, v in STATUS_AR.items() if v == status_filter)
        filtered = [x for x in filtered if x.get("status") == selected_status]

    st.markdown('<div class="section-title">📋 طلبات المرضى</div>', unsafe_allow_html=True)
    show_table([
        {
            "المريض": x.get("patient_name") or "",
            "الهاتف": x.get("patient_phone") or "",
            "العيادة": str(x.get("clinic_id") or "")[:8],
            "الطبيب": str(x.get("doctor_id") or "")[:8],
            "التاريخ": x.get("appointment_date"),
            "رقم الدور": x.get("queue_number"),
            "نوع الحالة": CASE_AR.get(x.get("case_type"), ""),
            "الحالة": STATUS_AR.get(x.get("status"), ""),
            "الرسوم": x.get("fee_amount")
        }
        for x in filtered
    ])

    if not filtered:
        return

    st.divider()
    st.markdown('<div class="section-title">إدارة طلب الحجز</div>', unsafe_allow_html=True)
    appt = st.selectbox(
        "اختر الحجز",
        filtered,
        format_func=lambda x: (
            f"{x.get('patient_name', 'مريض')} | "
            f"{x.get('appointment_date', '')} | "
            f"{STATUS_AR.get(x.get('status'), '')}"
        ),
        key="selected_appointment"
    )

    st.markdown("### بيانات المريض")
    col_a, col_b = st.columns(2)
    col_a.write(f"**الاسم:** {appt.get('patient_name') or 'غير محدد'}")
    col_a.write(f"**الهاتف:** {appt.get('patient_phone') or 'غير محدد'}")
    col_a.write(f"**السكن:** {appt.get('patient_residence') or 'غير محدد'}")
    col_b.write(f"**نوع الحالة:** {CASE_AR.get(appt.get('case_type'), 'غير محدد')}")
    col_b.write(f"**سبب الزيارة:** {appt.get('visit_reason') or 'غير محدد'}")
    col_b.write(f"**التشخيص المبدئي:** {appt.get('preliminary_diagnosis') or 'غير محدد'}")
    st.write(f"**حالة الحجز:** {STATUS_AR.get(appt.get('status'), 'غير محدد')}")
    st.write(f"**رقم الدور:** {appt.get('queue_number') or 'غير محدد'}")
    st.caption("صور البطاقة الشخصية محفوظة في مساحة التخزين الخاصة.")

    if appt.get("status") == "pending":
        st.divider()
        st.markdown("### قرار المستشفى")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ الموافقة على الحجز", use_container_width=True):
                run_action(
                    lambda: rpc("decide_appointment", {
                        "p_id": appt["id"], "p_approve": True, "p_reason": None
                    }),
                    "تمت الموافقة على الحجز وإشعار المريض."
                )
        with col2:
            reason = st.text_input("سبب الرفض", key="reject_reason")
            if st.button("❌ رفض الحجز", use_container_width=True):
                run_action(
                    lambda: rpc("decide_appointment", {
                        "p_id": appt["id"], "p_approve": False, "p_reason": reason
                    }),
                    "تم رفض الحجز وإشعار المريض."
                )

    if appt.get("status") == "approved":
        st.divider()
        st.markdown("### تسجيل حضور المريض")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ تمت المعاينة", use_container_width=True):
                run_action(
                    lambda: rpc("mark_visit", {
                        "p_id": appt["id"], "p_attended": True
                    }),
                    "تم تسجيل حضور المريض."
                )
        with col2:
            if st.button("⚠️ لم تتم المعاينة", use_container_width=True):
                run_action(
                    lambda: rpc("mark_visit", {
                        "p_id": appt["id"], "p_attended": False
                    }),
                    "تم تسجيل غياب المريض."
                )

    st.divider()
    st.markdown("### 🚫 حالات الحظر")
    banned = (
        c.table("patient_hospital_status").select("*")
        .eq("hospital_id", hospital_id)
        .eq("is_banned", True)
        .execute().data or []
    )

    if banned:
        show_table([
            {
                "رقم المريض": x.get("patient_id"),
                "عدد الغيابات": x.get("no_show_count"),
                "تاريخ الحظر": x.get("banned_at")
            }
            for x in banned
        ])
        patient = st.selectbox(
            "اختر مريضاً لرفع الحظر",
            banned,
            format_func=lambda x: f"{x['patient_id']} - غيابات: {x['no_show_count']}"
        )
        if st.button("🔓 رفع الحظر عن المريض"):
            run_action(
                lambda: rpc("lift_ban", {"p_patient": patient["patient_id"]}),
                "تم رفع الحظر عن المريض."
            )
    else:
        st.success("لا توجد حالات حظر حالياً.")


# =====================================================
# 11. القوائم الجانبية
# =====================================================

def ministry_view(c, profile):
    st.sidebar.markdown(
        "<div style='text-align:center;padding:10px 0 18px'>"
        "<div style='font-size:36px'>🏥</div>"
        "<div style='font-size:22px;font-weight:800'>منصة شفاء</div>"
        "<div style='font-size:12px;color:#c9e2ed'>لوحة وزارة الصحة</div>"
        "</div>",
        unsafe_allow_html=True
    )

    menu = st.sidebar.radio(
        "القائمة الرئيسية",
        ["الرئيسية", "المستشفيات", "العيادات", "الأطباء", "الموظفون"],
        key="ministry_menu"
    )

    gov_data = get_data("governorates")
    govs = {x["name_ar"]: x["id"] for x in gov_data}

    if menu == "الرئيسية":
        ministry_dashboard(c)
    elif menu == "المستشفيات":
        hospitals_tab(c, govs)
    elif menu == "العيادات":
        clinics_tab(c)
    elif menu == "الأطباء":
        doctors_tab(c)
    elif menu == "الموظفون":
        staff_tab(c)


def hospital_view(c, profile):
    st.sidebar.markdown(
        "<div style='text-align:center;padding:10px 0 18px'>"
        "<div style='font-size:36px'>🏥</div>"
        "<div style='font-size:22px;font-weight:800'>منصة شفاء</div>"
        "<div style='font-size:12px;color:#c9e2ed'>لوحة استقبال المستشفى</div>"
        "</div>",
        unsafe_allow_html=True
    )
    menu = st.sidebar.radio("القائمة الرئيسية", ["استقبال المرضى"], key="hospital_menu")
    if menu == "استقبال المرضى":
        reception_dashboard(c, profile)


# =====================================================
# 12. التشغيل الرئيسي
# =====================================================

def main():
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))

    if not st.session_state.get("logged"):
        login_view()
        return

    c = client()
    profile = st.session_state.profile

    top1, top2 = st.columns([5, 1])
    with top1:
        st.markdown(f"**مرحباً {profile.get('full_name') or 'مستخدم منصة شفاء'}**")
    with top2:
        if st.button("تسجيل الخروج"):
            try:
                c.auth.sign_out()
            finally:
                for key in ["logged", "profile", "supabase_client"]:
                    st.session_state.pop(key, None)
                st.rerun()

    if profile.get("role") == "ministry_admin":
        ministry_view(c, profile)
    elif profile.get("role") == "hospital_staff":
        hospital_view(c, profile)
    else:
        st.error("ليس لديك صلاحية الوصول إلى هذه اللوحة.")


main()
