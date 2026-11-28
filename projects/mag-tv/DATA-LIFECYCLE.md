# Data lifecycle

[Project](README.md) · [Architecture](ARCHITECTURE.md) · [Türkçe anlatım](TEKNIK-DETAYLAR.tr.md) · [Testing](TESTING.md)

Data has different lifetimes depending on its purpose. Shared room state belongs in the backend; personal playback history stays on the Android device; instant peer messages live in session memory.

## Where data lives

| Data | Location | Purpose |
| :--- | :--- | :--- |
| Room, members and playback state | Supabase PostgreSQL private room schema | Coordinate accepted participants and shared playback |
| Standard room chat | PostgreSQL room message records | Provide the room conversation and recent history |
| Group selection and votes | PostgreSQL room-owned records | Maintain shared film choices |
| WebRTC signaling | Temporary PostgreSQL records | Exchange connection setup information |
| Instant chat | Client memory, transported over WebRTC data channels | Short-lived messages without an application database history |
| Android watch history and series tracking | App-private SharedPreferences | Continue watching and retain episode progress |
| Catalog responses and source matches | Backend PostgreSQL cache tables | Reduce repeated upstream requests |
| Progressive video cache | Android app cache directory | Reuse eligible downloaded media fragments |
| Explicit Android downloads | Separate Media3 download storage and index | Keep user-requested offline downloads |
| Web recommendation recency | Browser localStorage | Avoid repeating recently displayed recommendations |

## Removal and expiry rules

| Scope | Rule in the reviewed source | When it happens |
| :--- | :--- | :--- |
| Host ends a room for everyone | Delete the room row; foreign keys cascade through its related data | In the authenticated close transaction, after participant notifications are prepared |
| Room expiry | Default lifetime is 8 hours; expired rooms are treated as closed | Access checks reject use after expiry |
| Physical cleanup of expired rooms | Delete rooms whose expiry is more than 1 hour old | During a later room-creation request |
| Standard room messages | Keep the newest 200 messages in the room | Trim on a new message write; room deletion also removes them |
| WebRTC signaling | Filter out and remove signals older than 2 minutes | Filter during snapshots; prune during signaling writes |
| Pairing token | Valid for 2 minutes and consumed once | Successful pairing deletes the hashed token row; expired tokens are rejected |
| Instant peer messages | Keep only the latest body; maximum lifetime of 3 minutes | Replace on a newer message, remove on read or expiry, clear on teardown |
| Catalog home cache | 15-minute validity | Ignore expired entries on reads; prune after a successful cache write |
| Search cache | 5-minute validity | The same read and prune flow |
| Other catalog cache responses | 24-hour validity | The same read and prune flow |
| Catalog cache size | Keep the newest 500 cache rows | Backend prune function after a cache write |
| Room request-rate counters | Delete counters older than 1 day | During room creation |
| Android progressive video cache | 128 MiB limit using LRU eviction | Evict least recently used fragments as the cache fills |
| Android watch history / series | User removal; no timed expiry in the reviewed stores | Explicit record removal or clearing app data |
| Web recommendation recency | Read only records younger than 14 days, with up to 500 entries | Filter when read; rewrite storage on a subsequent save |

**Expiry is an access rule; deletion requires a trigger.** The inspected room cleanup is request-driven. It does not promise physical deletion at the exact eight-hour mark, and these migrations do not establish a periodic cron cleanup job.

## Closing a room

The later room-close migration adds deletion to the existing authorized dispatch flow. It first gathers participant notifications while membership rows are available, then removes the room in the same database transaction.

Room relationships use cascading deletes. Members, standard messages, signaling, pairings, device links, command records, choices and dependent votes are removed through those relationships. User-level rate records and unrelated rooms are outside that cascade.

The SQL cleanup test creates multiple rooms and verifies host authorization, the nine room-owned tables, unrelated-room isolation and repeat close requests. Fixtures run inside a transaction that is rolled back.

## Two different chat lifecycles

### Standard room conversation

Standard chat uses database message records. The write path keeps the newest 200 per room. Closing or physically pruning the room removes its remaining conversation.

### Instant peer messages

The active instant-chat UI uses `PeerMessages` WebRTC data channels and an `InstantBuffer`. It retains one message body in session memory, replaces it when a newer message arrives and applies a three-minute lifetime.

The recipient can mark it read; visible messages also receive an automatic read acknowledgement after eight seconds of visibility. Read acknowledgements remove the recipient's copy, and the sender removes its copy after all intended recipients acknowledge. The maximum lifetime handles remaining copies. Teardown clears the buffer.

The older server-side instant-broadcast RPC has a separate two-minute payload expiry. It should not be confused with the active peer-chat path or the normal database-backed room conversation.

## Cache is different from a download

The 128 MiB Android cache applies to eligible progressive media files. It does not define the retention of explicit offline downloads. The download manager has a separate index and storage, user removal and a 100-item admission limit.

Similarly, watch history and series tracking are persistent local preferences. They are not erased by the temporary room cleanup.

## Source references

| Topic | Application source |
| :--- | :--- |
| Room defaults and cascading relationships | Web: initial room migration and `20261024110100_final_edition_choice_rooms.sql` |
| Request-driven cleanup and message limits | Web: `20261028174338_web_3_2_room_recovery.sql` |
| Host-close deletion | Web: `20261108130946_close_room_data_on_host_end.sql` |
| Cleanup verification | Web: `tests/room-cleanup.sql` |
| Instant peer chat | Web: `src/instant-chat.js`, `src/peer-messages.js` |
| Catalog TTL and cleanup | Android/backend: `supabase/functions/mag-search/service.ts`, `20261014171406_mag_search_foundation.sql` |
| Device storage | Android: `WatchHistory.java`, `SeriesStore.java`, `MagMediaCache.java`, `MagDownloads.java` |
| Recommendation recency | Web: `src/recommendations.js` |

These rules describe application records and client memory in the reviewed source. They are not a provider-wide backup or logging retention policy.
