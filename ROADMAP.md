# Roadmap / نقشه راه

- [ ] M1: Moonraker read-only integration, atomic layer checkpoints, file discovery / ارتباط و ثبت لایه
- [ ] M2: G-code parser, Z calculator, variable layers / پارسر و محاسبه ارتفاع
- [ ] M3: Verified Z modes, safe XY homing, precision jog / بازیابی محور و جاگ
- [ ] M4: Viewer, line/arc matching, partial extrusion / نمایش و تشخیص مسیر
- [ ] M5: Modal state, overlap, purge, dry run, separate recovery file / تولید فایل و ایمنی
- [ ] M6: Repeated recovery, multi-object, validation, supervised tests / آزمون و بازیابی چندباره
- [ ] M7: Offline bilingual UI, installation and release / رابط دوزبانه و انتشار

All milestones are planned, not implemented. / همه مراحل پیشنهادی و پیاده‌سازی نشده‌اند.

## Tracking architecture update / تغییر معماری
Event-based macros are the only automatic layer tracking method. No polling. Experimental macros committed; durable job identity bridge and validation pending. / فقط ثبت رویدادمحور؛ اتصال هویت فایل و آزمون باقی مانده است.
