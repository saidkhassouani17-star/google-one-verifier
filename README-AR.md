# التشغيل على لينكس (نسخة مصلّحة)

## شنو كان الخطأ
الكود كان مكتوب لويندوز فقط:

| المشكلة | السبب | الإصلاح |
|---|---|---|
| `BrowserConnectError` — `IP: :9333` | `set_browser_path(r"C:\Program Files\...\chrome.exe")` مسار ويندوز، فما يلكى الكروم ولا يفتحه، وبعدين يحاول يتصل ببورت 9333 ويكون فاضي | `one/chrome_path.py` يلكى كروم تلقائيًا على لينكس/ماك/ويندوز، وإذا ما لكة يعطيك أمر التنصيب |
| `Failed to create ... File exists (17)` + `SingletonLock` | بروفايل واحد ثابت `dp_user_data` مستخدم من أكثر من تشغيل | كل تشغيل ياخذ مجلد بروفايل جديد، وتنظّف القديمة تلقائيًا |
| تعارض البورت | `set_local_port(9333)` ثابت | `auto_port(True)` بورت فاضي تلقائي (أو `BROWSER_PORT`) |
| ما يفتح على سيرفر | `headless(False)` والشاشة ماكو | يكتشف إذا ماكو `DISPLAY` ويشتغل headless تلقائي (`HEADLESS=0` يجبره يفتح نافذة) |
| كروم يرفض يشتغل بـ root | لازم `--no-sandbox` | ينضاف تلقائيًا على لينكس |
| `No module named playwright` وقت صنع الصورة | `requirements.txt` ناقص | انضاف + fallback: إذا ماكو playwright يستخدم كروم النظام عبر DrissionPage |

## التنصيب
```bash
cd google-one-verifier-linux
bash install.sh
```

أو يدويًا:
```bash
python3 -m pip install -r requirements.txt
# كروم (إذا مو منصّب)
wget -q -O /tmp/google-chrome.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo apt install -y /tmp/google-chrome.deb
```

## فحص البيئة قبل التشغيل
```bash
python3 check_env.py
```
لازم كل شي يطلع ✅ (خصوصًا `Chrome/Chromium`).

## التشغيل
```bash
python3 verify_one.py "https://services.sheerid.com/verify/67c8c14f5f17a83b745e3f82/?verificationId=xxxxxx"
```
أو بدون رابط ويطلب منك تلصقه:
```bash
python3 verify_one.py
```

## متغيرات البيئة (اختيارية)
```bash
export HEADLESS=0            # تبي تشوف المتصفح (يحتاج شاشة / Xvfb)
export BROWSER_PORT=9333     # تثبّت البورت بدل التلقائي
export CHROME_PATH=/usr/bin/google-chrome
export HTTPS_PROXY=http://127.0.0.1:7890   # أو PROXY / HTTP_PROXY
```

## ملاحظات مهمة
- **لازم بروكسي أمريكي**: SheerID يرفض إذا IP مو أمريكي (`fraudRulesReject`). خلي البروكسي أمريكي ويفضّل residential مو داتا سنتر.
- كل حساب Google عنده حد محاولات (تقريبًا 3). إذا طلع `verificationLimitExceeded` غيّر الحساب.
- أول تشغيل ياخذ وقت لأن كروم يحمّل الصفحة + ينتظر Turnstile. لا توقفه بسرعة.
- الملفات المولدة: `student_card.png` بداخل مجلد التشغيل.

## الملفات الجديدة/المعدّلة
```
one/chrome_path.py     ← جديد: يلكى كروم على أي نظام
one/browser_env.py     ← جديد: خيارات DrissionPage الموحّدة + اختيار الدولة
browser_automation.py  ← معدّل
dp_full_verify.py      ← معدّل
one/img_generator.py   ← معدّل (fallback للصورة)
requirements.txt       ← معدّل (+playwright)
check_env.py           ← جديد: فحص البيئة
install.sh             ← جديد: تنصيب كامل
```
