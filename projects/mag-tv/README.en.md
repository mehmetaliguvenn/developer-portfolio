[← Mehmet Ali Güven](../../README.en.md) · [Türkçe](README.md) · **English**

# MAG TV and NOVA SHARE

**Web 3.9 · Android and Android TV 3.9.6** &nbsp; [Open the web app](https://magtvnova.vercel.app/)

MAG TV lets viewers discover films and series, open live channels and track watched episodes. I built **NOVA SHARE** so friends can suggest films, vote on what to watch and talk during playback.

![Film suggestions, voting controls and room chat in NOVA SHARE](assets/web/voting.webp)

*I captured the web and Android WebView interfaces in a browser using a sample catalogue, messages, shared image and participants.*

## Choosing a film together

The host can let anyone with a link join directly or review each request. When someone changes their mind about a film, the new vote replaces their previous choice. Repeated clicks count as one vote.

I checked membership in PostgreSQL functions and used a unique key with `ON CONFLICT` to keep one vote per participant and film in a round. Supabase Realtime notifies devices when voting or playback state changes.

[Room access options](assets/web/access.webp) · [Participants and individual volume controls](assets/web/participants.webp) · [Video fit and picture-in-picture settings](assets/web/room-settings.webp)

## When a connection slows down

I calculate each viewer’s target timestamp from the position, server time and playback state shared by the room. To avoid constantly skipping through the film, I gave the web player three rules.

| Time difference during playback | Automatic correction |
| --- | --- |
| Under 150 ms | Keep normal speed. |
| 150 ms to 1.5 seconds | Speed up to 1.035× when behind or slow down to 0.965× when ahead. |
| Over 1.5 seconds | Seek when the target scene is buffered and the cooldown has elapsed. |

I handle explicit host seeks separately. While a viewer is buffering, repeated updates from the room no longer restart the same download.

![Shared screen beside the chat panel with call controls below in Web 3.9](assets/web/nova-share.webp)

I suspend film synchronisation while someone shares their screen. Voice and screen sharing use WebRTC. Cloudflare TURN relays media when the devices cannot connect directly.

## Touch controls and TV navigation

On phones, the bottom navigation connects the home screen, live channels and episode tracking. Each tracked series shows how many episodes the viewer has watched.

| Home | Live TV | Episode tracking |
| :---: | :---: | :---: |
| [![Mobile home screen and film suggestion](assets/mobile/home.webp)](assets/mobile/home.webp) | [![Channel search and categories](assets/mobile/live.webp)](assets/mobile/live.webp) | [![Watched episodes and series controls](assets/mobile/tracking.webp)](assets/mobile/tracking.webp) |

On TV, directional keys move focus between cards. The sidebar shows the current section, while a blue outline identifies the series that will open when the viewer presses OK.

![Android TV series catalogue with remote focus on the fourth card](assets/tv/series.webp)

## Android image processing and tests

I connected the catalogue to the native player using WebView and Java 17. I used Media3/ExoPlayer for playback, Kotlin for audio processing, and C++ and GLSL for image filters.

For the Balanced profile on phones, I kept FSRCNNX 16 and removed four additional filter passes. In a 720p to 1080p example on Android 3.9.6, the rendering plan went from **12 passes to 8**. Estimated intermediate texture memory fell from **111 MiB to 84 MiB**. These figures come from the rendering plan. Frame rate and actual memory use still require measurements on a physical device.

**Test coverage** · The 3.9.6 release report records 245 passing Android/Robolectric tests. On the web, I used Node.js tests to check recovery after buffering, joining a paused film and returning to playback after a vote.

[Back to the portfolio](../../README.en.md)
