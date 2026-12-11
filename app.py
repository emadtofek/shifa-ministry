
import os
import streamlit as st
from supabase import create_client

# =====================================================
# 1. إعداد الاتصال
# =====================================================

URL = os.getenv("SUPABASE_URL", "")
KEY = os.getenv("SUPABASE_KEY", "")
SERVICE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

st.set_page_config(
    page_title="منصة شفاء | الإدارة الصحية",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. CSS التصميم
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Cairo', sans-serif !important;
}

.stApp {
    direction: rtl;
    text-align: right;
    background: #f4f7fb;
}

header {
    background: transparent !important;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

h1, h2, h3, p, label {
    text-align: right;
}

h1 {
    color: #123b63;
    font-weight: 800;
}

h2, h3 {
    color: #174c75;
    font-weight: 700;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#103b61,#087e8b);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.stButton > button,
.stFormSubmitButton > button {
    border-radius: 10px;
    min-height: 43px;
    font-family: 'Cairo', sans-serif;
    font-weight: 700;
    border: none;
    background: #087e8b;
    color: white;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #075f6b;
    color: white;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stSelectbox div,
.stTextArea textarea {
    border-radius: 9px;
}

div[data-testid="stForm"] {
    background: white;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #e5edf4;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2eaf1;
    padding: 18px;
    border-radius: 14px;
}

[data-testid="stDataFrame"] {
    background: white;
    border-radius: 12px;
}

hr {
    border-color: #e2eaf1;
}

.small-note {
    color: #64748b;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)

TYPE_AR = {
    "government": "حكومي",
    "private": "خاص"
}

STATUS_AR = {
    "pending": "قيد الانتظار",
    "approved": "تمت الموافقة",
    "rejected": "مرفوض",
    "cancelled": "ملغي",
    "attended": "تمت المعاينة",
    "no_show": "لم تتم المعاينة"
}

CASE_AR = {
    "normal": "عادي",
    "chronic": "مزمن"
}

# =====================================================
# 3. الاتصال بقاعدة البيانات
# =====================================================

def client():
    if "client" not in st.session_state:
        if not URL or not KEY:
            st.error("يرجى إعداد SUPABASE_URL و SUPABASE_KEY")
            st.stop()

        st.session_state.client = create_client(URL, KEY)

    return st.session_state.client


def admin_client():
    if not SERVICE_KEY:
        raise Exception(
            "إنشاء الموظفين يحتاج SUPABASE_SERVICE_ROLE_KEY "
            "في إعدادات الخادم السرية."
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


# =====================================================
# 4. تسجيل الدخول
# =====================================================

def login_view():

    st.markdown("<br>", unsafe_allow_html=True)

    _, center, _ = st.columns([1, 2, 1])

    with center:
        st.markdown(
            "<h1 style='text-align:center'>🏥 منصة شفاء</h1>"
            "<p style='text-align:center;color:#64748b'>"
            "نظام الإدارة والاستقبال الصحي</p>",
            unsafe_allow_html=True
        )

        with st.form("login_form"):
            email = st.text_input("البريد الإلكتروني")
            password = st.text_input(
                "كلمة المرور",
                type="password"
            )

            submit = st.form_submit_button(
                "تسجيل الدخول",
                use_container_width=True
            )

        if submit:
            try:
                c = client()

                result = c.auth.sign_in_with_password({
                    "email": email,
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

                if profile["role"] not in [
                    "ministry_admin",
                    "hospital_staff"
                ]:
                    c.auth.sign_out()
                    st.error("ليس لديك صلاحية دخول لوحة الإدارة.")
                    return

                if (
                    profile["role"] == "hospital_staff"
                    and not profile["hospital_id"]
                ):
                    c.auth.sign_out()
                    st.error("حساب الموظف غير مرتبط بمستشفى.")
                    return

                st.session_state.logged = True
                st.session_state.profile = profile
                st.rerun()

            except Exception as e:
                st.error(
                    f"تعذر تسجيل الدخول: "
                    f"{getattr(e, 'message', str(e))}"
                )


# =====================================================
# 5. رأس الصفحة
# =====================================================

def page_header(title, description):

    st.markdown(f"""
    <div style="
        background:white;
        padding:23px;
        border-radius:15px;
        border-right:5px solid #087e8b;
        margin-bottom:20px;">
        <h2 style="margin:0">{title}</h2>
        <p style="color:#64748b;margin:5px 0 0">
            {description}
        </p>
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# 6. لوحة الوزارة - الإحصائيات
# =====================================================

def ministry_dashboard(c):

    page_header(
        "لوحة وزارة الصحة",
        "إدارة المستشفيات والمنشآت الصحية في منصة شفاء"
    )

    hospitals = get_data("hospitals")
    clinics = get_data("clinics")
    doctors = get_data("doctors")
    appointments = get_data("appointments")

    a, b, d, e = st.columns(4)

    a.metric("المستشفيات", len(hospitals))
    b.metric("العيادات", len(clinics))
    d.metric("الأطباء", len(doctors))
    e.metric("الحجوزات", len(appointments))

    st.divider()

    gov = len([
        h for h in hospitals
        if h["type"] == "government"
    ])

    private = len([
        h for h in hospitals
        if h["type"] == "private"
    ])

    x, y = st.columns(2)
    x.metric("المستشفيات الحكومية", gov)
    y.metric("المستشفيات الخاصة", private)


# =====================================================
# 7. إدارة المستشفيات
# =====================================================

def hospitals_tab(c, govs):

    page_header(
        "إدارة المستشفيات",
        "إضافة وتعديل وحذف المستشفيات الحكومية والخاصة"
    )

    hospitals = get_data("hospitals")

    if hospitals:

        st.subheader("المستشفيات المسجلة")

        st.dataframe([
            {
                "اسم المستشفى": h["name_ar"],
                "النوع": TYPE_AR[h["type"]],
                "رسوم الحجز": h["booking_fee"],
                "العنوان": h["address"],
                "الهاتف": h["phone"],
                "الحالة": "فعّال" if h["is_active"] else "متوقف"
            }
            for h in hospitals
        ], use_container_width=True)

    else:
        st.info("لا توجد مستشفيات مسجلة.")

    st.divider()
    st.subheader("➕ إضافة مستشفى جديد")

    # النوع خارج النموذج حتى تتغير الحقول مباشرة
    typ = st.radio(
        "نوع المستشفى",
        ["حكومي", "خاص"],
        horizontal=True,
        key="new_hospital_type"
    )

    if typ == "حكومي":
        st.success("🏥 المستشفى الحكومي: الحجز مجاني.")
        fee = 0.0
        wallet = None
    else:
        st.info("🏥 المستشفى الخاص: يمكنك تحديد رسوم رمزية.")
        fee = st.number_input(
            "رسوم الحجز بالريال اليمني",
            min_value=0.0,
            step=100.0,
            value=100.0,
            key="private_fee"
        )
        wallet = st.text_input(
            "رقم محفظة المستشفى",
            key="private_wallet"
        )

    with st.form("add_hospital", clear_on_submit=True):

        name = st.text_input("اسم المستشفى")

        gov_name = st.selectbox(
            "المحافظة",
            list(govs.keys())
        )

        district_rows = (
            c.table("districts")
            .select("*")
            .eq("governorate_id", govs[gov_name])
            .execute()
            .data or []
        )

        district_options = {
            d["name_ar"]: d["id"]
            for d in district_rows
        }

        district_name = st.selectbox(
            "المديرية",
            ["بدون تحديد"] + list(district_options.keys())
        )

        address = st.text_input("العنوان")
        phone = st.text_input("رقم الهاتف")
        lat = st.text_input("خط العرض (اختياري)")
        lng = st.text_input("خط الطول (اختياري)")

        submit = st.form_submit_button(
            "حفظ المستشفى",
            use_container_width=True
        )

    if submit:

        if not name.strip():
            st.error("أدخل اسم المستشفى.")
            return

        if typ == "خاص" and fee <= 0:
            st.error("حدد رسوماً مناسبة للمستشفى الخاص.")
            return

        def add():
            c.table("hospitals").insert({
                "name_ar": name.strip(),
                "type": (
                    "government" if typ == "حكومي"
                    else "private"
                ),
                "governorate_id": govs[gov_name],
                "district_id": (
                    district_options[district_name]
                    if district_name != "بدون تحديد"
                    else None
                ),
                "address": address,
                "phone": phone,
                "lat": float(lat) if lat.strip() else None,
                "lng": float(lng) if lng.strip() else None,
                "booking_fee": fee,
                "wallet_account": wallet
            }).execute()

        run_action(add, "تمت إضافة المستشفى بنجاح ✅")

    # التعديل والحذف
    if hospitals:

        st.divider()
        st.subheader("✏️ تعديل مستشفى")

        h = st.selectbox(
            "اختر المستشفى",
            hospitals,
            format_func=lambda x: x["name_ar"],
            key="edit_hospital"
        )

        edit_type = st.radio(
            "النوع",
            ["حكومي", "خاص"],
            index=0 if h["type"] == "government" else 1,
            horizontal=True,
            key=f"edit_type_{h['id']}"
        )

        if edit_type == "حكومي":
            st.success("الحجز مجاني للمستشفى الحكومي.")
            edit_fee = 0.0
            edit_wallet = None
        else:
            edit_fee = st.number_input(
                "رسوم الحجز",
                min_value=0.0,
                value=float(h["booking_fee"]),
                step=100.0,
                key=f"fee_{h['id']}"
            )
            edit_wallet = st.text_input(
                "المحفظة",
                value=h["wallet_account"] or "",
                key=f"wallet_{h['id']}"
            )

        with st.form(f"edit_hospital_{h['id']}"):

            new_name = st.text_input(
                "اسم المستشفى",
                value=h["name_ar"]
            )

            new_address = st.text_input(
                "العنوان",
                value=h["address"] or ""
            )

            new_phone = st.text_input(
                "الهاتف",
                value=h["phone"] or ""
            )

            active = st.checkbox(
                "المستشفى فعّال",
                value=h["is_active"]
            )

            save = st.form_submit_button("حفظ التعديلات")

        if save:

            if edit_type == "خاص" and edit_fee <= 0:
                st.error("حدد رسوم الحجز للخاص.")
                return

            run_action(
                lambda: c.table("hospitals").update({
                    "name_ar": new_name,
                    "address": new_address,
                    "phone": new_phone,
                    "type": (
                        "government" if edit_type == "حكومي"
                        else "private"
                    ),
                    "booking_fee": edit_fee,
                    "wallet_account": edit_wallet,
                    "is_active": active
                }).eq("id", h["id"]).execute(),
                "تم تعديل المستشفى بنجاح ✅"
            )

        confirm = st.checkbox(
            "أؤكد حذف المستشفى",
            key=f"confirm_delete_{h['id']}"
        )

        if st.button(
            "🗑️ حذف المستشفى",
            key=f"delete_{h['id']}"
        ):

            if confirm:
                run_action(
                    lambda: c.table("hospitals")
                    .delete()
                    .eq("id", h["id"])
                    .execute(),
                    "تم حذف المستشفى"
                )
            else:
                st.warning("أكد الحذف أولاً.")


# =====================================================
# 8. إدارة العيادات
# =====================================================

def clinics_tab(c):

    page_header(
        "إدارة العيادات",
        "إضافة العيادات وربطها بالمستشفيات"
    )

    hs = get_data("hospitals", "id,name_ar")

    if not hs:
        st.warning("أضف مستشفى أولاً.")
        return

    h = st.selectbox(
        "المستشفى",
        hs,
        format_func=lambda x: x["name_ar"]
    )

    clinics = (
        c.table("clinics")
        .select("*")
        .eq("hospital_id", h["id"])
        .execute().data or []
    )

    st.subheader("العيادات الحالية")

    if clinics:
        st.dataframe([
            {
                "العيادة": x["name_ar"],
                "الحالة": "فعالة" if x["is_active"] else "متوقفة"
            }
            for x in clinics
        ], use_container_width=True)

    with st.form("add_clinic", clear_on_submit=True):

        name = st.text_input("اسم العيادة")
        active = st.checkbox("العيادة فعالة", value=True)

        submit = st.form_submit_button("إضافة العيادة")

    if submit:

        if name.strip():

            run_action(
                lambda: c.table("clinics").insert({
                    "hospital_id": h["id"],
                    "name_ar": name.strip(),
                    "is_active": active
                }).execute(),
                "تمت إضافة العيادة ✅"
            )
        else:
            st.error("أدخل اسم العيادة.")

    if clinics:

        st.divider()
        selected = st.selectbox(
            "تعديل أو حذف عيادة",
            clinics,
            format_func=lambda x: x["name_ar"],
            key="edit_clinic"
        )

        with st.form("edit_clinic_form"):

            new_name = st.text_input(
                "اسم العيادة",
                value=selected["name_ar"]
            )

            active = st.checkbox(
                "فعالة",
                value=selected["is_active"]
            )

            save = st.form_submit_button("حفظ")

        if save:
            run_action(
                lambda: c.table("clinics").update({
                    "name_ar": new_name,
                    "is_active": active
                }).eq("id", selected["id"]).execute(),
                "تم تعديل العيادة"
            )

        if st.button("🗑️ حذف العيادة"):
            run_action(
                lambda: c.table("clinics")
                .delete()
                .eq("id", selected["id"])
                .execute(),
                "تم حذف العيادة"
            )


# =====================================================
# 9. إدارة الأطباء
# =====================================================

def doctors_tab(c):

    page_header(
        "إدارة الأطباء",
        "إضافة الأطباء وربط كل طبيب بعيادته"
    )

    hs = get_data("hospitals", "id,name_ar")

    if not hs:
        st.warning("أضف مستشفى أولاً.")
        return

    h = st.selectbox(
        "المستشفى",
        hs,
        format_func=lambda x: x["name_ar"]
    )

    clinics = (
        c.table("clinics")
        .select("*")
        .eq("hospital_id", h["id"])
        .execute().data or []
    )

    if not clinics:
        st.warning("أضف عيادة أولاً.")
        return

    doctors = (
        c.table("doctors")
        .select("*")
        .eq("hospital_id", h["id"])
        .execute().data or []
    )

    clinic_map = {
        x["id"]: x["name_ar"] for x in clinics
    }

    st.subheader("الأطباء الحاليون")

    if doctors:
        st.dataframe([
            {
                "الطبيب": d["full_name"],
                "العيادة": clinic_map.get(d["clinic_id"], ""),
                "التخصص": d["specialty"],
                "السعة اليومية": d["daily_capacity"],
                "الحالة": "فعال" if d["is_active"] else "متوقف"
            }
            for d in doctors
        ], use_container_width=True)

    with st.form("add_doctor", clear_on_submit=True):

        name = st.text_input("اسم الطبيب")

        clinic = st.selectbox(
            "العيادة",
            clinics,
            format_func=lambda x: x["name_ar"]
        )

        specialty = st.text_input("التخصص")
        capacity = st.number_input(
            "عدد المرضى يومياً",
            min_value=1,
            value=30
        )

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

        st.divider()

        d = st.selectbox(
            "اختيار طبيب للتعديل",
            doctors,
            format_func=lambda x: x["full_name"]
        )

        with st.form("edit_doctor"):

            doctor_name = st.text_input(
                "الاسم",
                value=d["full_name"]
            )

            doctor_clinic = st.selectbox(
                "العيادة",
                clinics,
                index=next(
                    (i for i, x in enumerate(clinics)
                     if x["id"] == d["clinic_id"]),
                    0
                ),
                format_func=lambda x: x["name_ar"]
            )

            specialty = st.text_input(
                "التخصص",
                value=d["specialty"] or ""
            )

            capacity = st.number_input(
                "السعة اليومية",
                min_value=1,
                value=int(d["daily_capacity"])
            )

            active = st.checkbox(
                "الطبيب فعال",
                value=d["is_active"]
            )

            save = st.form_submit_button("حفظ التعديلات")

        if save:

            run_action(
                lambda: c.table("doctors").update({
                    "full_name": doctor_name,
                    "clinic_id": doctor_clinic["id"],
                    "specialty": specialty,
                    "daily_capacity": int(capacity),
                    "is_active": active
                }).eq("id", d["id"]).execute(),
                "تم تعديل الطبيب"
            )

        if st.button("🗑️ حذف الطبيب"):
            run_action(
                lambda: c.table("doctors")
                .delete()
                .eq("id", d["id"])
                .execute(),
                "تم حذف الطبيب"
            )


# =====================================================
# 10. إنشاء حساب موظف مستشفى
# =====================================================

def staff_tab(c):

    page_header(
        "إدارة موظفي المستشفيات",
        "إنشاء حسابات الموظفين وربطها بمستشفياتهم"
    )

    hs = get_data("hospitals", "id,name_ar")

    if not hs:
        st.warning("أضف مستشفى أولاً.")
        return

    # قراءة الموظفين بواسطة صلاحية الوزارة
    staff = (
        c.table("profiles")
        .select("*")
        .eq("role", "hospital_staff")
        .execute().data or []
    )

    hospital_map = {
        h["id"]: h["name_ar"] for h in hs
    }

    st.subheader("الموظفون الحاليون")

    if staff:
        st.dataframe([
            {
                "اسم الموظف": s["full_name"],
                "الهاتف": s["phone"],
                "المستشفى": hospital_map.get(s["hospital_id"], "غير محدد"),
                "البريد": s["id"]
            }
            for s in staff
        ], use_container_width=True)
    else:
        st.info("لا يوجد موظفون.")

    st.divider()
    st.subheader("➕ إنشاء حساب موظف جديد")

    with st.form("create_staff", clear_on_submit=True):

        name = st.text_input("اسم الموظف")
        email = st.text_input("البريد الإلكتروني")
        password = st.text_input(
            "كلمة المرور",
            type="password"
        )

        hospital = st.selectbox(
            "المستشفى التابع له",
            hs,
            format_func=lambda x: x["name_ar"]
        )

        submit = st.form_submit_button(
            "إنشاء حساب الموظف"
        )

    if submit:

        if not name.strip() or not email.strip() or len(password) < 8:
            st.error("أدخل الاسم والبريد وكلمة مرور من 8 أحرف على الأقل.")
            return

        def create_staff():

            admin = admin_client()

            result = admin.auth.admin.create_user({
                "email": email.strip(),
                "password": password,
                "email_confirm": True,
                "user_metadata": {
                    "full_name": name.strip()
                }
            })

            user_id = result.user.id

            admin.table("profiles").update({
                "role": "hospital_staff",
                "full_name": name.strip(),
                "hospital_id": hospital["id"]
            }).eq("id", user_id).execute()

        run_action(
            create_staff,
            "تم إنشاء حساب الموظف وربطه بالمستشفى بنجاح ✅"
        )


# =====================================================
# 11. لوحة استقبال المستشفى
# =====================================================

def reception_dashboard(c, profile):

    hospital_id = profile["hospital_id"]

    hospital = (
        c.table("hospitals")
        .select("*")
        .eq("id", hospital_id)
        .single().execute().data
    )

    page_header(
        "استقبال المرضى",
        f"المستشفى: {hospital['name_ar']}"
    )

    appointments = (
        c.table("appointments")
        .select("*")
        .eq("hospital_id", hospital_id)
        .order("appointment_date", desc=True)
        .execute().data or []
    )

    pending = [x for x in appointments if x["status"] == "pending"]
    approved = [x for x in appointments if x["status"] == "approved"]
    attended = [x for x in appointments if x["status"] == "attended"]
    no_show = [x for x in appointments if x["status"] == "no_show"]

    a, b, d, e = st.columns(4)

    a.metric("طلبات جديدة", len(pending))
    b.metric("مواعيد موافق عليها", len(approved))
    d.metric("تمت المعاينة", len(attended))
    e.metric("حالات غياب", len(no_show))

    st.divider()

    # فلاتر البحث
    st.subheader("🔎 البحث عن حجز")

    col1, col2 = st.columns(2)

    search = col1.text_input(
        "اسم المريض أو رقم الهاتف"
    )

    status_filter = col2.selectbox(
        "حالة الحجز",
        ["الكل"] + list(STATUS_AR.values())
    )

    filtered = appointments

    if search.strip():
        filtered = [
            x for x in filtered
            if search.strip().lower() in (
                (x["patient_name"] or "") +
                (x["patient_phone"] or "")
            ).lower()
        ]

    if status_filter != "الكل":
        selected_status = next(
            k for k, v in STATUS_AR.items()
            if v == status_filter
        )
        filtered = [
            x for x in filtered
            if x["status"] == selected_status
        ]

    st.subheader("📋 طلبات المرضى")

    if filtered:

        st.dataframe([
            {
                "المريض": x["patient_name"],
                "الهاتف": x["patient_phone"],
                "العيادة": x["clinic_id"],
                "الطبيب": x["doctor_id"],
                "التاريخ": x["appointment_date"],
                "رقم الدور": x["queue_number"],
                "نوع الحالة": CASE_AR[x["case_type"]],
                "الحالة": STATUS_AR[x["status"]],
                "الرسوم": x["fee_amount"]
            }
            for x in filtered
        ], use_container_width=True)

    else:
        st.info("لا توجد نتائج.")

    # إدارة الحجز المختار
    if not filtered:
        return

    st.divider()
    st.subheader("إدارة طلب الحجز")

    appt = st.selectbox(
        "اختر الحجز",
        filtered,
        format_func=lambda x: (
            f"{x['patient_name']} | "
            f"{x['appointment_date']} | "
            f"{STATUS_AR[x['status']]}"
        )
    )

    st.markdown("### بيانات المريض")

    a, b = st.columns(2)

    a.write(f"**الاسم:** {appt['patient_name']}")
    a.write(f"**الهاتف:** {appt['patient_phone']}")
    a.write(f"**السكن:** {appt['patient_residence']}")

    b.write(f"**نوع الحالة:** {CASE_AR[appt['case_type']]}")
    b.write(f"**سبب الزيارة:** {appt['visit_reason'] or 'غير محدد'}")
    b.write(f"**التشخيص المبدئي:** {appt['preliminary_diagnosis'] or 'غير محدد'}")

    st.write(f"**حالة الحجز:** {STATUS_AR[appt['status']]}")
    st.write(f"**رقم الدور:** {appt['queue_number']}")

    # روابط البطاقة الخاصة
    st.caption("صور البطاقة الشخصية محفوظة في التخزين الخاص.")

    if appt["status"] == "pending":

        st.divider()
        st.subheader("قرار المستشفى")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("✅ الموافقة على الحجز", use_container_width=True):
                run_action(
                    lambda: rpc("decide_appointment", {
                        "p_id": appt["id"],
                        "p_approve": True,
                        "p_reason": None
                    }),
                    "تمت الموافقة على الحجز وإشعار المريض."
                )

        with col2:
            reason = st.text_input(
                "سبب الرفض",
                key="reject_reason"
            )

            if st.button("❌ رفض الحجز", use_container_width=True):
                run_action(
                    lambda: rpc("decide_appointment", {
                        "p_id": appt["id"],
                        "p_approve": False,
                        "p_reason": reason
                    }),
                    "تم رفض الحجز وإشعار المريض."
                )

    if appt["status"] == "approved":

        st.divider()
        st.subheader("تسجيل حضور المريض")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("✅ تمت المعاينة", use_container_width=True):
                run_action(
                    lambda: rpc("mark_visit", {
                        "p_id": appt["id"],
                        "p_attended": True
                    }),
                    "تم تسجيل حضور المريض."
                )

        with col2:
            if st.button("⚠️ لم تتم المعاينة", use_container_width=True):
                run_action(
                    lambda: rpc("mark_visit", {
                        "p_id": appt["id"],
                        "p_attended": False
                    }),
                    "تم تسجيل غياب المريض."
                )

    # عرض حالة الحظر
    st.divider()
    st.subheader("🚫 حالة الحظر")

    banned = (
        c.table("patient_hospital_status")
        .select("*")
        .eq("hospital_id", hospital_id)
        .eq("is_banned", True)
        .execute().data or []
    )

    if banned:

        st.dataframe([
            {
                "رقم المريض": x["patient_id"],
                "عدد الغيابات": x["no_show_count"],
                "تاريخ الحظر": x["banned_at"]
            }
            for x in banned
        ], use_container_width=True)

        patient = st.selectbox(
            "اختر مريضاً لرفع الحظر",
            banned,
            format_func=lambda x: (
                f"{x['patient_id']} - "
                f"غيابات: {x['no_show_count']}"
            )
        )

        if st.button("🔓 رفع الحظر عن المريض"):

            run_action(
                lambda: rpc("lift_ban", {
                    "p_patient": patient["patient_id"]
                }),
                "تم رفع الحظر وإشعار المريض."
            )

    else:
        st.success("لا توجد حالات حظر حالياً.")


# =====================================================
# 12. تشغيل لوحة الوزارة
# =====================================================

def ministry_view(c, profile):

    st.sidebar.title("🏥 منصة شفاء")
    st.sidebar.caption("لوحة وزارة الصحة")

    menu = st.sidebar.radio(
        "القائمة الرئيسية",
        [
            "الرئيسية",
            "المستشفيات",
            "العيادات",
            "الأطباء",
            "الموظفون"
        ]
    )

    gov_data = get_data("governorates")

    govs = {
        x["name_ar"]: x["id"]
        for x in gov_data
    }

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


# =====================================================
# 13. تشغيل لوحة المستشفى
# =====================================================

def hospital_view(c, profile):

    st.sidebar.title("🏥 منصة شفاء")
    st.sidebar.caption("لوحة استقبال المستشفى")

    menu = st.sidebar.radio(
        "القائمة الرئيسية",
        [
            "استقبال المرضى"
        ]
    )

    if menu == "استقبال المرضى":
        reception_dashboard(c, profile)


# =====================================================
# 14. التشغيل الرئيسي
# =====================================================

def main():

    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))

    if not st.session_state.get("logged"):

        login_view()
        return

    c = client()
    profile = st.session_state.profile

    top1, top2 = st.columns([4, 1])

    with top1:
        st.markdown(
            f"**مرحباً {profile['full_name']}**"
        )

    with top2:
        if st.button("تسجيل الخروج"):
            try:
                c.auth.sign_out()
            finally:
                st.session_state.clear()
                st.rerun()

    if profile["role"] == "ministry_admin":
        ministry_view(c, profile)

    elif profile["role"] == "hospital_staff":
        hospital_view(c, profile)

    else:
        st.error("ليس لديك صلاحية الوصول.")


main()
