[**Türkçe**](README.md) · **English**

# TekHak

A local QR ticket and raffle application for community events. Attendees verify their personal ticket, opt in, and follow their prize on the same page. If a winner declines or misses the deadline, the next ranked reserve receives the offer.

**Developer Mehmet Ali Güven · Magüven Studio**

Extract **TekHak-0.2.0-Windows-x64.zip** and double-click **BASLAT.cmd**. It includes Python, SQLite, QR encoding and image decoding. The organizer dashboard runs on the host computer. Attendees connect their phones to the same local network. The interface is in Turkish.

Select **Demo aç** to open a sample event. Join by entering a first and last name, then use **Tekrar katılmayı dene** to see the existing ticket keep one entry. You can also open and scan a sample ticket. Start the draw from the dashboard to see the wheel animate, then try a primary winner declining to see a reserve called for that prize.

- Register verified people manually, map CSV columns or send authenticated check-ins. Reuse a stable person ID across ticket providers to preserve one raffle entry per event and attendee.
- Define custom QR payload rules and source tags. Print a personal QR or distribute a private ticket link.
- Set the name and quantity of each prize. A prize for 100 people has 100 primary winners and 100 ordered reserves. The demo can fill the pool with sample attendees.
- Close participation, freeze the eligible pool and draw distinct winners and reserves. Each prize has its own reserve queue. A server timer processes prize deadlines while organizer tabs are closed.
- Display shortened winner names on the projection screen, export CSV reports and back up or restore the SQLite database.

With Python 3.10+ the source runs with **python uygulama/server.py**. Test with **python -m unittest discover -s testler -v**. Build the release with **python paketle.py**. The builder verifies the pinned official Windows runtime. The package contains sample assets and starts with an empty local database. [Integration reference](ENTEGRASYON.md) · [Sample client](ornekler/giris_bildir.py)

The original design boards are in **tasarim/**. The developer has reserved the project's licensing decision. Third-party licenses accompany the components.
