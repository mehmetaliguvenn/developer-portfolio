[**Türkçe**](README.md) · **English**

# TekHak

A local QR ticket and raffle application for community events. Attendees verify their personal ticket, opt in, and follow their prize on the same page. If a winner declines or misses the deadline, the next ranked reserve receives the offer.

**Developer Mehmet Ali Güven · Magüven Studio**

![TekHak organizer dashboard with a fictional demo event](onizleme.webp)

Extract the portable Windows x64 ZIP and double-click **BASLAT.cmd**. It includes Python, SQLite, QR encoding and image decoding. Choose **Örnek etkinliği aç** for a separate twelve-person demo. The organizer dashboard runs on the host computer. Attendees connect their phones to the same trusted local network. The interface is in Turkish.

- Register verified people manually, map CSV columns or send authenticated check-ins. Reuse a stable person ID across ticket providers to preserve one raffle entry per event and attendee.
- Define custom QR payload rules and source tags. Print a personal QR or distribute a private ticket link.
- Close participation, freeze the eligible pool and draw distinct winners and ranked reserves. A server timer processes prize deadlines while organizer tabs are closed.
- Display shortened winner names on the projection screen, export CSV reports and back up or restore the SQLite database.

With Python 3.10+ the source runs with **python uygulama/server.py**. Test with **python -m unittest discover -s testler -v**. Build the release with **python paketle.py**. The builder verifies the pinned official Windows runtime. It excludes the local database, tickets and API credentials. [Integration reference](ENTEGRASYON.md) · [Sample client](ornekler/giris_bildir.py)

The original design boards are in **tasarim/**. The developer has reserved the project's licensing decision. Third-party licenses accompany the components.
