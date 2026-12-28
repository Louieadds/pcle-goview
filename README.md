# PCLE GoView

Remote support app of PCLE Computer Sales & Services for Windows. It is a modified version of
[RustDesk](https://github.com/rustdesk/rustdesk) 1.5.5, under the AGPL-3.0 license (see `LICENSE`).
The complete source is that RustDesk release plus the changes made by `rebrand.py` in this repository.

## Two apps

| File | For | What it does |
|---|---|---|
| `PCLE-GoView-Technician.exe` | PCLE technicians | Connects to customers; can also be installed |
| `PCLE-GoView-Support-qs.exe` | Customers | Shows an ID and an Accept button; cannot connect to other PCs |

Keep `GoView-Support-qs` in the customer file's name: the name turns on customer mode.

## Setup, in order

1. **DNS**: A record `goview` on pcleph.com, pointing to the server's IP address.
2. **Server** (Ubuntu with Docker): open TCP 21115-21119 and UDP 21116, copy `server/docker-compose.yml`
   to the server, and run `docker compose up -d`.
3. **Key**: copy the text of `data/id_ed25519.pub` into `server_public_key` in `goview.json`.
   Never share or commit `id_ed25519` (without .pub). Back it up: if it is lost, every app must be rebuilt.
4. **Build**: Actions > Build PCLE GoView (Windows) > Run workflow. Download `PCLE-GoView-Windows`.

"Test build" in step 4 checks the build before the server exists; that app cannot connect.

## Web browser

A technician can open rustdesk.com/web and point it at our server. That needs HTTPS (WSS) for ports
21118 and 21119 on the server, which is not set up here yet.
