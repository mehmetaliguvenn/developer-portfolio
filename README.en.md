[Türkçe](README.md) · **English**

![Mehmet Ali Güven · Web, Android and automation](assets/portfolio-header.svg)

I build web and Android applications. For MAG TV, I worked on how friends can choose a film and watch it together. For Blade Agent AI, I built a workflow that gives a real estate agent the details they need before their first call.

## MAG TV · What should we watch together?

In NOVA SHARE, friends suggest films and vote in a shared room. Once a film starts, one viewer can pause it and the other players pause at the same point. Those two moments shaped my roadmap. I sketched the voting and viewing flows first, then placed candidates and votes side by side on the web. On phones I designed the room controls for touch, and on TV I mapped navigation to the remote’s directional pad.

![A film nomination, voting controls and room chat in NOVA SHARE](projects/mag-tv/assets/web/02-group-voting.png)

### Which code runs where?

| Layer | What it does in the application |
| --- | --- |
| Web | HTML and CSS define the screens. JavaScript handles interaction. `src/player.js` plays streams in the browser with HLS.js, and Vite bundles the application. |
| Android and TV | I built the native player with Java 17 and Media3/ExoPlayer. `MagPlayerActivity.java` controls playback. I wrote `MovieAudioProcessor.kt` in Kotlin 2.2.10 to process audio samples. |
| Backend | Supabase Auth identifies the user making a room request. SQL and PL/pgSQL functions in PostgreSQL check membership and record votes. TypeScript Edge Functions handle catalogue searches and issue temporary credentials for voice connections. |
| Voice and screen sharing | WebRTC tries a direct connection between devices. When the network prevents it, Cloudflare TURN relays voice or screen-sharing traffic. |

**Image processing.** On phones, Balanced mode uses FSRCNNX for upscaling. On TV, I chose lightweight sharpening to keep processing costs down. The Android 3.9.6 release report records 245 passing Android/Robolectric tests.

<details>
<summary>Data retention, source code and testing</summary>

- **Rooms and chat.** Supabase Realtime signals a change, and participants’ apps fetch the latest room state from the server. Each new message trims regular chat to the latest 200 entries. When the host ends the room for everyone, PostgreSQL deletes related messages and votes in the same transaction using `ON DELETE CASCADE`. Access closes after eight hours by default. A subsequent room-creation request clears rooms that expired more than an hour earlier. Ephemeral messages stay in device memory for up to three minutes.
- **Source code.** The web application’s `src/` directory contains 48 JavaScript files and nine CSS files. The main Android `com/magtv/player` package contains 89 Java files and one Kotlin file. Native image filters use C++17, and filters that run on the GPU use GLSL.
- **Verification.** I used Node.js 24 tests for web logic, Playwright for browser flows, JUnit and Robolectric for Android, and SQL transaction tests for room closure and cleanup. Git tracks changes, and GitHub Actions runs selected tests and builds.

</details>

<details>
<summary>View the shared player and the Android room screen</summary>

![Web player with the shared room’s chat panel](projects/mag-tv/assets/web/03-watch-party.png)

<img src="projects/mag-tv/assets/mobile/04-nova-share.jpg" width="250" alt="Creating a watch room on Android">

</details>

## My projects

### Blade Agent AI · Real estate enquiries with n8n

When someone writes “I want to sell my home in three months” on a form, the agent can see both the intent and the timeline before calling. I built an n8n workflow that receives the form through a webhook. The Claude API extracts buying or selling intent, urgency, budget and timing from the message. The workflow maps those details to CRM fields, updates the record and sends the team a summary via Slack or email. I developed integration scenarios for HubSpot, Salesforce and Follow Up Boss. [Product overview](https://bladeagentai.com/)

### Ludil · Offline game subtitle translation

I developed Ludil, an open-source preview for Windows, Android and Android TV. The player selects the subtitle region, OCR reads the English text, and a local model translates it into Turkish. The translation appears over the game. In the published preview, processing takes place on the device. [Project and downloads on GitHub](https://github.com/bladeagent37-commits/Ludil)
