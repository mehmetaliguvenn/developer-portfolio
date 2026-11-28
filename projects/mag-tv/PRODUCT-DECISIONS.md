# Product decisions

[Project](README.md) · [Architecture](ARCHITECTURE.md) · [Data lifecycle](DATA-LIFECYCLE.md) · [Türkçe anlatım](TEKNIK-DETAYLAR.tr.md)

The project focuses on the full viewing journey: discover something, choose with friends, enter a room and watch. Its value comes from connecting those steps and adapting them to the device.

## From a user problem to a feature

| Situation | MAG TV response | Practical benefit |
| :--- | :--- | :--- |
| A group cannot decide what to watch | Shared film candidates and voting in the room | Give the group a visible decision process |
| Viewers need to pause or seek together | Timestamped shared playback state and synchronization logic | Coordinate actions without repeatedly announcing playback positions |
| Chat competes with the video | Separate media, participant and conversation areas | Keep the content readable while preserving conversation |
| A user wants a short side message | Memory-only instant peer chat with replacement/read/expiry rules | Avoid turning every interaction into a permanent message history |
| Direct media connections fail on some networks | Backend-issued Cloudflare TURN configuration for eligible users | Provide a relay option for WebRTC |
| A phone and TV have different controls and processing budgets | Mobile navigation, TV remote flows and different rendering policies | Match interaction and processing to the device |
| A viewer returns to an unfinished title | Local watch history and resume information on Android | Continue from the saved point |
| A device cache could keep growing | Bounded LRU media caching | Control cache storage use |

## How it relates to familiar app categories

| Product responsibility | What it solves | MAG TV's focus |
| :--- | :--- | :--- |
| Standalone media playback | Open and control a video | Combine playback with discovery and personal progress |
| Watch-party coordination | Share room state and conversation | Connect the room to film selection and device-specific playback |
| Group decision tools | Collect preferences | Make the choice part of the same viewing flow |
| Messaging | Exchange text | Offer standard room chat and a separate short-lived peer-message mode |
| Device-specific players | Adapt to hardware and input | Share a product language across web, phone and TV while varying the implementation |

This is a comparison of responsibilities, not a measured superiority claim about a named competitor. Synchronization quality, accessibility, device coverage and network reliability require their own acceptance evidence.

## Engineering choices and tradeoffs

| Choice | Why it was made | Tradeoff |
| :--- | :--- | :--- |
| Supabase + PostgreSQL functions | Centralize identity, state and transactional rules | Room behavior depends on correct migrations and authorization |
| Private Realtime notifications + authorized snapshots | Notify clients without broadcasting the full sensitive state | Requires refresh and reconnect logic |
| WebRTC media | Support live voice and screen sharing | Network conditions may require TURN; transport must be tested |
| Temporary TURN credentials | Keep long-lived API credentials on the backend | Credentials must be refreshed and issuance must be controlled |
| Native Media3 on Android | Integrate native playback and device policies | Web and Android playback paths require separate validation |
| Lightweight TV sharpening | Respect the TV's smaller processing budget | TV deliberately has fewer image-processing options |
| Local personal history | Keep Android progress available on the device | No cross-device history sync is established by those stores |
| Request-driven cleanup | Remove expired data during existing backend actions | Physical deletion time depends on subsequent requests |

## One concrete optimization example

The Android **3.9.6 release notes** describe a Balanced phone plan that keeps FSRCNNX and excludes SSimSuperRes. For the documented 720p → 1080p example, the plan drops from 12 to 8 passes and estimated intermediate texture allocation falls from approximately 111 to 84 MiB.

The same notes record fewer repeated home/menu constructions and less repeated WebView scanning in the exercised browser scenarios. These are concrete changes in processing work; they are not a universal FPS or battery-life benchmark.

Source: Android `docs/QUALITY-3.9.6.md`, with rendering policy in `PicturePolicy.java` and related player code.
