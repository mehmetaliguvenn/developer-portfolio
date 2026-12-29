[Türkçe](README.md) · **English**

# ![Mehmet Ali Güven · Web, Android and automation](assets/portfolio-header.svg)

I build web and Android applications and study information security in an associate degree programme. At **MAGÜVEN Studio**, I design and launch websites for small businesses.

[**MAG TV screenshots**](projects/mag-tv/README.en.md) · [TekHak source](projects/tekhak/README.en.md) · [Blade Agent AI demo](https://youtu.be/IeyiYTnG1k8) · [Client websites](https://maguven.shop/tr/canli-siteler/)

## MAG TV · A new face for watching together

[![MAG TV Web 4.1.2 — Crystal Glass catalogue and vertical navigation](projects/mag-tv/assets/v4.1.2/web-home.webp)](projects/mag-tv/README.en.md)

*MAG TV Web 4.1.2 · NOVA Crystal Glass · Actual application interface, sample catalogue.*

I built **NOVA SHARE** to choose films with friends, watch in sync, chat and share a screen. In version 4.1.2 for web, Android phones and Android TV, I revisited the visual language: clearer glass layers, subtle highlights, simpler controls and a layout that gives the content room to breathe.

The web keeps its vertical sidebar, Android TV uses remote-friendly horizontal navigation, and phones use a touch-friendly bottom bar. **MAG Search 0.1.6** lets users explicitly transfer a compatible video source from a browser tab to MAG TV or start a catalogue search.

I used **Media3 and ExoPlayer** for the Android player, **PostgreSQL** for room membership and voting, and **WebRTC** for voice and screen sharing.

[**New screens and engineering decisions**](projects/mag-tv/README.en.md) · [Open the web app](https://firstatkoru.vercel.app/) · [NOVA SHARE](projects/mag-tv/assets/v4.1.2/web-nova-share.webp) · [Android TV](projects/mag-tv/assets/v4.1.2/android-tv-home.webp) · [Android phone](projects/mag-tv/assets/v4.1.2/android-mobile-home.webp)

## More projects

### TekHak · QR tickets and event raffles

I built a local raffle application that accepts one entry per ticket. Attendees verify their tickets on their phones. If a winner declines or misses the deadline, the app offers that prize to the next eligible person on its reserve list.

**Python · SQLite · JavaScript** &nbsp; [Setup and demo](projects/tekhak/README.en.md) · [Source code](projects/tekhak/uygulama/) · [Tests](projects/tekhak/testler/)

### Blade Agent AI · Routing property enquiries to a CRM

On a five-person team, I built the intake form, dashboard and integrations, and led testing and deployment. A message like “I want to sell my house within three months” gives the agent two useful details before the first call. My workflow records the intent to sell and the target date in separate fields.

I connected the Next.js form to **n8n** and the Claude API, built separate workflows for HubSpot, Salesforce and Follow Up Boss, and sent enquiry summaries to the team via Slack or email.

[Two-minute demo](https://youtu.be/IeyiYTnG1k8) · [Product page](https://bladeagentai.com/)

### MAGÜVEN Studio · Client websites

I manage projects from the first client conversation through launch. For **M&A Çelik Yapı Dekorasyon**, I built an interactive before-and-after view of renovation work. Visitors can browse the gallery and request a site visit over WhatsApp.

I built the site with HTML, CSS and JavaScript and deployed it on Cloudflare Pages. I kept reviews in a separate JSON file and organised page titles, internal links and the XML sitemap around the company’s services in Ankara.

[Client site](https://macelikyapi.com/) · [Project gallery](https://macelikyapi.com/projeler/) · [Studio](https://maguven.shop/tr/) · [Live websites](https://maguven.shop/tr/canli-siteler/)

<details>
<summary>Four industry demos</summary>

| Demo | Visitor task |
| --- | --- |
| [Forma Tadilat](https://maguven.shop/tr/demos/tadilat/) | Compare kitchen and bathroom renovations and request a site visit |
| [Eksen Cam & PVC](https://maguven.shop/tr/demos/cam-balkon/) | Browse balcony glazing systems and request measurements |
| [Kavora Yapı](https://maguven.shop/tr/demos/kavora-yapi/) | Explore residential and office renovations in a catalogue |
| [Dorven Pencere](https://maguven.shop/tr/demos/dorven-pencere/) | Compare doors and windows with a selection guide |

</details>

### Ludil · Offline game subtitle translation

I used OCR to read a screen region selected by the player and an on-device ONNX model to translate English subtitles into Turkish. I excluded the translation overlay from the capture area to prevent it from being read again. I also tested Turkish characters travelling from a C# sender on Windows to a Java receiver on Android TV.

[Source code](https://github.com/bladeagent37-commits/Ludil) · [v0.3.0 preview](https://github.com/bladeagent37-commits/Ludil/releases/tag/v0.3.0) · [Test report](https://github.com/bladeagent37-commits/Ludil/blob/main/docs/TESTLER.md)

### MAG Launcher · Android TV home screen

I built four remote-friendly layouts with Kotlin and Jetpack Compose. Viewers can switch themes without restarting the app. DataStore preserves favourite app order and watchlists. In Robolectric, I used directional key events to reach a card beyond the initial viewport and open its details.

[Compare all four layouts](projects/mag-launcher/dort-tema.webp)

### Arama Defterim · Offline call tracking

I connected a browser interface to a local Python service to track client calls and follow-ups. When two tabs edit one record, the service prevents a stale revision from overwriting the newer note. I also simulated a full disk and verified that the previous file survived.

[Seven storage scenarios and results](projects/arama-defterim/README.en.md)

### KANIT · Document review research

I designed a review method that links each application requirement to the page containing its supporting evidence. My research proposal outlines an experiment comparing manual review, a rules-based approach and the proposed method on the same sample documents.

[Sample evidence report](projects/kanit/README.en.md)
