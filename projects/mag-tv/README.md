# MAG TV · NOVA SHARE

### Discover. Choose together. Watch together.

**Web · Android · Android TV** &nbsp; / &nbsp; Product interface & application engineering

[Portfolio](../../README.md) · [Türkçe](README.tr.md) · [Architecture](ARCHITECTURE.md) · [Data lifecycle](DATA-LIFECYCLE.md) · [Testing](TESTING.md)

![MAG TV desktop home with persistent navigation and featured media](assets/web/01-home.png)

## The project

MAG TV combines a media discovery interface and player with NOVA SHARE, a social viewing experience built around shared rooms. Viewers can choose a film together, coordinate playback, chat and use voice or screen-sharing controls.

The development scope spans interface design, web application code, native Android integration, Supabase-backed room logic and device-specific rendering decisions.

| Product challenge | Design response |
| :--- | :--- |
| Many features compete for screen space | Keep discovery visible; reveal advanced settings when needed |
| Desktop, phone and TV have different interaction patterns | Use a desktop sidebar, mobile bottom navigation and TV remote controls |
| Group viewing needs a shared decision | Bring film voting and playback into the room experience |
| TV hardware has a smaller processing budget | Use a lighter sharpening path instead of the mobile/web enhancement pipeline |

## Interface and experience

The visual language uses deep navy surfaces, blue accents and consistent cards, panels and controls. Layout decisions prioritize the current task: finding content, choosing with friends or watching.

| Area | Decision | User benefit |
| :--- | :--- | :--- |
| Visual hierarchy | Featured artwork, one prominent play action, quieter secondary actions | A clear starting point |
| Navigation | Persistent desktop sidebar; compact header and bottom navigation on mobile | Familiar routes across screen sizes |
| Watching | Media canvas and playback controls separate from participants and chat | Content remains the focus |
| Advanced settings | Contextual image, quality and subtitle controls | A cleaner default view |
| Application states | Explicit loading, retry and empty-state messages | Understandable next steps |

### Web / desktop

**01 — Discovery and navigation**
The opening image shows global search, featured content, quick actions and the persistent sidebar.

**02 — Group movie selection**
Film details, voting choices, candidates and room conversation in one layout.

![Group movie voting interface](assets/web/02-group-voting.png)

**03 — Shared playback**
Playback timeline, audio and quality options, synchronization state and chat.

![Shared playback with separate chat panel](assets/web/03-watch-party.png)

**04 — Contextual enhancement controls**
Content type, target resolution and processing options appear beside the player. These controls belong to the illustrated web build.

![Web image enhancement settings](assets/web/04-enhancement.png)

### Android / mobile

| Home | Discovery | Live TV |
| :---: | :---: | :---: |
| <img src="assets/mobile/01-home.jpg" width="235" alt="Android home screen with compact header and bottom navigation"> | <img src="assets/mobile/02-discovery.jpg" width="235" alt="Android continue-watching and recommendations"> | <img src="assets/mobile/03-live-tv.jpg" width="235" alt="Android live TV channel search and filters"> |

| NOVA SHARE | Series tracking | Downloads |
| :---: | :---: | :---: |
| <img src="assets/mobile/04-nova-share.jpg" width="235" alt="Android shared room creation and invitation"> | <img src="assets/mobile/05-series-tracking.jpg" width="235" alt="Series tracking empty state"> | <img src="assets/mobile/06-downloads.jpg" width="235" alt="Downloads empty state and add controls"> |

[View the mobile player loading state](assets/mobile/07-player-loading.jpg)

## Engineering highlights

- **Real-time rooms:** Supabase Auth, PostgreSQL RPCs and private Realtime channels coordinate membership and playback state.
- **Media communication:** WebRTC carries voice and screen-sharing media; a Supabase function issues short-lived Cloudflare TURN credentials to eligible room members.
- **Deliberate data handling:** Server-backed room chat and memory-only instant messages have different lifecycles. Host closure deletes room-owned database rows through cascading relationships.
- **Native playback:** Java and Media3/ExoPlayer provide Android playback; Kotlin is used in the audio processor. TV rendering follows a lighter policy than phone and web rendering.
- **Practical validation:** Node.js tests, JUnit/Robolectric, SQL scenarios, Playwright/Chromium, Python checks and EGL/GLES verification cover different layers.

## Go deeper

| Document | What it explains |
| :--- | :--- |
| [Architecture](ARCHITECTURE.md) | Frontend, backend, Cloudflare, WebRTC and the delivery toolchain |
| [Data lifecycle](DATA-LIFECYCLE.md) | Where data lives, retention rules and the exact deletion triggers |
| [Product decisions](PRODUCT-DECISIONS.md) | Why the features exist, their user benefits and engineering tradeoffs |
| [Testing](TESTING.md) | The tools used, source evidence and release-specific results |
| [Türkçe teknik anlatım](TEKNIK-DETAYLAR.tr.md) | Backend, Cloudflare, data handling and tests explained in Turkish |

<sub>Documentation and interface showcase. Source references describe the reviewed application repositories; live deployment state and performance acceptance are tracked separately. Third-party artwork remains the property of its respective owners.</sub>
