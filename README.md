# Net+ Study

A phone-first study app for the CompTIA Network+ **N10-009** exam. It's built around three learning techniques that research supports: retrieval practice, spaced repetition and elaborative interrogation (asking why an answer is right).

**Android app:** [download the latest release](https://github.com/Slickhoz-bit/NetPlus/releases/latest)  
**Web version:** https://slickhoz-bit.github.io/NetPlus/

## What's in it

- **Today:** a daily plan built from your exam date: due reviews, a target for new questions, your weakest objective, a lab, and a weekly practice exam. It also tracks your study streak, and the Android app can send a daily reminder notification.
- **Learn:** an in-depth lesson for each of the 25 N10-009 objectives, with key points, a real-world case study, diagrams and photos of real hardware. Each lesson links to a quiz on just that objective.
- **Labs:** 21 hands-on exercises for the performance-based questions: identify connectors and tools from photos, match ports, complete a subnetting table, order firewall rules, put procedures in order, diagnose problems from command output, and find the misconfigured device.
- **Quiz:** 297 original multiple-choice questions covering every N10-009 objective. Each answer comes with an explanation, an "Ask yourself" prompt and a **Go deeper** panel explaining why each wrong option is wrong. You can filter by domain, or drill only questions that are due for review or that you missed.
- **Practice exam:** 90 questions in 90 minutes (or a 30-question mini exam), weighted by the official domain percentages. You can flag questions and jump between them, and the exam survives a reload.
- **Drills:** flashcards, ports, subnetting, a 150-term acronym drill and a brain dump for each objective.
- **Flashcards:** 66 key concepts with spaced review. Items you get right come back after 1, 3, 7, 14 and 30 days; misses come back tomorrow. You can type what you remember before you reveal the answer.
- **Ports drill:** the N10-009 well-known ports, asked both ways (service to port, and port to service).
- **Subnetting drill:** random problems asking for the network, broadcast, first and last host, host count or mask, with a worked block-size explanation.
- **Progress:** mastery for each domain, weighted by the exam, a list of items due today, score history, a daily routine, progress backup and restore, and a "What's new" list.

Progress is stored on your device only. Use **Progress → Back up or move your progress** to copy it to another device or browser. The questions are original practice items, not real exam content.

## Android app

Download the latest `NetPlusStudy-x.y.z.apk` from [Releases](https://github.com/Slickhoz-bit/NetPlus/releases/latest) and open it. The first time, Android will ask you to allow installs from your browser or file manager.

The app works fully offline. It checks this repo's latest release when you open it, and at most once a day after that. You can also tap **Progress → What's new → Check for updates**. When a newer version is out, the app downloads and installs it, and your progress is kept. The first time, Android asks you to allow Net+ Study to install updates.

## Web version

Use it in any browser. On Android Chrome, tap ⋮ then **Install app**. On iPhone Safari, tap Share then **Add to Home Screen**. The web version also works offline, and shows an **Update now** banner when a new version is published.

## Releasing an update

1. Make your changes in `index.html`.
2. Bump `VER` in `index.html`, and add an entry at the top of `LOG` in the same file.
3. Set the same version in `version.json` (with a one-line `notes`), and as `versionName` in `android/version.properties`. Increase `versionCode` there by 1.
4. Write the release notes in `android/release-notes.md`. Installed apps show them in the update prompt.
5. Commit and push to `main`. The **Build Android app** workflow builds a signed APK and publishes release `v<version>`. GitHub Pages redeploys the web version.

### Signing key

Updates only install if every APK is signed with the same key. The workflow reads the key from the repository secret `ANDROID_KEYSTORE_B64`. That secret holds a base64-encoded PKCS12 file with alias `netplus` and password `netplus-study`.

Keep a private backup of the key file. If it's lost, future versions can't update existing installs. People would then have to uninstall and reinstall, which wipes their progress (unless they back it up first). Never commit the key to this repo.

The service worker (`sw.js`) is registered as `sw.js?v=<version>`, so each release gets a fresh offline cache automatically.

## Photos

Photos come from [Wikimedia Commons](https://commons.wikimedia.org/). `photos.json` lists each photo's Commons file name and caption. When that list changes, the build workflow runs `tools/fetch_photos.py`. The script asks the Commons API for each file's author and license, keeps only freely licensed files, saves 800px copies to `img/`, writes `img/credits.json` and commits the result. The app shows the author and license under every photo and links to the original file.

To add a photo, add an entry to `photos.json` and put its `id` in a lesson's `ph` list in `index.html`.

## Saved progress

Progress is keyed by permanent IDs, never by position in a list. Questions use `q1`, `q2` and so on, and flashcards use `c1`, `c2` and so on; each ID is the last element of its item.

Always give a new question or card the next unused ID. Never reuse or renumber an existing one. Saved data carries a version number (`v`), and older formats are migrated when the app loads.
