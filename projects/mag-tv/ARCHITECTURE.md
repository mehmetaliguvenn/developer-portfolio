# Architecture

[Project](README.md) · [Türkçe anlatım](TEKNIK-DETAYLAR.tr.md) · [Data lifecycle](DATA-LIFECYCLE.md) · [Testing](TESTING.md)

MAG TV separates the interface, room coordination and media transport. Supabase manages application data and server-side rules. WebRTC carries peer media, with Cloudflare STUN/TURN supporting connection establishment and relay.

## Technology and responsibility

| Layer | Technology used | Responsibility |
| :--- | :--- | :--- |
| Web application | JavaScript, HTML/CSS, Vite | Discovery, room UI, player controls and application build |
| Web playback | HLS.js, browser media APIs | Compatible HLS playback, tracks and subtitles |
| Android application | Java 17, Kotlin audio processor, Android WebView | Native screens, web integration and audio processing |
| Android playback | Android Media3 / ExoPlayer, SurfaceView | Media decoding, native playback and device-specific effects |
| Identity | Supabase Auth | Anonymous authenticated sessions and caller identity |
| Database | PostgreSQL on Supabase | Rooms, members, messages, playback state, voting and temporary signaling |
| Server logic | PostgreSQL functions and Supabase Edge Functions in TypeScript | Authorization, room actions, catalog access and TURN credential issuance |
| Real-time state | Supabase Realtime private channels | Notify eligible clients when room state changes |
| Media transport | WebRTC | Voice, screen sharing and peer data channels |
| Connection support | Cloudflare Realtime STUN/TURN | NAT traversal and a relay path when a direct connection cannot be established |
| Catalog metadata | TMDB integration through server-side functions | Titles, artwork and discovery metadata |
| Delivery | Git, GitHub, GitHub Actions; Vercel configuration in the web repository | Version history, selected build/QA workflows and web deployment configuration |

## Runtime relationships

```mermaid
flowchart TD
    UI["Web and Android clients"] -->|"Authenticated actions"| RPC["Supabase RPC and Edge Functions"]
    RPC --> DB[("PostgreSQL")]
    DB -->|"State changes"| RT["Private Realtime channels"]
    RT -->|"Refresh authorized state"| UI
    UI -->|"Voice, screen and peer messages"| RTC["WebRTC"]
    RPC -->|"Issue temporary credentials"| TURN["Cloudflare TURN"]
    RTC -. "Relay when needed" .-> TURN
    UI --> PLAYER["Browser or Media3 player"]
```

Room state and signaling are control data. Audio and screen frames follow the WebRTC media path; they are not stored as room database records by the reviewed implementation.

## What happens when a room opens?

1. The client obtains an anonymous authenticated Supabase session.
2. Room actions call the public RPC, which delegates to server-side room logic.
3. The server checks the caller's identity, room membership, status and permitted action.
4. Private Realtime events tell eligible clients to fetch a fresh authorized snapshot.
5. Timestamped playback state, version checks and synchronization logic coordinate the players.
6. Voice and screen-sharing connections use WebRTC. Eligible members can request temporary TURN configuration through the backend.

The database schema keeps room objects in an isolated private schema. RLS is enabled and direct client table privileges are revoked. The authorization boundary is the server-side RPC and private channel policy, rather than a hidden frontend control.

## Cloudflare: the exact integration

The implementation is in `supabase/functions/nova-turn/index.ts` in the web application repository.

- The function accepts an authenticated request and validates the room identifier.
- It calls the room RPC's `turn-eligibility` action; accepted membership and request limits are checked server-side.
- Server environment variables hold the Cloudflare TURN key ID and API token.
- The backend calls Cloudflare's credential-generation API with a **600-second TTL**.
- The client receives ICE server configuration and temporary credentials. The long-lived API token stays on the server.
- If TURN secrets are absent, the code returns STUN-only configuration with `relayAvailable: false`. That mode does not provide a TURN relay.
- `src/ice.js` also exposes forced UDP and TLS/443 relay configurations for verification.

The purpose is to support voice and screen-sharing connections across network conditions where direct peer connectivity is unavailable. Successful credential issuance and successful end-to-end relay media are separate checks.

Cloudflare Workers, Pages, D1 and R2 are not part of the MAG TV integration established by these source files. The web repository contains a Vercel build and routing configuration. A Cloudflare setup used for a separate website should not be presented as this application's hosting architecture.

## Git, GitHub, Supabase and Cloudflare

| Component | Job in this project | Example |
| :--- | :--- | :--- |
| Git | Track source changes | Review or restore a code revision |
| GitHub | Host repositories and release/QA workflows | Keep source history and run a selected Actions workflow |
| Vercel configuration | Define the web build and SPA routes | Build Vite output and route room URLs to the application |
| Supabase | Run the application backend | Check room permissions and persist playback state |
| Cloudflare TURN | Support WebRTC media connections | Provide a relay when direct connectivity fails |

These components complement one another. TURN and a database solve runtime needs that source control does not provide.

## Playback and performance

| Device | Approach |
| :--- | :--- |
| Web | Browser playback and contextual enhancement settings, including the illustrated FSRCNNX / SSimSuperRes options |
| Android phone | Native Media3 playback; the documented 3.9.6 Balanced path uses FSRCNNX without SSimSuperRes |
| Android TV | A lighter sharpening policy; Advanced is mapped away from the expensive mobile path |
| Android progressive media | A 128 MiB LRU cache for eligible HTTPS file sources; live manifests use the network |

The Android project is primarily Java, with Kotlin used in its audio processor. The shader models are integrated third-party techniques. The project does not claim to have trained or invented them.

## Source basis

Reviewed on **29 November 2026**: web revision `e8fabfd81f03`, Android revision `986cfc1f95aa`.

| Subject | Application source reference |
| :--- | :--- |
| Auth and RPC client | Web: `src/service.js` |
| Room and channel authorization | Web: `supabase/migrations/20261023102742_nova_share_initial.sql` |
| Room recovery and dispatch | Web: `supabase/migrations/20261028174338_web_3_2_room_recovery.sql` |
| TURN integration | Web: `supabase/functions/nova-turn/index.ts`, `src/ice.js` |
| Catalog service | Android/backend: `supabase/functions/mag-search/service.ts`; web: `supabase/functions/nova-catalog/index.ts` |
| Android dependencies and languages | Android: `app/build.gradle` |
| Device rendering policy | Android: `PicturePolicy.java`, `docs/QUALITY-3.9.6.md` |
| Web deployment configuration | Web: `vercel.json` |

Source paths refer to the application repositories, which are maintained separately from this public showcase. This is a source-based architecture review, not a new inspection of live project settings.

## Official references

- [Cloudflare — Generate TURN credentials](https://developers.cloudflare.com/realtime/turn/generate-credentials/)
- [Supabase — Edge Functions](https://supabase.com/docs/guides/functions)
- [Supabase — Realtime authorization](https://supabase.com/docs/guides/realtime/authorization)
- [Git — Version control documentation](https://git-scm.com/docs/git)
