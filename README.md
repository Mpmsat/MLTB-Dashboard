# داشبورد MLTB | MLTB Dashboard

داشبورد وب مستقل برای پایش و کنترل محدود تسک‌های ربات [mirror-leech-telegram-bot](https://github.com/anasty17/mirror-leech-telegram-bot). رابط کاربری واکنش‌گراست و سرویس داشبورد در کانتینر Docker جداگانه اجرا می‌شود.

**وضعیت فعلی: نسخه توسعه‌ای؛ هنوز روی VPS واقعی نصب و آزمایش نشده است.** داده ساختگی نمایش داده نمی‌شود. تا زمانی که پل داخل فرایند MLTB نصب نشود، اطلاعات زنده در دسترس نخواهد بود.

- پورت پیش‌فرض: `8088`
- ورود: نام کاربری و رمز عبور HTTP Basic
- اتصال هسته: پل API داخل همان فرایند MLTB
- خط مبنای سازگاری: commit `7cd30a4d8a4ea0661e3d26753d162cce7a38f97d`
- راهنمای انگلیسی: [English installation guide](docs/INSTALL_EN.md)

## قابلیت‌ها و وضعیت

| قابلیت | وضعیت |
|---|---|
| رابط واکنش‌گرا، تم روشن/تاریک، سه زبان | پیاده‌سازی اولیه |
| ورود و کانتینر مستقل Docker | پیاده‌سازی اولیه |
| نمایش تسک‌ها و آمار سرور | نیازمند نصب و تست پل |
| لغو تسک | endpoint محدودشده؛ نیازمند تست واقعی |
| انتخاب فایل/پوشه تورنت | متصل به endpoint موجود MLTB؛ نیازمند تست |
| تاریخچه و گزارش خطا | هنوز پیاده‌سازی نشده |
| به‌روزرسانی و rollback خودکار | هنوز پیاده‌سازی نشده؛ روش دستی پایین آمده |

## راهنمای نصب فارسی

### پیش‌نیازها
- Ubuntu VPS با Docker Engine و افزونه Docker Compose
- دسترسی SSH با کاربری که اجازه اجرای Docker دارد
- ربات MLTB موجود و فعال
- پشتیبان از پوشه و image فعلی MLTB
- نسخه MLTB مطابق commit بالا؛ برای نسخه‌های دیگر ابتدا باید سازگاری بررسی شود.

### مرحله ۱ ـ دریافت پروژه داشبورد
به سرور وصل شو و دستورات زیر را اجرا کن:

```bash
cd /opt
git clone https://github.com/Mpmsat/MLTB-Dashboard.git
cd MLTB-Dashboard
```

اگر پوشه از قبل وجود دارد:

```bash
cd /opt/MLTB-Dashboard
git pull --ff-only
```

### مرحله ۲ ـ تهیه پشتیبان از MLTB
**قبل از هر تغییری در سورس یا کانتینر ربات، پشتیبان بگیر.** مسیر واقعی پوشه MLTB خودت را جایگزین `/root/mirrorbot` کن:

```bash
cd /root
tar -czf mirrorbot-backup-$(date +%F-%H%M).tar.gz mirrorbot
docker inspect heuristic_pike > /root/mltb-container-inspect.json
docker image inspect mltb > /root/mltb-image-inspect.json
```

نام کانتینر و image ممکن است در سرور تو متفاوت باشد؛ قبل از اجرا با `docker ps` و `docker images` بررسی کن. فایل پشتیبان را در محل امن نگه دار.

### مرحله ۳ ـ نصب پل داخل MLTB
این مرحله به تغییر کنترل‌شده در سورس MLTB و بازسازی image ربات نیاز دارد؛ چون اشیای تسک در حافظه همان فرایند Python هستند و کانتینر مستقل داشبورد نمی‌تواند مستقیماً آن‌ها را بخواند.

اسکریپت نصب‌کننده نسخه و ساختار سورس را بررسی می‌کند، از فایل `web/wserver.py` نسخه پشتیبان می‌گیرد و سپس فایل پل را نصب می‌کند. اگر `UPSTREAM_REPO` در `config.py` فعال یا پویا باشد، نصب را متوقف می‌کند؛ چون `update.py` می‌تواند تغییرات محلی را با `git reset --hard` پاک کند. تنظیمات MongoDB را نیز باید بررسی کنی:

```bash
cd /opt/MLTB-Dashboard
python3 bridge/apply_mltb_patch.py --mltb-dir /root/mirrorbot
```

اگر اسکریپت نسخه یا ساختار مورد انتظار را تشخیص نداد، متوقف می‌شود؛ آن را با ویرایش دستی دور نزن. خروجی را بررسی کن. این دستور به‌تنهایی ربات را restart نمی‌کند.

**هشدار به‌روزرسانی خودکار MLTB:** در نسخه مبنا، `start.sh` ابتدا `update.py` را اجرا می‌کند. اگر `UPSTREAM_REPO` تنظیم شده باشد، updater می‌تواند سورس محلی را با نسخه remote جایگزین کند و patch داشبورد را حذف کند. پیش از rebuild باید این گزینه در `config.py` و تنظیمات ذخیره‌شده MongoDB بررسی شود. تغییر upstream یا خاموش‌کردن updater باید آگاهانه و با حفظ روش به‌روزرسانی فعلی انجام شود.

### مرحله ۴ ـ تنظیم توکن مشترک
یک توکن تصادفی قوی بساز:

```bash
openssl rand -hex 32
```

مقدار را در متغیر محیطی `DASHBOARD_API_TOKEN` برای **فرایند MLTB** قرار بده و همان مقدار را در فایل `.env` داشبورد با نام `MLTB_API_TOKEN` بگذار. این دو مقدار باید دقیقاً یکسان باشند. توکن را در GitHub، پیام تلگرام یا فایل عمومی قرار نده.

نحوه افزودن متغیر محیطی به کانتینر MLTB به روش اجرای فعلی آن بستگی دارد. قبل از بازسازی کانتینر، تنظیمات واقعی اجرای فعلی را بررسی و حفظ کن؛ اجرای ساده یک کانتینر جدید ممکن است تنظیمات، volumeها یا شبکه فعلی را از بین ببرد. **تا وقتی دستور اجرای فعلی ربات بررسی نشده، کانتینر فعلی را حذف نکن.**

### مرحله ۵ ـ تنظیم داشبورد
```bash
cd /opt/MLTB-Dashboard
cp .env.example .env
nano .env
```

این موارد را تغییر بده:
- `DASHBOARD_USERNAME`: نام کاربری دلخواه
- `DASHBOARD_PASSWORD`: رمز طولانی و تصادفی؛ مقدار نمونه را نگه ندار
- `DASHBOARD_PUBLIC_ORIGIN`: برای دسترسی امن از طریق تونل SSH برابر `http://localhost:8088`؛ در نصب پشت دامنه HTTPS، آدرس کامل همان دامنه
- `MLTB_API_URL`: آدرس API وب MLTB از دید کانتینر داشبورد؛ مقدار نمونه `http://host.docker.internal:80` است و فقط در صورت فعال بودن وب‌سرور MLTB روی پورت 80 درست خواهد بود.
- `MLTB_API_TOKEN`: همان توکن مرحله قبل
- `MLTB_VERIFY_TLS`: برای آدرس HTTPS گواهی را اعتبارسنجی می‌کند؛ برای آدرس HTTP داخلی کاربردی ندارد.

### مرحله ۶ ـ اجرا
```bash
docker compose config
docker compose up -d --build
docker compose ps
docker compose logs --tail=100 dashboard
```

پورت به‌صورت پیش‌فرض فقط روی `127.0.0.1:8088` منتشر می‌شود تا پنل بدون TLS روی اینترنت عمومی قرار نگیرد.

### مرحله ۷ ـ بازکردن پنل از موبایل یا کامپیوتر
از دستگاه خود یک تونل SSH بساز:

```bash
ssh -L 8088:127.0.0.1:8088 root@SERVER_IP
```

تا زمانی که اتصال SSH باز است، در مرورگر همان دستگاه آدرس زیر را باز کن:

```
http://localhost:8088
```

با نام کاربری و رمز مرحله ۵ وارد شو. برای دسترسی دائمی از اینترنت، ابتدا دامنه و HTTPS و reverse proxy را تنظیم کن؛ پورت خام HTTP را عمومی نکن.

### مرحله ۸ ـ بررسی اتصال
بعد از نصب پل و تنظیم توکن، صفحه را Refresh کن. وضعیت اتصال باید موفق باشد و تسک‌ها/آمار از MLTB خوانده شوند. اگر خطای اتصال دیدی، ابتدا لاگ‌ها را ببین:

```bash
docker compose logs --tail=200 dashboard
docker logs --tail=200 <MLTB_CONTAINER_NAME>
```

**تا قبل از مشاهده داده زنده و آزمایش کنترل‌شده، داشبورد را برای لغو تسک‌های مهم به کار نبر.**

## به‌روزرسانی داشبورد
```bash
cd /opt/MLTB-Dashboard
git pull --ff-only
docker compose up -d --build
```

قبل از به‌روزرسانی، فایل `.env` و داده‌های volume را پشتیبان بگیر. فایل `.env` را با نسخه GitHub جایگزین نکن.

## بازگشت به نسخه قبل
قبل از به‌روزرسانی، شناسه commit فعلی را ثبت کن:

```bash
git rev-parse HEAD
```

برای بازگشت به commit ثبت‌شده:

```bash
git checkout <PREVIOUS_COMMIT_SHA>
docker compose up -d --build
```

پس از اتمام، برای ادامه توسعه به شاخه اصلی برگرد:

```bash
git switch main
```

## محدودیت‌ها و امنیت
- پل API باید فقط از شبکه خصوصی/داخلی قابل دسترسی باشد و توکن قوی داشته باشد.
- داشبورد را پشت HTTPS قرار بده؛ Basic Auth روی HTTP عمومی امن نیست.
- پورت وب MLTB و APIهای آن را بی‌دلیل به اینترنت باز نگذار.
- لغو تسک عملیاتی تغییردهنده است؛ ابتدا با یک تسک آزمایشی بررسی شود.
- بخش تورنت فقط برای انتخاب فایل‌های یک تسک موجود است؛ قابلیت مدیریت تورنت دیگری اضافه نشده است.
- تاریخچه تکمیل‌شده‌ها و خطاها هنوز به backend متصل نیست.
- فایل `.env`، توکن‌ها، تنظیمات محرمانه ربات و فایل‌های پشتیبان را commit نکن.

## منابع انگلیسی
- [MLTB upstream repository](https://github.com/anasty17/mirror-leech-telegram-bot)
- [Docker Engine installation](https://docs.docker.com/engine/install/ubuntu/)
- [Docker Compose plugin](https://docs.docker.com/compose/install/linux/)
- [Docker Compose documentation](https://docs.docker.com/compose/)
- [FastAPI deployment concepts](https://fastapi.tiangolo.com/deployment/)
- [GitHub: cloning a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository)
