import os
import streamlit as st
from supabase import create_client

URL = os.getenv("SUPABASE_URL", "https://hzzqcwijjcakzsqobnva.supabase.co")
KEY = os.getenv("SUPABASE_KEY", "sb_publishable_9Tvtu5UKqeK94DI4BnNOJg_TS3hqR7x")

st.set_page_config(page_title="شفاء - لوحة الوزارة", page_icon="🏥", layout="wide", initial_sidebar_state="collapsed")
st.markdown("<style>.stApp{direction:rtl;text-align:right}</style>", unsafe_allow_html=True)

TYPE_AR = {"government": "حكومي", "private": "خاص"}


def client():
    if "client" not in st.session_state:
        st.session_state.client = create_client(URL, KEY)
    return st.session_state.client


def act(fn, msg):
    """نفّذ عملية، وأظهر الخطأ إن وُجد، وإلا حدّث الصفحة."""
    try:
        fn()
    except Exception as e:
        st.error(f"تعذّر التنفيذ: {getattr(e, 'message', e)}")
        return
    st.session_state.flash = msg
    st.rerun()


# ---------------- تسجيل الدخول ----------------
def login_view():
    st.title("🏥 منصة شفاء — لوحة الوزارة")
    with st.form("login"):
        email = st.text_input("الإيميل")
        pw = st.text_input("كلمة المرور", type="password")
        go = st.form_submit_button("دخول")
    if not go:
        return
    c = client()
    err = None
    try:
        res = c.auth.sign_in_with_password({"email": email, "password": pw})
        role = c.table("profiles").select("role").eq("id", res.user.id).single().execute().data["role"]
        if role != "ministry_admin":
            err = "هذا الحساب ليس حساب وزارة."
            c.auth.sign_out()
    except Exception as e:
        err = f"فشل الدخول: {getattr(e, 'message', e)}"
    if err:
        st.session_state.pop("client", None)
        st.error(err)
        return
    st.session_state.logged = True
    st.rerun()


# ---------------- المستشفيات ----------------
def hospitals_tab(c, govs):
    hs = c.table("hospitals").select("*").order("created_at").execute().data
    if hs:
        st.dataframe(
            [{"الاسم": h["name_ar"], "النوع": TYPE_AR[h["type"]], "الرسوم": h["booking_fee"],
              "العنوان": h["address"], "فعّال": h["is_active"]} for h in hs],
            use_container_width=True)
    else:
        st.info("لا توجد مستشفيات بعد.")

    st.subheader("➕ إضافة مستشفى")
    with st.form("add_h", clear_on_submit=True):
        name = st.text_input("اسم المستشفى")
        typ = st.radio("النوع", ["حكومي (حجز مجاني)", "خاص (رسوم رمزية)"], horizontal=True)
        gov = st.selectbox("المحافظة", list(govs))
        addr = st.text_input("العنوان")
        phone = st.text_input("الهاتف")
        fee = st.number_input("رسوم الحجز بالريال (للخاص فقط)", min_value=0.0, step=100.0)
        wallet = st.text_input("رقم محفظة المستشفى (للخاص فقط)")
        go = st.form_submit_button("إضافة")
    if go:
        if not name.strip():
            st.error("اكتب اسم المستشفى.")
        else:
            priv = typ.startswith("خاص")
            act(lambda: c.table("hospitals").insert({
                "name_ar": name.strip(), "type": "private" if priv else "government",
                "governorate_id": govs[gov], "address": addr, "phone": phone,
                "booking_fee": fee if priv else 0, "wallet_account": wallet if priv else None,
            }).execute(), "تمت إضافة المستشفى ✅")

    if not hs:
        return
    st.subheader("✏️ تعديل / حذف")
    h = st.selectbox("اختر المستشفى", hs, format_func=lambda x: x["name_ar"], key="sel_h")
    with st.form(f"edit_{h['id']}"):
        n = st.text_input("الاسم", h["name_ar"])
        a = st.text_input("العنوان", h["address"] or "")
        is_priv = h["type"] == "private"
        f = st.number_input("رسوم الحجز", value=float(h["booking_fee"]), min_value=0.0,
                            step=100.0, disabled=not is_priv)
        w = st.text_input("المحفظة", h["wallet_account"] or "", disabled=not is_priv)
        active = st.checkbox("المستشفى فعّال (يظهر للمرضى)", h["is_active"])
        save = st.form_submit_button("حفظ التعديلات")
    if save:
        act(lambda: c.table("hospitals").update({
            "name_ar": n, "address": a, "booking_fee": f if is_priv else 0,
            "wallet_account": w if is_priv else None, "is_active": active,
        }).eq("id", h["id"]).execute(), "تم الحفظ ✅")
    sure = st.checkbox("أؤكد حذف هذا المستشفى نهائياً")
    if st.button("🗑️ حذف المستشفى") and sure:
        act(lambda: c.table("hospitals").delete().eq("id", h["id"]).execute(),
            "تم الحذف. (إن كان له حجوزات فعطّله بدل الحذف)")


# ---------------- العيادات ----------------
def clinics_tab(c):
    hs = c.table("hospitals").select("id,name_ar").order("name_ar").execute().data
    if not hs:
        st.info("أضف مستشفى أولاً.")
        return
    h = st.selectbox("المستشفى", hs, format_func=lambda x: x["name_ar"], key="cl_h")
    cl = c.table("clinics").select("*").eq("hospital_id", h["id"]).order("name_ar").execute().data
    if cl:
        st.dataframe([{"العيادة": x["name_ar"], "فعّالة": x["is_active"]} for x in cl], use_container_width=True)
    with st.form("add_c", clear_on_submit=True):
        name = st.text_input("اسم العيادة (مثل: القلب، الباطنية)")
        go = st.form_submit_button("➕ إضافة عيادة")
    if go and name.strip():
        act(lambda: c.table("clinics").insert({"hospital_id": h["id"], "name_ar": name.strip()}).execute(),
            "تمت إضافة العيادة ✅")
    if cl:
        d = st.selectbox("حذف عيادة", cl, format_func=lambda x: x["name_ar"], key="cl_del")
        if st.button("🗑️ حذف العيادة"):
            act(lambda: c.table("clinics").delete().eq("id", d["id"]).execute(), "تم حذف العيادة")


# ---------------- الأطباء ----------------
def doctors_tab(c):
    hs = c.table("hospitals").select("id,name_ar").order("name_ar").execute().data
    if not hs:
        st.info("أضف مستشفى أولاً.")
        return
    h = st.selectbox("المستشفى", hs, format_func=lambda x: x["name_ar"], key="dr_h")
    cl = c.table("clinics").select("id,name_ar").eq("hospital_id", h["id"]).execute().data
    if not cl:
        st.info("أضف عيادات لهذا المستشفى أولاً.")
        return
    cmap = {x["id"]: x["name_ar"] for x in cl}
    dr = c.table("doctors").select("*").eq("hospital_id", h["id"]).order("full_name").execute().data
    if dr:
        st.dataframe([{"الطبيب": d["full_name"], "العيادة": cmap.get(d["clinic_id"]),
                       "التخصص": d["specialty"], "السعة اليومية": d["daily_capacity"],
                       "فعّال": d["is_active"]} for d in dr], use_container_width=True)
    with st.form("add_d", clear_on_submit=True):
        name = st.text_input("اسم الطبيب")
        clinic = st.selectbox("العيادة", cl, format_func=lambda x: x["name_ar"])
        spec = st.text_input("التخصص")
        cap = st.number_input("عدد المرضى يومياً", min_value=1, value=30)
        go = st.form_submit_button("➕ إضافة طبيب")
    if go and name.strip():
        act(lambda: c.table("doctors").insert({
            "hospital_id": h["id"], "clinic_id": clinic["id"], "full_name": name.strip(),
            "specialty": spec, "daily_capacity": int(cap)}).execute(), "تمت إضافة الطبيب ✅")
    if dr:
        d = st.selectbox("تعديل / حذف طبيب", dr, format_func=lambda x: x["full_name"], key="dr_sel")
        act_on = st.checkbox("الطبيب فعّال", d["is_active"], key=f"act_{d['id']}")
        col1, col2 = st.columns(2)
        if col1.button("💾 حفظ الحالة"):
            act(lambda: c.table("doctors").update({"is_active": act_on}).eq("id", d["id"]).execute(), "تم الحفظ")
        if col2.button("🗑️ حذف الطبيب"):
            act(lambda: c.table("doctors").delete().eq("id", d["id"]).execute(), "تم حذف الطبيب")


# ---------------- موظفو المستشفيات ----------------
def staff_tab(c):
    hs = c.table("hospitals").select("id,name_ar").order("name_ar").execute().data
    st.subheader("الموظفون الحاليون")
    staff = c.table("profiles").select("full_name,hospitals!hospital_id(name_ar)").eq("role", "hospital_staff").execute().data
    if staff:
        st.dataframe([{"الموظف": s["full_name"], "المستشفى": (s.get("hospitals") or {}).get("name_ar")}
                      for s in staff], use_container_width=True)
    else:
        st.info("لا يوجد موظفون بعد.")
    if not hs:
        return
    st.subheader("➕ إنشاء حساب موظف مستشفى وربطه")
    with st.form("add_s", clear_on_submit=True):
        name = st.text_input("اسم الموظف")
        email = st.text_input("الإيميل")
        pw = st.text_input("كلمة المرور (6 أحرف فأكثر)", type="password")
        h = st.selectbox("المستشفى", hs, format_func=lambda x: x["name_ar"])
        go = st.form_submit_button("إنشاء وربط")
    if go and email and name:
        def create():
            tmp = create_client(URL, KEY)  # عميل منفصل حتى لا نخرج من حسابك
            try:
                tmp.auth.sign_up({"email": email, "password": pw})
            except Exception as e:
                if "already" not in str(e).lower():
                    raise
            c.rpc("link_staff_by_email", {"p_email": email, "p_hospital": h["id"], "p_name": name}).execute()
        act(create, "تم إنشاء حساب الموظف وربطه بالمستشفى ✅")


# ---------------- التشغيل ----------------
def safe(fn, *args):
    try:
        fn(*args)
    except Exception as e:
        st.error(f"خطأ: {type(e).__name__}: {getattr(e, 'message', '') or e.args}")


def main_view():
    c = client()
    top1, top2 = st.columns([4, 1])
    top1.title("🏥 شفاء — وزارة الصحة")
    if top2.button("تسجيل الخروج"):
        c.auth.sign_out()
        st.session_state.clear()
        st.rerun()
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))
    govs = {g["name_ar"]: g["id"] for g in c.table("governorates").select("*").order("id").execute().data}
    t1, t2, t3, t4 = st.tabs(["🏥 المستشفيات", "🩺 العيادات", "👨‍⚕️ الأطباء", "👤 الموظفون"])
    with t1:
        safe(hospitals_tab, c, govs)
    with t2:
        safe(clinics_tab, c)
    with t3:
        safe(doctors_tab, c)
    with t4:
        safe(staff_tab, c)


if st.session_state.get("logged"):
    main_view()
else:
    login_view()
