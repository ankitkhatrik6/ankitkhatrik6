<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" alt="Ankit Khatri KC, developer in Kathmandu, Nepal" width="100%">
</picture>

<p align="center">
  <a href="https://ankitak.com.np"><b>Website</b></a> &nbsp;·&nbsp;
  <a href="mailto:ankitkhatrik6@gmail.com"><b>Email</b></a> &nbsp;·&nbsp;
  <a href="https://github.com/ankitkhatrik6?tab=repositories"><b>Repositories</b></a>
</p>

### Open source enthusiast · Learning AI engineering · Interested in app development

I'm a BSc CSIT student in Kathmandu who likes building in the open: Android apps, web systems and typed libraries for Nepal. I'm learning AI engineering, and [AcruX](https://github.com/ankitkhatrik6/AcruX), my on-device LLM app, is where it meets app development.

---

## Engineering highlights

### [AcruX](https://github.com/ankitkhatrik6/AcruX) · a language model that fits in your pocket
`Kotlin` `Jetpack Compose` `llama.cpp` &nbsp; [**Download →**](https://github.com/ankitkhatrik6/AcruX/releases/latest)

> **Challenge:** run a 3B model on a phone, where memory and context are scarce.

- **Memory guard** scales the context window to free RAM and retries smaller if loading runs out of memory.
- **Context budgeting** reserves room for the reply, then fits documents and recent turns around it.
- **Verified installs** check the resumable model download by exact size and SHA-256.

### [AUREN](https://github.com/ankitkhatrik6/auren-apk) · music sized to the journey
`Kotlin` `Jetpack Compose` &nbsp; [**Download →**](https://github.com/ankitkhatrik6/auren-apk/releases/latest)

> **Challenge:** keep the music going when traffic makes a trip run long.

- **Journey** plans a route and builds a queue longer than the estimated travel time.
- **Offline trips** store the route, queue the soundtrack for download and cache map tiles along the way.
- **Adaptive interface** takes its colours from the current cover art.

### [KhajaPOS](https://github.com/ankitkhatrik6/KhajaPOS) · one system for the restaurant counter
`Laravel 12` `PHP 8.2` `MySQL/MariaDB`

<img src="assets/projects/khajapos-dashboard.jpg" alt="KhajaPOS dashboard" width="100%">

- **Operations:** billing, raw-material stock with low-stock alerts, and sales and profit reporting in NPR.
- **Access control:** separate admin, cashier and stock manager roles.
- **Delivery:** runs in the browser or installs on Debian/Ubuntu from a `.deb` package.

### [LoveStream](https://github.com/ankitkhatrik6/LoveStream) · two screens, one timeline
`React` `TypeScript` `WebSockets` `WebRTC`

- **Sync** with latency compensation across play, pause and seek.
- **One socket** carries playback, chat and video-call signalling.
- **Recovery** through automatic reconnection, without rejoining by hand.

---

## Libraries for developers

| Package | What it does | Install |
| :-- | :-- | :-- |
| [**nepsehub**](https://github.com/ankitkhatrik6/nepsehub) | Nepal Stock Exchange market data, as a library and CLI | `npm i nepsehub` |
| [**nepgeo**](https://github.com/ankitkhatrik6/nepgeo) | Provinces, districts, local levels and wards, bilingual search and GeoJSON | `npm i nepgeo` |
| [**tu-scraper**](https://github.com/ankitkhatrik6/tu-scraper) | Notices from Tribhuvan University portals through one API | `npm i tu-scraper` |
| [**sajilo-alert**](https://github.com/ankitkhatrik6/sajilo-alert) | Lightweight, accessible replacement for `alert()` | `npm i sajilo-alert` |

```bash
npx nepsehub stock NABIL
```

## Tools for students and builders

- [**TU Coverify**](https://github.com/ankitkhatrik6/tu-coverify) typesets TU lab covers and indexes with Typst, exporting to PDF, DOCX and images.
- [**8085-kit**](https://github.com/ankitkhatrik6/8085-kit) recreates the microprocessor trainer kit in the browser, with 15 experiments.

- [**TU Notifier**](https://github.com/ankitkhatrik6/tu-notifier) pushes university notices to Discord, built on tu-scraper.
- [**TU Compiler**](https://github.com/ankitkhatrik6/tu-compiler) is a browser IDE for C/C++ lab work that uses the Gemini API to simulate compiling and running.
- [**GitHouse**](https://github.com/ankitkhatrik6/GitHouse) draws your public GitHub activity as a house.
- [**FlappyBird**](https://github.com/ankitkhatrik6/FlappyBird) is the arcade classic in Python.

## Toolkit

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/toolkit-dark.svg">
  <img src="assets/toolkit-light.svg" alt="TypeScript, Kotlin, PHP, Python, React, Next.js, Node.js, Django, Laravel, Tailwind CSS, Android, Jetpack Compose, MySQL, Firebase, Git, GitHub Actions" width="100%">
</picture>

---

<p align="center"><b>Have something worth building?</b><br><a href="mailto:ankitkhatrik6@gmail.com">Write to me</a></p>
