[← Mehmet Ali Güven](../../README.en.md) · [Türkçe](README.md) · **English**

# MAG TV · NOVA SHARE

**Web 4.1.2 · Android and Android TV 4.1.2 · MAG Search 0.1.6** &nbsp; [Open the web app](https://firstatkoru.vercel.app/)

I brought film and series discovery, live TV, episode tracking and shared viewing together in MAG TV. **Version 4.1.2 puts content, transparency and visual harmony first.** Rather than dark opaque panels, I used clear glass surfaces that let background light show through, subtle edge highlights, balanced spacing and restrained blue tones.

![MAG TV Web 4.1.2: vertical navigation, translucent controls and sample film catalogue](assets/v4.1.2/web-home.webp)

*The screenshots were captured from the actual compiled Web 4.1.2 interface and packaged Android 4.1.2 WebView interface running in a browser. Catalogue entries, media sources, chat and participants use demonstration data. These are not photographs of physical Android TV hardware or evidence of live third-party playback.*

## Crystal Glass · One visual language across screens

I kept the web's vertical sidebar. Search, content cards, settings, dialogs, player controls and NOVA SHARE panels share the same glass material. I reduced visual weight while retaining text contrast and readable selection states. I separated the treatment from the video itself, using static gradients and limiting expensive live blur.

| Search | Settings |
| :---: | :---: |
| [![Updated web search dialog](assets/v4.1.2/web-search.webp)](assets/v4.1.2/web-search.webp) | [![Updated web settings](assets/v4.1.2/web-settings.webp)](assets/v4.1.2/web-settings.webp) |

## NOVA SHARE · One screen, the same moment

![NOVA SHARE 4.1.2: cinema waiting screen, chat and call controls](assets/v4.1.2/web-nova-share.webp)

I brought room chat, individual volume controls and screen-sharing states together in a clean, translucent interface. The host can approve participants, manage screen-sharing permissions and stop sharing. WebRTC carries voice and screen sharing; Cloudflare TURN relays media when needed.

Viewers can also propose films and vote together. I check membership in PostgreSQL functions and use a unique key with `ON CONFLICT` to keep one vote per participant and film. Supabase Realtime distributes room changes to connected devices.

## Android TV · Designed for the big screen

![Android TV 4.1.2: horizontal remote-friendly navigation, wide film artwork and translucent content cards](assets/v4.1.2/android-tv-home.webp)

I retained directional-key-friendly horizontal navigation and removed the duplicate side panel, giving the film artwork more space. The focus outline and active menu state make it clear which item will open when the viewer presses OK.

![Android TV 4.1.2: series catalogue and remote focus](assets/v4.1.2/android-tv-series.webp)

## Android phones · The same harmony, touch-friendly controls

| Home | Live TV | MAG Search 0.1.6 · Browser extension |
| :---: | :---: | :---: |
| [![Android mobile home](assets/v4.1.2/android-mobile-home.webp)](assets/v4.1.2/android-mobile-home.webp) | [![Android live TV](assets/v4.1.2/android-mobile-live.webp)](assets/v4.1.2/android-mobile-live.webp) | [![MAG Search extension with a compatible source and language labels](assets/v4.1.2/mag-search-extension.webp)](assets/v4.1.2/mag-search-extension.webp) |

On phones, film artwork, touch controls and the bottom navigation maintain the same visual language. The Android player distinguishes Turkish and English audio and subtitle information supplied by sources, and positions subtitles farther above the bottom of the screen. Unverified language metadata is not presented as a confirmed label.

**MAG Search 0.1.6** lets users explicitly initiate transfer of a compatible video from the selected HTTPS tab or send a film or series title to the MAG TV catalogue. Search uses a short debounce, shared in-flight requests, a bounded cache and duplicate removal. Playback is not guaranteed for session-bound, protected or unsupported sources.

## Engineering approach

- Android: Java 17, Kotlin, WebView and Media3/ExoPlayer; C++ and GLSL for image processing.
- Web: JavaScript, Vite, HLS playback, accessible and responsive CSS.
- Shared viewing: PostgreSQL, Supabase Realtime, WebRTC and TURN.
- Synchronisation: temporary playback-speed correction for small gaps, seeking after the target scene buffers for larger gaps.
- Performance: glass styling is separated from video decoding and image processing; expensive live blur is limited on TV.

The previous 3.9.6 Balanced image-processing effort reduced a 720p-to-1080p rendering plan from 12 to 8 passes. Estimated intermediate texture memory fell from 111 MiB to 84 MiB. These are rendering-plan estimates, not measured frame-rate or memory results on physical hardware.

## 4.1.2 verification

| Area | Local result |
| --- | --- |
| Web | 193 unit tests passed; production build succeeded. |
| Web browser | Catalogue, mobile layouts, playback controls, room permissions, focus and search handoff scenarios checked. |
| Android | 137 Python tests passed; hybrid/JVM and JavaScript checks also ran. |
| Android interface | Phone and TV catalogue checks at 360×800, 390×844, 960×540, 1280×720 and 1920×1080. |

Physical-device performance and individual third-party sources require separate verification.

<details>
<summary>Previous version archive · 3.9 / 3.9.6</summary>

[Film voting](assets/web/voting.webp) · [Room access](assets/web/access.webp) · [Participants](assets/web/participants.webp) · [Room settings](assets/web/room-settings.webp) · [Previous TV series layout](assets/tv/series.webp)

</details>

[Back to the portfolio](../../README.en.md)
