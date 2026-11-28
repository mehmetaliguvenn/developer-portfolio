# Testing and evidence

[Project](README.md) · [Architecture](ARCHITECTURE.md) · [Türkçe anlatım](TEKNIK-DETAYLAR.tr.md)

MAG TV uses different tools for application logic, Android behavior, browser flows, database authorization and graphics correctness. A screenshot documents the interface; a test result describes a specific scenario and revision.

## Tools actually present in the project

| Layer | Tool | What it checks | Source evidence |
| :--- | :--- | :--- | :--- |
| Web logic | Node.js built-in test runner and strict assertions | Playback sync, room recovery, chat, subtitles, capture and enhancement policies | Web `package.json`, `tests/*.test.mjs` |
| Android unit behavior | JUnit 4 and Robolectric | UI states, native policies, audio processing, subtitle transfer and TV behavior in a simulated Android environment | Android `app/build.gradle`, `app/src/test/` |
| Plain Java logic | Java test fixtures and shell runner | Hybrid source planning, playlists, playback and remote-control rules | Android `tests/*.java`, `scripts/test_hybrid.sh` |
| Browser interaction | Playwright with Chromium | Layout, room controls, navigation, fullscreen and media scenarios | Web `qa/`, Android browser-check scripts |
| Deterministic media fixtures | FFmpeg | Generate known video and audio inputs for browser QA | Web room-regression workflow and fixture script |
| Backend behavior | PostgreSQL transactional SQL tests | Role boundaries, room actions, pairing, screen sharing and cascade cleanup | Web `tests/authorization.sql`, `tests/room-cleanup.sql` |
| WebRTC media engine | `@roamhq/wrtc` | Local synthetic audio/video transport, late joins and connection cleanup using the production room-screen class | Web `qa/rtc/verify.mjs` |
| Script and release tooling | Python `unittest` | Emulator preparation, workflow rules, update manifests and evidence helpers | Android `tests/test_*.py` |
| Graphics correctness | Python, NumPy, Mesa EGL / OpenGL ES | Shader output comparisons, texture handling and rendering-plan checks | Web `qa/verify-cnn-egl.py`; Android `scripts/verify_mobile_cnn.py`, `scripts/verify_tv_sharpness.py` |
| Device workflows | Android Emulator, ADB and Python scripts | Phone/TV startup, navigation and selected playback acceptance scenarios | Android mobile and TV emulator workflows |
| Automation | GitHub Actions | Reproduce selected build/QA steps and retain artifacts | Application `.github/workflows/` |

The dependency file pins JUnit **4.13.2** and Robolectric **4.16.1**. Python tests use `unittest`; web unit tests use Node's runner. The project does not need to be described as using pytest, Jest or Vitest.

## What the available results establish

| Evidence | Result and scope |
| :--- | :--- |
| Android 3.9.6 release record | Reports **245 Android/Robolectric tests passed**. Source: `docs/QUALITY-3.9.6.md`; historical release evidence, not a fresh run for this portfolio |
| 3.9.6 browser comparison | Reports fewer repeated home/menu builds and fewer WebView bridge/scan calls in the exercised scenarios |
| 3.9.6 rendering plan | Reports 12 → 8 passes and about 111 → 84 MiB of intermediate texture allocation for one 720p → 1080p plan |
| SQL cleanup suite | Contains scenarios for close authorization, cascading room deletion, unrelated rooms and repeat requests; test presence is not a new live-database pass |
| Earlier web verification notes | Record selected two-identity room, messaging and playback checks; each belongs to its documented release |
| Screenshots in this showcase | Document desktop/mobile layout and captured states; the downloads and tracking captures show empty states |

The rendering figures are **plan-level values**, not measured phone memory or physical TV FPS. The local WebRTC harness uses synthetic media and in-memory signaling; it does not establish Cloudflare TURN delivery over two physical networks.

## Useful execution entry points

These commands belong to the separate application repositories:

```sh
# Web
npm test
npm run build

# Android
gradle --no-daemon :app:testDebugUnitTest
bash scripts/test_hybrid.sh
python3 -m unittest discover -s tests -p 'test_*.py'
```

SQL tests require the intended database and transactional fixture setup. Browser, graphics and emulator scripts require their own runtime dependencies.

## Current portfolio validation

The public repository is a documentation showcase. Publication checks cover relative document/image links, image readability, SVG validity and the rendered layout. Application suites, physical-device performance and production backend settings were not rerun as part of preparing this showcase.

## Türkçe özet

Web mantığında Node.js test çalıştırıcısı; Android'de JUnit ve Robolectric; tarayıcıda Playwright/Chromium; betiklerde Python unittest; backend'de SQL senaryoları kullanılıyor. Görüntü işleme için NumPy ve Mesa EGL/GLES, medya bağlantısı için yerel WebRTC test düzeneği var.

3.9.6 belgesindeki 245 başarılı Android testi geçmiş sürümün sonucudur. Portföy hazırlanırken bu uygulama testleri yeniden çalıştırılmadı. Hangi aracın neyi doğruladığı ve sonuçların sınırı ayrı belirtilir.
