# Taranj Warehouse | انبارداری ترنج

بازطراحی Python/PySide6 برنامه قدیمی C# WPF. رابط راست‌چین، SQLite، ثبت ورود/خروج، گزارش، Excel، پشتیبان‌گیری و نقش‌های کاربری.

## اجرای توسعه

1. Python 3.10 یا جدیدتر را نصب کنید.
2. در پوشه پروژه محیط مجازی بسازید:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python main.py
   ```
3. در اولین اجرا حساب مدیر اولیه را بسازید. رمز عبور حداقل ۱۰ نویسه است؛ رمز پیش‌فرضی در برنامه وجود ندارد.

## مسیر داده‌ها

در ویندوز پایگاه داده و نسخه‌های پشتیبان در `%PROGRAMDATA%\TaranjWarehouse` نگهداری می‌شوند. فایل دیتابیس در پوشه پروژه قرار نمی‌گیرد.

## ساخت EXE با GitHub Actions (بدون Python روی کامپیوتر مقصد)

1. در GitHub یک repository جدید بسازید.
2. تمام محتویات این پوشه را در repository آپلود کنید؛ ساختار `.github/workflows/build.yml` را حفظ کنید.
3. از تب **Actions** گردش‌کار **Build Taranj Warehouse (Windows EXE)** را انتخاب کنید.
4. روی **Run workflow** و سپس دکمه سبز اجرای workflow کلیک کنید. Push روی شاخه `main` یا `master` نیز ساخت را فعال می‌کند.
5. پس از سبز شدن اجرا، وارد صفحه همان اجرای workflow شوید.
6. پایین صفحه در بخش **Artifacts** فایل `TaranjWarehouse-Windows-x64` را دانلود و ZIP را استخراج کنید.
7. فایل `TaranjWarehouse.exe` داخل ZIP قرار دارد.

### فرمان دقیق PyInstaller

```powershell
pyinstaller --noconfirm --clean --onefile --windowed --name TaranjWarehouse --icon assets/icon.ico --add-data "assets;assets" --collect-all PySide6 --hidden-import jdatetime main.py
```

ساخت روی Windows runner انجام می‌شود؛ برای اجرای EXE نیازی به نصب Python نیست. داده‌های SQLite در مسیر ProgramData ذخیره می‌شوند و همراه EXE بسته‌بندی نمی‌شوند.

## نکات مهاجرت

- طرح اصلی جدول‌ها و محدودیت‌های تراکنش از PDF حفظ شده است.
- کد ورود، تراکنش‌ها و داده‌های انبار قدیمی باید قبل از استفاده عملیاتی از دیتابیس قدیمی به نسخه جدید منتقل و تطبیق داده شوند. این پروژه به‌صورت خودکار فایل دیتابیس C# را بدون بررسی نسخه/ساختار وارد نمی‌کند.
- هش PBKDF2 کاربران قدیمی در صورت ورود موفق شناسایی و به bcrypt ارتقا داده می‌شود.
- تاریخ‌ها در SQLite به میلادی ISO ذخیره و در خروجی‌های رابط کاربری به شمسی نمایش داده می‌شوند.
- برای PDF فارسی، فایل فونت فارسی در `assets/Vazirmatn-Regular.ttf` قرار دهید. اگر فونت موجود نباشد، فونت جایگزین PDF ممکن است فارسی را درست نمایش ندهد.
