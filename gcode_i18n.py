"""طبقة الترجمة (عربي مصري / إنجليزي). حط الملف جنب main.py."""
import base64
import functools
import re
from pathlib import Path

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

# إنجليزي|عربي  (ضيف أي نص ناقص هنا، سطر لكل جملة)
_RAW = """
Build your profile|ابني بروفايلك
Tell us a little about yourself so we can match you with the right trainings.|عرّفنا بنفسك شوية عشان نرشح لك التدريبات المناسبة.
About you|عنك
Tell us about your studies|كلمنا عن دراستك
Your university and level help us pick the right trainings.|جامعتك ومرحلتك بيساعدونا نختار التدريبات المناسبة.
Interests|الاهتمامات
What are you interested in?|إيه اللي مهتم بيه؟
Write your interests or tap a suggestion. We use them to recommend tracks.|اكتب اهتماماتك أو دوس على اقتراح. بنستخدمها عشان نرشح لك تراكات.
Your style|أسلوبك
How do you like to work?|بتحب تشتغل إزاي؟
There are no right or wrong answers. Pick what feels most like you.|مفيش إجابة صح أو غلط. اختار الأقرب ليك.
Quick skills|مهارات سريعة
A few mini challenges|شوية تحديات صغيرة
Short puzzles and one open question. Choose Not sure if you want to skip one.|ألغاز قصيرة وسؤال مفتوح. لو عايز تعدّي واحد اختار مش متأكد.
Choose your track|اختار التراك
Here are all the tracks. The ones that fit your answers are marked, and the rest are still open to you.|دي كل التراكات. المناسب لإجاباتك متعلّم عليه، والباقي متاح ليك برضه.
Continue|كمّل
See my matches|شوف ترشيحاتي
Complete My Profile|خلّص البروفايل
Skip the quiz|تخطي الاختبار
Select this track|اختار التراك ده
Selected|تم الاختيار
Live preview|معاينة مباشرة
Profile strength|اكتمال البروفايل
Your Name|اسمك
Your university|جامعتك
Your interests will appear here|اهتماماتك هتظهر هنا
Your track will appear here|التراك هيظهر هنا
Your track|التراك بتاعك
Trainings for you|تدريبات ليك
Quick add|إضافة سريعة
Please enter your phone number.|اكتب رقم موبايلك.
Please enter your university or college.|اكتب اسم جامعتك أو كليتك.
Add at least one interest to continue.|ضيف اهتمام واحد على الأقل عشان تكمل.
Please choose a track to finish.|اختار تراك عشان تخلص.
Enter a valid Egyptian mobile number, like 01012345678.|اكتب رقم موبايل مصري صحيح، زي 01012345678.
Delete|مسح
Show|إظهار
Hide|إخفاء
Cancel|إلغاء
Back|رجوع
Next|التالي
Prev|السابق
Search|بحث
Save Changes|حفظ التعديلات
Saved.|اتحفظ.
Yes, delete|أيوه، امسح
Confirm delete|تأكيد المسح
Reject|رفض
Sign in|تسجيل الدخول
Create account|إنشاء حساب
Back to sign in|رجوع لتسجيل الدخول
Password|كلمة السر
Reset Password|تغيير كلمة السر
Continue with Google|كمّل بحساب جوجل
Full Name|الاسم بالكامل
Phone Number|رقم الموبايل
Contact Email|البريد الإلكتروني
Password must be at least 8 characters.|كلمة السر لازم تكون 8 حروف على الأقل.
Passwords do not match.|كلمتين السر مش زي بعض.
Send code on WhatsApp|ابعت الكود على واتساب
Send a new code|ابعت كود جديد
Verification code|كود التأكيد
Verify|تأكيد
Complete your profile first.|كمّل بياناتك الأول.
Complete Profile|كمّل البيانات
Profile updated!|بياناتك اتحدثت!
Profile not found.|الحساب مش موجود.
Profile photo|صورة الحساب
Save photo|حفظ الصورة
Upload photos|ارفع صور
University / College|الجامعة / الكلية
University / Institution|الجامعة / المؤسسة
Major / Department|التخصص / القسم
Study Level|المرحلة الدراسية
Your Interests|اهتماماتك
Your Track|التراك بتاعك
Student|طالب
Doctor|دكتور
Track|تراك
Specialty Track|تراك التخصص
Academic Title|اللقب العلمي
Years of Experience|سنين الخبرة
Topics You Teach|المواضيع اللي بتدرّسها
About You|نبذة عنك
Bio|نبذة
Level|المستوى
Menu|القائمة
Settings|الإعدادات
Trainings|التدريبات
Training|التدريب
Requests|الطلبات
History|السجل
Offers|العروض
Questions|الأسئلة
Question|السؤال
Quizzes|الاختبارات
Results|النتايج
Playlist|قائمة الدروس
Permissions|الصلاحيات
For You|ترشيحات ليك
Browse All|كل التدريبات
See all|عرض الكل
Nothing here yet.|لسه مفيش حاجة هنا.
No data yet.|لسه مفيش بيانات.
Access denied.|مش مسموح لك بالدخول.
You do not have permission to open this page.|ملكش صلاحية تفتح الصفحة دي.
Request Access|اطلب الاشتراك
Request Again|اطلب تاني
Subscribe|اشترك
Invite friends|ادعي أصحابك
Open Training Page|افتح صفحة التدريب
Open Playlist Page|افتح صفحة الدروس
Your seat is confirmed.|مكانك اتحجز.
This training is full.|التدريب ده اكتمل.
Your request was rejected by the admin.|الإدارة رفضت طلبك.
Price (EGP)|السعر (جنيه)
Title|العنوان
Training Title|اسم التدريب
Description|الوصف
Description (optional)|الوصف (اختياري)
Duration|المدة
Location|المكان
Start Date|تاريخ البداية
Seats (0 = unlimited)|عدد الأماكن (0 = بلا حد)
Status|الحالة
Format|نظام التدريب
Cover Image|صورة الغلاف
Save Training|حفظ التدريب
Create Training|إنشاء تدريب
Create New Training|إنشاء تدريب جديد
Add a Training|إضافة تدريب
Edit This Training|تعديل التدريب
Add a Doctor|إضافة دكتور
Add New Doctor|إضافة دكتور جديد
Save Doctor|حفظ الدكتور
Manage Tracks|إدارة التراكات
Add Track|إضافة تراك
Manage Videos|إدارة الفيديوهات
Upload New Video|ارفع فيديو جديد
Add funds|اشحن رصيد
Add funds to your wallet|اشحن محفظتك
How do you want to pay?|تحب تدفع إزاي؟
Screenshot of the transfer|صورة التحويل
Send receipt|ابعت الإيصال
Pending|قيد المراجعة
Paid|مدفوع
Not paid yet|لسه ما اتدفعش
Top-ups|عمليات الشحن
Balances|الأرصدة
Export CSV|تصدير CSV
Download CSV|تحميل CSV
Start quiz|ابدأ الاختبار
Submit answers|سلّم الإجابات
Please answer every question.|جاوب على كل الأسئلة.
Review your answers|راجع إجاباتك
Reply|رد
Post|نشر
Message|الرسالة
Write the question.|اكتب السؤال.
Save rating|حفظ التقييم
Stars|النجوم
Comment (optional)|تعليق (اختياري)
Study group chat|شات المذاكرة
Code|الكود
Discount %|نسبة الخصم %
Create Coupon|إنشاء كوبون
"""
AR = dict(line.split("|", 1) for line in _RAW.strip().splitlines())


def get_lang():
    return st.session_state.get("lang") or st.query_params.get("lang", "ar")


def tr_text(s):
    if not isinstance(s, str) or get_lang() != "ar":
        return s
    key = s.strip()
    step = re.fullmatch(r"Step (\d+) of (\d+)", key)
    if step:
        return f"خطوة {step[1]} من {step[2]}"
    return s.replace(key, AR[key], 1) if key in AR else s


def tr_html(s):
    """بيترجم النص اللي بين التاجات بس، ومش بيلمس CSS أو JavaScript."""
    if not isinstance(s, str) or get_lang() != "ar":
        return s
    if "<" not in s:
        return tr_text(s)
    parts = re.split(r"(<style.*?</style>|<script.*?</script>|<[^>]*>)", s, flags=re.S | re.I)
    return "".join(p if p.startswith("<") else tr_text(p) for p in parts)


_LABEL = ("button form_submit_button download_button link_button text_input text_area number_input "
          "date_input file_uploader checkbox toggle expander success error warning info caption "
          "subheader title header toast spinner metric").split()
_OPTIONS = ("selectbox", "radio", "multiselect")


def _wrap(name, fn):
    @functools.wraps(fn)
    def inner(self, *args, **kw):
        args = list(args)
        if name == "tabs":
            if args:
                args[0] = [tr_text(x) for x in args[0]]
        elif args:
            args[0] = tr_html(args[0])
        for k in ("label", "body", "help", "placeholder"):
            if k in kw:
                kw[k] = tr_html(kw[k])
        if name in _OPTIONS:  # القيمة الأصلية بتفضل إنجليزي، العرض بس اللي بيتترجم
            fmt = kw.get("format_func", str)
            kw["format_func"] = lambda v: tr_text(fmt(v))
        return fn(self, *args, **kw)
    return inner


def install():
    if getattr(DeltaGenerator, "_gc_i18n", False):
        return
    names = _LABEL + list(_OPTIONS) + ["tabs", "markdown", "html"]
    for name in names:
        if hasattr(DeltaGenerator, name):
            setattr(DeltaGenerator, name, _wrap(name, getattr(DeltaGenerator, name)))
            if name != "spinner" and hasattr(st, name):
                setattr(st, name, getattr(st._main, name))
    DeltaGenerator._gc_i18n = True


# الخطوط: ملفات OTF لازم تكون جنب الملف ده. بتتطبق على الحروف العربي بس.
@functools.lru_cache(maxsize=1)
def _font_css():
    faces = ""
    for family, name in (("GC Body", "Guesswhat-Exceptional.otf"), ("GC Head", "thmanyahsans-Bold.otf")):
        path = Path(__file__).with_name(name)
        if path.exists():
            data = base64.b64encode(path.read_bytes()).decode()
            faces += (f"@font-face{{font-family:'{family}';src:url(data:font/otf;base64,{data}) format('opentype');"
                      "font-display:swap;unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF;}")
    return "<style>" + faces + """
:root {
  --font-body: 'GC Body', 'Inter', 'Cairo', sans-serif !important;
  --font-display: 'GC Head', 'Plus Jakarta Sans', 'Cairo', sans-serif !important;
  --btn-font: 'GC Body', 'Plus Jakarta Sans', 'Cairo', sans-serif !important;
}
h1, h2, h3, h4, .main-heading, .section-heading, .qz-sum-h, .qz-group {
  font-family: var(--font-display) !important;
}
.qz-t, .qz-h, .qz-note, .qz-banner { font-family: var(--font-body) !important; }
</style>"""


_RTL_CSS = """<style>
[data-testid="stMain"], [data-testid="stSidebarContent"] { direction: rtl; text-align: right; }
pre, code, input[type="number"], input[type="password"], input[type="email"] { direction: ltr; }
</style>"""


def render_switch():
    cur = get_lang()
    label = "English" if cur == "ar" else "العربي"
    if st.sidebar.button("🌐 " + label, key="gc_lang_btn", use_container_width=True):
        st.session_state["lang"] = st.query_params["lang"] = "en" if cur == "ar" else "ar"
        st.rerun()
    st.session_state["lang"] = cur
    st.markdown(_font_css(), unsafe_allow_html=True)
    if cur == "ar":
        st.markdown(_RTL_CSS, unsafe_allow_html=True)
