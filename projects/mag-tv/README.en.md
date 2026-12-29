[← Mehmet Ali Güven](../../README.en.md) · [Türkçe](README.md) · **English**

# MAG TV · NOVA SHARE

**Web 4.2.0 · Android / Android TV 4.2 (420000)** · 29 December 2026 &nbsp; [Open the web app](https://firstatkoru.vercel.app/)

MAG TV combines film and series discovery, live TV, viewing progress and shared viewing. In version 4.2 I refined the visual design, player layout, subtitle positioning, navigation and fullscreen behaviour.

## Web 4.2.0 · NOVA Orbit

![MAG TV Web 4.2.0: crystal-blue interface, sidebar and catalogue](assets/v4.2/web-home.webp)

- Crystal-blue NOVA SHARE identity, orbital logo, cinema background and lightweight ambient motion.
- Fullscreen controls automatically hide while idle and reappear with pointer movement. Ten-second rewind/forward and play/pause are centred, and room tools sit on the right.
- Full-width timeline, aspect-ratio-preserving video display by default and an optional fill-screen mode.
- Audible opening video, a skip option and an explicit start-with-sound control when autoplay is restricted by the browser.
- Compatible media-source metadata is retained when handing the selection to the player; late responses cannot overwrite newer selections.

### NOVA SHARE · Web room

![MAG TV Web 4.2.0 NOVA SHARE: screen sharing, cinema waiting view and room chat](assets/v4.2/web-nova-share.webp)

![MAG TV Web 4.2.0 NOVA SHARE: shared player, playback controls and room chat](assets/v4.2/web-nova-playback.webp)

### Web · Mobile browser

| Home | Settings | Series tracking |
| :---: | :---: | :---: |
| [![MAG TV 4.2.0 mobile web home](assets/v4.2/web-mobile.webp)](assets/v4.2/web-mobile.webp) | [![MAG TV 4.2.0 mobile web settings](assets/v4.2/web-mobile-settings.webp)](assets/v4.2/web-mobile-settings.webp) | [![MAG TV 4.2.0 mobile web series tracking](assets/v4.2/web-mobile-tracking.webp)](assets/v4.2/web-mobile-tracking.webp) |

These six web images are real desktop and phone-browser screenshots shared by the developer on 29 December 2026. The phone browser is distinct from the Android APK interface documented below. Screenshots alone do not verify every playback source, room feature or physical-device performance.

## Android TV 4.2 · NOVA Alignment & Motion

![Android TV 4.2: remote-friendly top navigation, cinematic catalogue and cosmic atmosphere](assets/v4.2/android-tv-home.webp)

- Symmetric player safe insets, centred transport controls and time labels.
- Subtitle surface follows the visible video rather than the entire viewport without rebuilding the video surface.
- Aligned catalogue artwork and consistent two-line title areas; previous card counts and aspect ratios are retained.
- More vivid NOVA atmosphere, bounded scroll parallax, brief rim highlights, reduced-motion support and TV power-policy awareness.
- Star-shaped scrubbing indicator and ten-second visual seek feedback retained.

![Android TV 4.2: aligned series catalogue cards and titles](assets/v4.2/android-tv-series.webp)

## Android phones 4.2 · Touch-friendly NOVA

| Home | Live TV |
| :---: | :---: |
| [![Android phone 4.2 home](assets/v4.2/android-mobile-home.webp)](assets/v4.2/android-mobile-home.webp) | [![Android phone 4.2 live TV interface](assets/v4.2/android-mobile-live.webp)](assets/v4.2/android-mobile-live.webp) |

The Android screenshots were captured in a browser using the real WebView assets from the 4.2 APK and a local demonstration catalogue. The TV viewport was 1440×810 (16:9); the phone viewport was 390×844. These images do not verify native Android player behaviour, physical TV performance or third-party broadcasts.

## NOVA SHARE · One screen, the same moment

Room membership, synchronised playback, chat, individual volume controls and screen sharing are retained. The host can approve participants, manage screen-sharing permissions and stop sharing. For film voting, I use a PostgreSQL unique key and conflict handling to enforce one record per participant and film; Supabase Realtime distributes room changes.

**MAG Search 0.1.6** supports user-initiated transfer from a compatible browser tab or a catalogue search. Playback of protected, session-bound or unsupported sources is not guaranteed.

## Engineering approach

- Android: Java 17, Kotlin, WebView and Media3/ExoPlayer; C++ and GLSL for image processing.
- Web: JavaScript, Vite, HLS playback, accessible and responsive CSS.
- Shared viewing: PostgreSQL, Supabase Realtime, WebRTC and TURN.
- Synchronisation: temporary playback-speed corrections for small gaps and waiting for the target position to buffer before larger corrections.
- Performance: glass styling is separated from the video decoding pipeline, with brief, bounded movement instead of continuous animation loops.

## Release verification

| Area | Verification scope |
| --- | --- |
| Web 4.2.0 | The release record reports a successful production build and 195 unit tests; Chromium catalogue, playback, intro video, room and fullscreen tests used local fixtures. |
| Android 4.2 | A signed APK package was prepared. The actual APK WebView interface was rendered with demonstration data for this portfolio. |
| Physical devices | Real TV/phone playback performance, native subtitle positioning and third-party sources require separate device verification. |

<details>
<summary>Previous version archive · 4.1.2 and 3.9.6</summary>

**4.1.2 · NOVA Crystal Glass:** [Web catalogue](assets/v4.1.2/web-home.webp) · [NOVA SHARE](assets/v4.1.2/web-nova-share.webp) · [Web search](assets/v4.1.2/web-search.webp) · [Web settings](assets/v4.1.2/web-settings.webp) · [Android TV](assets/v4.1.2/android-tv-home.webp) · [TV series](assets/v4.1.2/android-tv-series.webp) · [Android phone](assets/v4.1.2/android-mobile-home.webp) · [Live TV](assets/v4.1.2/android-mobile-live.webp) · [MAG Search extension](assets/v4.1.2/mag-search-extension.webp)

**3.9 / 3.9.6:** [Film voting](assets/web/voting.webp) · [Room access](assets/web/access.webp) · [Participants](assets/web/participants.webp) · [Room settings](assets/web/room-settings.webp) · [Previous TV series layout](assets/tv/series.webp)

The 3.9.6 Balanced image-processing plan reduced the 720p → 1080p rendering path from 12 to 8 passes, with estimated intermediate texture memory reduced from 111 MiB to 84 MiB. These are rendering-plan estimates, not measured FPS or memory results on physical hardware.

</details>

[Back to the portfolio](../../README.en.md)
