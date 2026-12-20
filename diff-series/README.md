# ديف | Diff — مسلسل different+ الكرتوني

## الحلقة ١ «بجيب ١٠٠» — مسودة متحركة (بدون أصوات)
| الملف | وش هو |
|---|---|
| `diff/episode1.md` | القصة والحوار والمواقف وقائمة اللقطات |
| `diff/VOICES_ElevenLabs.md` | سطور كل شخصية جاهزة لـ ElevenLabs |
| `diff/ep1.html` | صفحة الحلقة: حركة الكاميرا والترجمة والمؤثرات (render(t)) |
| `diff/shots/` | ١٢ لقطة مقصوصة من اللوحات ومكبّرة ٤ مرات |
| `refs/` | صور الشخصيات الأصلية (مراجع لثبات الشكل) |
| `video/ep1_score.py` | الموسيقى والمؤثرات الأصلية → `audio/ep1_music.wav` و `audio/ep1_sfx.wav` |
| `video/ep1_mix.py` | توازن الموسيقى والمؤثرات → `audio/ep1_premix.wav` |
| `video/ep1_voice.py` | يقص ملفات الأصوات ويحط كل سطر في وقته → `audio/ep1_vo.wav` |
| `video/render_par.js` | تصدير الفيديو 60 فريم (Playwright + ffmpeg) |

## إعادة التصدير
```bash
cd diff-series/video && mkdir -p audio && python3 ep1_score.py && python3 ep1_mix.py
node render_par.js ../diff/ep1_silent.mp4 138 ../diff/ep1.html 60 4
```
الفيديوهات نفسها مو محفوظة هنا لأنها كبيرة، وتتصدّر من جديد بالأوامر فوق.
