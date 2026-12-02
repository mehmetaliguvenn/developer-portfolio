[Türkçe](README.md) · **English**

![Mehmet Ali Güven · Web, Android and automation](assets/portfolio-header.svg)

# Mehmet Ali Güven | Software development portfolio

I build web and Android applications and am studying for an associate degree in information security. In MAG TV, I worked on getting a film to pause at the same scene across viewers’ devices. In Blade Agent AI, I built a workflow that puts a property enquiry and the details an agent needs for the first call in the same place. I also run **MAGUVEN Studio**, where I take freelance web projects from the initial client conversation through launch.

| Work | Where to explore it |
| --- | --- |
| **New project · TekHak** · QR ticket verification, one entry per attendee and ranked raffle reserves | [Explore and run the project](projects/tekhak/README.en.md) |
| **MAG TV / NOVA SHARE** · Shared viewing on web, phone and TV | [Web app](https://magtvnova.vercel.app/) · [Room screen](projects/mag-tv/assets/web/03-watch-party.png) |
| **Blade Agent AI** · n8n, AI and CRM integrations | [Two-minute demo](https://youtu.be/IeyiYTnG1k8) |
| **MAGUVEN Studio** · Industry-specific websites and client delivery | [Studio and demos](https://maguven.shop/tr/) · [M&A Çelik Yapı](https://macelikyapi.com/) |
| **Ludil** and **MAG Launcher** · On-device applications | [Ludil source](https://github.com/bladeagent37-commits/Ludil) · [Four launcher layouts](projects/mag-launcher/dort-tema.webp) |
| **Arama Defterim** and **KANIT** · Reliable records and document review | [Storage tests](projects/arama-defterim/README.en.md) · [Sample review report](projects/kanit/README.en.md) |

## MAG TV and NOVA SHARE

MAG TV is a media player I developed for the web, Android phones and Android TV. With NOVA SHARE, friends can nominate a film, vote, watch the result together and talk during playback. I designed the interfaces, developed the native Android player, modelled room data and worked on synchronization between devices running at different speeds.

### From the first sketches to three interfaces

Three questions shaped the early visual studies. How does a viewer choose a film? How do they enter a room? Which controls need to stay within reach once playback starts? I used the sketches to map the screens and identify shared cards, menus and playback controls. The technical roadmap started with discovery and playback, followed by room membership, voting and synchronization.

On a desktop, film nominations and room chat sit side by side. On a phone, I moved room controls to their own screen to leave space for content. TV viewers need to see which button has focus from across the room and reach the next control with the remote. Adapting the task to three devices changed both the layout and the way people navigate it.

![A nominated film, alternative candidates and room chat in NOVA SHARE](projects/mag-tv/assets/web/02-group-voting.png)

[Create a room on a phone](projects/mag-tv/assets/mobile/04-nova-share.jpg) · [Shared web player](projects/mag-tv/assets/web/03-watch-party.png) · [Picture settings](projects/mag-tv/assets/web/04-enhancement.png)

### Which code runs where?

| Layer | Technology and responsibility |
| --- | --- |
| Web | HTML and CSS define the screens. JavaScript modules handle navigation and interaction. `src/player.js` plays HLS streams with HLS.js. `src/sync.js` compares the player position to the room state. Vite bundles the app, and Node.js 24 runs the build and test tools. |
| Android phone and TV | The native screens, WebView integration and native player use **Java 17**. `MagPlayerActivity.java` controls Media3/ExoPlayer. I wrote `MovieAudioProcessor.kt` in **Kotlin 2.2.10** to process audio samples in the Media3 pipeline. |
| Image processing | Native C++17 filters connect to Android through JNI. GLSL filters run on the GPU. The device’s picture profile determines which passes run before a frame reaches the screen. |
| Backend | **TypeScript Edge Functions** on Supabase handle external service calls. **SQL and PL/pgSQL** functions in PostgreSQL manage membership, votes and playback state. Supabase Realtime notifies participants when state changes. |

The web application’s `src/` directory contains 48 JavaScript files and nine CSS files. The main Android `com/magtv/player` package contains 89 Java files and one Kotlin file. A web screen embedded in Android still runs JavaScript. Opening the native player transfers control to Java and Media3.

### When a viewer votes or pauses a film

I defined rooms, members, film selections and votes through SQL migrations. Supabase Auth gives each participant an identity through anonymous sign-in. The tables live in a private schema with row-level security enabled. When a participant votes, a database function (RPC) checks membership. A unique key and `ON CONFLICT` allow someone to revise their vote on the same candidate without counting it twice.

For shared playback, the room stores the position, timestamp and playing or paused state together. After a Realtime notification, each client fetches the latest room state. For small differences, the web player briefly adjusts playback speed. For larger gaps it can seek to the correct position. This avoids interrupting the film on every update for a viewer whose device falls slightly behind.

### Where Cloudflare and Edge Functions fit

For catalogue searches, `nova-catalog` checks the request route, method and size before forwarding it to the shared search service. For voice and screen sharing, the devices first try a direct WebRTC connection. If network conditions prevent it, **Cloudflare TURN** relays the media. After checking room membership, `nova-turn` requests credentials valid for **ten minutes**. The long-lived service key stays on the server.

Git tracks source history. GitHub runs selected builds and tests. Vercel serves the web application. At runtime, Supabase determines who can access a room, while WebRTC and, when needed, Cloudflare TURN handle media transport between devices.

### Storage and deletion

| Data | What the application does |
| --- | --- |
| Rooms and regular chat | A new message trims chat to the latest **200 entries**. When the host ends the room for everyone, PostgreSQL uses `ON DELETE CASCADE` to remove dependent records, including members, messages and votes, in one transaction. |
| Expired rooms | Access closes after **eight hours** by default. A subsequent room-creation request removes rooms that expired more than an hour earlier. |
| Ephemeral messages and pairing | Instant messages travel over WebRTC. A message stays in device memory for up to **three minutes** and read receipts can clear it earlier. A pairing code is single-use and valid for **two minutes**. |
| Cache and downloads | Catalogue search results are reusable for **five minutes**. Android evicts least-recently-used fragments from its **128 MiB** media cache. User-initiated offline downloads are stored separately and can be removed from the Downloads screen. |

### Investigating performance

A filter chain that looks good on a phone can be too expensive for a TV. I kept FSRCNNX upscaling in Balanced mode on phones and chose lightweight sharpening for TV. In one Android 3.9.6 rendering plan for a 720p → 1080p phone example, the number of passes fell **from 12 to 8**, and estimated intermediate texture allocation fell **from about 111 to 84 MiB**. These figures describe the rendering plan. FPS and actual memory use require separate device measurements.

For startup, I investigated how often the interface was rebuilt. In the release’s Chromium comparison, the home screen was built twice instead of three times, and the bottom menu once instead of twice. The **3.9.6 release report records 245 passing Android/Robolectric tests**. Cases include migrating an older picture preference, opening a source on TV and retry behaviour. I used Node.js for web logic, Playwright for browser flows, and JUnit and Robolectric for Android. SQL transaction tests check that closing one room removes its data while preserving another room.

## My projects

### Blade Agent AI | Real estate automation with n8n

When someone writes “I want to sell my home in three months,” both intent and timing are already in the enquiry. To cut repeated entry across the form, CRM and team message, I developed the intake form, management panel and integration workflow as part of a five-person team. I led development, testing and deployment.

A webhook receives a Next.js form submission and starts an **n8n** workflow. The Claude API extracts the details the person supplied, including buying or selling intent, urgency, budget and timing. The workflow maps the results to CRM fields, updates the record and sends the team a summary through Slack or email. I developed integration scenarios for HubSpot, Salesforce and Follow Up Boss. In the example, the agent sees that the person is a seller with a three-month timeline before making the first call. The product uses Next.js, Supabase and Vercel. [Product overview](https://bladeagentai.com/) · [Two-minute demo](https://youtu.be/IeyiYTnG1k8)

### MAGUVEN Studio | Freelance web design and development

I build mobile-friendly websites for renovation, interior fit-out, balcony glazing and PVC window and door businesses. At the first meeting I establish which service matters most, what project photography is available and how a customer should request a survey or quotation. That determines the order of the page. A renovation company might lead with a bathroom transformation. A window contractor needs visitors to compare systems before requesting measurements.

I created separate service pages for the studio’s target sectors, with page titles, descriptions, internal links and XML sitemaps organized around those services. The production branch on GitHub feeds **Cloudflare Workers Builds**. [Studio website](https://maguven.shop/tr/) · [Client showcase](https://maguven.shop/tr/canli-siteler/)

#### M&A Çelik Yapı Dekorasyon | Client delivery

For a contractor in Keçiören, Ankara, I designed a website that helps homeowners relate completed work to their own renovation. The home page offers before-and-after comparisons, the projects page has photo and video galleries, and both provide a route to WhatsApp. Someone on a phone can inspect a bathroom renovation and contact the company in the same visit.

I built the site in HTML, CSS and JavaScript. Keeping review summaries in a separate JSON file makes it possible to update the content independently of the layout. I organized the home page services, project and location page titles, internal links and sitemap around the company’s Ankara service area. **Cloudflare Pages** serves the site on its custom domain. [Client website](https://macelikyapi.com/) · [Project gallery](https://macelikyapi.com/projeler/)

#### Four industry design demos

| Demo | Visitor task |
| --- | --- |
| [Forma Tadilat](https://maguven.shop/tr/demos/tadilat/) | Compare bathroom and kitchen renovations using before-and-after views, then request a site survey. |
| [Eksen Cam & PVC](https://maguven.shop/tr/demos/cam-balkon/) | Explore sliding and folding balcony glazing and PVC installations before requesting measurements. |
| [Kavora Yapı](https://maguven.shop/tr/demos/kavora-yapi/) | Browse residential and office renovations through dedicated project pages and a catalogue. |
| [Dorven Pencere](https://maguven.shop/tr/demos/dorven-pencere/) | Compare PVC doors, windows and sliding systems using product pages, selection guides and installation examples. |

### Ludil | Offline game subtitle translation

When an English subtitle appears briefly in a game, there is little time to copy it into a translator. In Ludil, the player selects the subtitle region. OCR reads that area, an on-device ONNX model translates the English text into Turkish, and an overlay displays the result. I used C#/.NET on Windows and Java on Android and Android TV.

Two failure cases were a stale subtitle remaining on screen and OCR picking up the translation overlay itself. Tests cover subtitles disappearing and returning, exclusion of the overlay from the capture region, and Turkish text travelling from the C# sender to the Java TV receiver. **v0.3.0** is the published preview. Menu translation is part of v0.4.0 development. [Source code](https://github.com/bladeagent37-commits/Ludil) · [Download the preview](https://github.com/bladeagent37-commits/Ludil/releases/tag/v0.3.0) · [Test report](https://github.com/bladeagent37-commits/Ludil/blob/main/docs/TESTLER.md)

### MAG Launcher | An Android TV home screen built for the remote

I built an Android TV and Google TV home screen for favourite apps, a personal watchlist and content discovery. A long press on the remote’s OK button lets the viewer mark an app as a favourite. I implemented four layouts in Kotlin and Jetpack Compose. Users can switch themes without restarting, and DataStore preserves their favourites and lists on the device.

To check that a theme change had not broken navigation, I rendered the working Compose interface in Robolectric and drove it with directional key events. The test moves past the initially visible cards and opens the selected item. The 1.0.0 release report records **20 passing local JVM tests**. The four screenshots came from that interface test. [Compare all four layouts](projects/mag-launcher/dort-tema.webp)

### Arama Defterim | Offline call tracking

I built a desktop tool to track which businesses I had called, their response and my next action. My requirement was that pressing Save must put the call note on disk. I connected a browser interface to a local Python service. Records live in a JSON file in the application folder and are read again when the tool restarts.

The service finishes writing a temporary file before replacing the original. If two tabs edit the same record, the service rejects the stale revision. In a simulated disk-full test, the previous file survived and the save was reported as failed. **All seven tests passed** with synthetic records. [Storage scenarios and results](projects/arama-defterim/README.en.md)

### KANIT | A research proposal for document review

I designed a preliminary review method to answer the question “Which page supports this requirement?” It would extract each requirement with its source page, find relevant evidence in an application and explain the finding to the reviewer. If a plan states its delivery month but leaves responsibility unclear, the report treats those as separate findings.

The v0.5 proposal sets out an experiment comparing manual review, a rules-based baseline and the proposed method on the same synthetic documents. The deliverables at this stage are the design and evaluation plan. [Illustrative requirement-to-evidence report](projects/kanit/README.en.md)
