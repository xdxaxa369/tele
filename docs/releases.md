# releases

all 521 patches, newest release first. [features](features.md) groups them by settings page.

### QT (Quantum-Tele) v7.5.4.1

Based on Telegram Desktop 7.5.4 and Tele 33. Telegram Desktop now includes the export test updates previously carried in patch 449.

**TranslateGemma 4B** — Choose **QT → Privacy → Translation model → TranslateGemma 4B**. Save the new setup script and run it with Python 3.12. The script downloads dependencies outside QT’s proxy. Return to the picker to download or select the model.

| # | what it does | where to toggle |
|---|---|---|
| [449](../patches/tdesktop/0449-fix-preserve-replies-on-docked-files-and-local-folde.patch) | preserve replies on docked attachments, rich message summaries and local folder limits when selecting chats | always on |
| [494](../patches/tdesktop/0494-fix-close-chat-search-safely-on-restart-and-shutdown.patch) | prevent a crash when closing chat search during restart or shutdown | always on |
| [495](../patches/tdesktop/0495-fix-install-the-selected-translategemma-runtime-by-d.patch) | install the TranslateGemma runtime from its setup script without extra flags | QT → privacy → translation model → TranslateGemma 4B |
| [496](../patches/tdesktop/0496-fix-check-visible-folders-when-reordering-the-sideba.patch) | check the visible folder list when the active folder disappears during sidebar reordering | always on |

### QT (Quantum-Tele) v7.5.3.8

**Casual translations** — In **QT → Sending → Translate before sending**, turn on **Casual translations** for conversational English ↔ Russian. It applies only to outgoing translations.

**TranslateGemma 4B** — Open **QT → Privacy → Translation model → TranslateGemma 4B**. Save the setup script and run it with Python 3.12 and the `--gemma` flag. Return to the model picker to download the [2.49 GB model](https://huggingface.co/Menterium/translategemma-4b-it-GGUF) and select it. The setup script downloads dependencies outside QT’s proxy. Translation runs locally on Windows x64, Linux x86-64 or Apple silicon with a compatible graphics runtime. The first translation loads the model. Check wording, numbers and names before sending important messages.

| # | what it does | where to toggle |
|---|---|---|
| [491](../patches/tdesktop/0491-fix-load-the-webrtc-smart-pointer-definition-first-o.patch) | fix a macOS build error in the WebRTC calling library | always on |
| [492](../patches/tdesktop/0492-fix-guard-restored-accounts-and-sign-in-windows-duri.patch) | guard account changes during sign-in and window restoration and add a [one-launch recovery option](launch-flags.md#startup-recovery) | always on |
| [493](../patches/tdesktop/0493-feat-translate-chat-messages-locally-with-translateg.patch) | choose TranslateGemma for offline translation and use conversational English and Russian for outgoing messages | QT → sending → translate before sending → casual translations, off. QT → privacy → translation model |
| [1025](../patches/Telegram/lib_ui/0018-fix-ignore-invalid-macos-window-drag-coordinates.patch) | ignore invalid macOS window drag coordinates | always on |

### QT (Quantum-Tele) v7.5.3.6

**Images** — **Translate image** uses your default translation language. On Windows, open **QT → Privacy → Language packs → Set up** and run the updated script once with Python 3.12 for English and Russian text recognition. Setup downloads the engine and recognition files outside QT’s proxy. Your existing translation packs stay installed.

**Private chats** — Choose **Translate** on Send or the whole draft to remember the language for this contact and account. Highlight text to translate just the selection. Use **Stop translating** on Send to switch it off. Forwarded originals stay unchanged.

| # | what it does | where to toggle |
|---|---|---|
| [488](../patches/tdesktop/0488-fix-keep-encrypted-transfers-in-memory-and-isolate-t.patch) | open encrypted attachments in memory, save only on request and check incoming text and photos in a restricted helper | QT → privacy → encrypted messages |
| [489](../patches/tdesktop/0489-fix-give-media-downloads-time-to-connect-over-tor.patch) | give slow Tor connections more time to start downloading media | proxy settings → use Tor |
| [490](../patches/tdesktop/0490-fix-recognize-russian-images-and-remember-outgoing-t.patch) | read Russian screenshots, translate images into your default language and remember the outgoing language per chat | image viewer → translate image, right-click send → translate |

### QT (Quantum-Tele) v7.5.3.5

**Outgoing messages** — Right-click Send in a private chat and choose **Translate**. Review the first translation, then send. QT remembers the language for that contact and account on this device. Use the same menu to change it or **Stop translating**. To translate just once, right-click the text instead.

New messages, replies, comments on forwards and standard attachment captions translate locally before sending, even with **Offline translation** off. A failed translation leaves the draft unsent. Forwarded originals, edits, rich posts, bot commands and voice messages stay unchanged. Normal Telegram cloud drafts still sync.

**Models** — In **QT → Privacy → Translation model**, keep Argos or download [M2M100 418M](https://huggingface.co/mydubber-org/m2m100-418M-ct2-int8) (496 MB) or [MADLAD-400 3B](https://huggingface.co/Zoowr/madlad400-3b-mt-ct2-int8) (2.96 GB). Select the downloaded model to use it. All use the [same setup](#qt-quantum-tele-v7534). **Back** keeps downloading while QT runs. **Cancel download** stops it. Wording and accuracy vary by model.

**Images** — Turn on **Offline translation**, open a photo and choose **Translate image** from its menu. Choose **Show original** to remove the overlay. Recognition uses Windows OCR, Apple Vision or the local Tesseract library and its installed languages on Linux. Protected and disappearing media are excluded.

| # | what it does | where to toggle |
|---|---|---|
| [487](../patches/tdesktop/0487-feat-translate-images-and-outgoing-messages-with-sel.patch) | translate images, remember a local outgoing language per contact, choose a model and download packs in the background | QT → privacy → translation, Send menu and image viewer |

### QT (Quantum-Tele) v7.5.3.4

Turn on **QT → Privacy → Offline translation**. Open **Language packs → Set up** and save the script. Run it once with Python 3.12 from the download folder. Setup downloads the engine and language detector outside QT’s proxy.

- Windows — `py -3.12 -I QT-translate.py`
- Linux and macOS — `python3.12 -I QT-translate.py`

Choose a language in **Language packs** to see the size and download it. Each of the 38 packs works both ways with English. Translation between two other languages can go through English, which may affect wording. Existing Russian packs still work.

Translation stays on your device. Missing packs stop translation. For decrypted messages, choose **Translate offline**. Regular cloud drafts still sync.

QT asks before a Mini App reads the clipboard or an online service sees a calculation or Telegram object. Decrypted copies are blocked from Mini App clipboard requests and clear after one minute or on lock.

On Windows x64, Linux x64 and macOS 10.15 or later, open **Settings → Advanced → Connection type → Use Tor**. Download the [Tor Expert Bundle](https://download.torproject.org/tor/) or choose the official 16.0.4 archive for your platform. QT checks the archive against a pinned SHA-256 digest before each launch. The first download uses your current connection. Choose a local archive to skip that request.

Restart QT to switch. Tor takes priority over the saved proxy. If Tor is unavailable, messaging stays offline. Turn Tor off and restart to restore the previous proxy settings. The archive and Tor state stay in the profile. This option stays on the device when you export settings.

Telegram can still identify your account. External browsers and other programs use their own network settings. QT is independent of the Tor Project.

| # | what it does | where to toggle |
|---|---|---|
| [486](../patches/tdesktop/0486-feat-ask-before-sharing-clipboard-text-or-using-calc.patch) | ask before a Mini App reads the clipboard or a calculation or Telegram object goes to an external service | with Mini Apps, Calcmula or View as TL |
| [485](../patches/tdesktop/0485-feat-protect-decrypted-copies-and-clear-them-after-o.patch) | block Mini App requests for protected copies and clear decrypted text from the clipboard after a minute or on lock | with encrypted messages |
| [484](../patches/tdesktop/0484-fix-use-only-the-app-language-for-emoji-and-sticker-.patch) | use only the app language for emoji and sticker searches | QT → privacy → devices → reduce connection details, off |
| [483](../patches/tdesktop/0483-feat-download-offline-translation-packs-for-38-langu.patch) | search and download 38 two-way language packs for offline translation | QT → privacy → translation → language packs, with 480 |
| [482](../patches/tdesktop/0482-fix-group-encryption-controls-in-privacy-and-simplif.patch) | manage keys, protected chats and forwarding together and compare fingerprints in groups | QT → privacy → encryption |
| [481](../patches/tdesktop/0481-fix-keep-tor-sessions-connected-and-show-telegram-la.patch) | keep healthy Tor sessions open during network changes, load fewer messages initially and show Telegram latency in proxy settings | with 476 |
| [480](../patches/tdesktop/0480-feat-translate-english-and-russian-on-device-with-op.patch) | translate English and Russian locally with formatting and custom emoji | QT → privacy → translation → offline translation, off |
| [479](../patches/tdesktop/0479-fix-reopen-the-same-visible-window-and-profile-after.patch) | reopen the same profile in a visible window after restarting QT on Windows | always on |

### QT (Quantum-Tele) v7.5.3.3

| # | what it does | where to toggle |
|---|---|---|
| [478](../patches/tdesktop/0478-feat-support-tor-on-intel-and-apple-silicon-macs.patch) | use the matching Tor bundle on Intel and Apple silicon Macs and block weather location requests while Tor is on | with 476 |
| [477](../patches/tdesktop/0477-fix-keep-the-current-profile-and-privacy-flags-on-ma.patch) | keep the selected profile and network privacy flags when QT restarts on macOS | always on |
| [476](../patches/tdesktop/0476-feat-add-optional-tor-routing-to-proxy-settings.patch) | route messages and media for all accounts through Tor and block calls, live streams and web apps | QT → privacy → connection → use Tor, off, needs a restart |
| [1024](../patches/Telegram/lib_webview/0001-feat-block-embedded-browsers-in-tor-mode.patch) | prevent embedded browsers from opening outside Tor | with 476 |
| [475](../patches/tdesktop/0475-fix-copy-decrypted-text-and-selections-across-encryp.patch) | copy a whole decrypted bubble or just the highlighted text, even across encrypted parts | with 435 |

### QT (Quantum-Tele) v7.5.3.2

Based on Telegram Desktop 7.5.3 and Tele 33. QT keeps its signed updater and excludes Tele’s support mini-app, update prompts, mascot, demo and download tracking.

Earlier rows describe the original patches. QT disables their diagnostic histories, crash reporting and Tele server connections. Optional saved edits and deleted messages still use local storage.

| # | what it does | where to toggle |
|---|---|---|
| [434](../patches/tdesktop/0434-fix-save-selected-media-without-recording-download-p.patch) | save selected media without recording a list of download paths | always on |
| [447](../patches/tdesktop/0447-fix-draw-encrypted-previews-with-the-desktop-rendere.patch) | draw encrypted previews with the current desktop renderer | with 435 |
| [460](../patches/tdesktop/0460-fix-disable-crash-reports-and-freeze-dumps-across-de.patch) | disable crash reports and freeze dumps | always on |
| [461](../patches/tdesktop/0461-fix-disable-diagnostic-logs-and-call-and-premium-tel.patch) | disable diagnostic logs and app, call and Premium telemetry | always on |
| [462](../patches/tdesktop/0462-fix-stop-recording-read-receipts-notifications-and-s.patch) | stop recording notification, read receipt and script activity histories | always on |
| [463](../patches/tdesktop/0463-fix-stop-recording-contacts-activity-timestamps.patch) | stop keeping a timestamp history of contact activity | always on |
| [466](../patches/tdesktop/0466-fix-remove-tele-support-links-and-use-bundled-releas.patch) | use bundled release notes and remove Tele support links | always on |
| [467](../patches/tdesktop/0467-fix-remove-remote-verification-badges-usernames-and-.patch) | disconnect the Tele badge and notice service | always on |
| [468](../patches/tdesktop/0468-feat-reduce-device-and-time-zone-details-sent-at-con.patch) | send a generic desktop name, OS family and app language without the time zone or CPU type | QT → privacy → devices → reduce connection details, off, needs a restart |
| [469](../patches/tdesktop/0469-feat-hide-your-ip-from-the-other-person-in-private-c.patch) | use relays for new private calls and stop the call if a relay is unavailable | QT → privacy → connection → hide IP in private calls, off |
| [470](../patches/tdesktop/0470-feat-require-an-explicit-proxy-for-telegram-messages.patch) | keep Telegram messaging offline unless a selected proxy has an IP address | QT → privacy → connection → require proxy for messages, off, needs a restart |
| [471](../patches/tdesktop/0471-fix-silence-helper-and-passkey-errors-and-remove-the.patch) | silence helper and passkey diagnostics and remove the crash upload address | always on |
| [472](../patches/tdesktop/0472-fix-keep-isolated-test-profiles-from-changing-window.patch) | keep Windows shortcuts unchanged for isolated profiles that skip URL registration | always on |
| [473](../patches/tdesktop/0473-fix-translate-privacy-search-terms-and-update-errors.patch) | translate privacy search terms and updater errors in Russian and Ukrainian | always on |
| [474](../patches/tdesktop/0474-fix-draw-script-and-notification-rows-on-telegram-de.patch) | draw script and notification rows with the current desktop renderer | always on |
| [1021](../patches/Telegram/ThirdParty/tgcalls/0001-fix-keep-private-and-group-call-diagnostics-out-of-t.patch) | silence private and group call diagnostics in the call library | with 461 |
| [1022](../patches/Telegram/ThirdParty/tgcalls/0002-feat-enforce-relay-only-ice-candidates-for-private-c.patch) | allow only relay candidates for private calls in the call library | with 469 |
| [1023](../patches/Telegram/ThirdParty/tgcalls/0003-fix-skip-call-network-histories-when-statistics-are-.patch) | skip network history in the call library when statistics are disabled | with 461 |

### QT (Quantum-Tele) v7.5.2.2

| # | what it does | where to toggle |
|---|---|---|
| [457](../patches/tdesktop/0457-fix-keep-passive-chat-activity-private-in-ghost-mode.patch) | keep hidden reads, story views and emoji taps out of delayed updates across windows, and hide secret chat typing before a profile loads | with 31 |
| [458](../patches/tdesktop/0458-feat-hide-the-operating-system-version-in-active-ses.patch) | share only the operating system family with Telegram for all accounts on this device | QT → privacy → devices → hide OS version, off, needs a restart |
| [459](../patches/tdesktop/0459-fix-make-decrypted-files-easy-to-save.patch) | save a decrypted attachment from its message menu or choose save as in the decrypt file dialog | with 435 |

### QT (Quantum-Tele) v7.5.2.1

Telegram Desktop 7.5.2 now includes Tele’s fix for wrapped text in tables.

| # | what it does | where to toggle |
|---|---|---|
| [445](../patches/tdesktop/0445-fix-support-mentions-replies-and-forwarding-in-encry.patch) | open mentions, read decrypted reply previews, send stickers and choose how to forward into an encrypted chat | with 435 |
| [446](../patches/tdesktop/0446-fix-retry-file-parts-on-active-upload-sessions.patch) | retry interrupted file parts using an active upload connection | always on |
| [448](../patches/tdesktop/0448-fix-keep-disappearing-round-videos-protected-from-sc.patch) | preserve screen protection for disappearing round videos | always on |
| [450](../patches/tdesktop/0450-fix-link-native-export-settings-and-editor-tests.patch) | check export and editor behavior with the QT settings used in the desktop client | always on |
| [451](../patches/tdesktop/0451-fix-preserve-reply-quotes-alongside-native-message-s.patch) | keep reply quotes consistent when showing a message summary | with 345 |
| [452](../patches/tdesktop/0452-fix-test-bot-invitations-and-branded-export-notices.patch) | check message export against the current Telegram message types | always on |
| [453](../patches/tdesktop/0453-fix-give-quantum-tele-its-own-linux-and-macos-deskto.patch) | give QT its own desktop identity and link handler on Linux and macOS | always on |
| [454](../patches/tdesktop/0454-feat-install-signed-qt-updates-on-linux-and-macos.patch) | check and install signed QT updates on Linux and macOS | settings → QT → updates |
| [455](../patches/tdesktop/0455-fix-pin-the-bundled-widget-helper-in-linux-qt-releas.patch) | verify the bundled widget helper before launching it on Linux | always on |
| [456](../patches/tdesktop/0456-fix-build-jpeg-xl-for-both-macos-architectures-on-in.patch) | build JPEG XL image support for both Mac architectures on an Intel runner | always on |

### QT (Quantum-Tele) v7.5.1.4

| # | what it does | where to toggle |
|---|---|---|
| [440](../patches/tdesktop/0440-feat-collapse-encrypted-messages-in-expandable-quote.patch) | show encrypted text in a collapsed quote that readers can expand | with 435 |
| [441](../patches/tdesktop/0441-fix-keep-decrypted-chat-bubbles-stable-on-send-and-r.patch) | keep earlier decrypted messages in place when sending or receiving a new message | with 435 |
| [442](../patches/tdesktop/0442-feat-install-signed-windows-updates-in-qt.patch) | check for signed Windows updates in QT and restart to install them | QT → updates → update automatically, off |
| [443](../patches/tdesktop/0443-fix-show-the-remaining-group-slow-mode-wait.patch) | show the time left in a group's slow mode countdown | always on |
| [444](../patches/tdesktop/0444-fix-wait-for-delivery-between-encrypted-message-part.patch) | wait for confirmation before sending the next part of an encrypted message and pause for any wait Telegram reports | with 435 |

### QT (Quantum-Tele) v7.5.1.3

| # | what it does | where to toggle |
|---|---|---|
| [465](../patches/tdesktop/0465-fix-keep-deleted-messages-across-accounts-and-chat-t.patch) | keep deleted messages separately for each account, even after a chat timer expires | QT → messages → keep deleted messages, off |
| [439](../patches/tdesktop/0439-feat-calculate-math-units-and-telegram-stars-on-devi.patch) | calculate expressions, units and Telegram Stars locally at 1,000 Stars per 15 USD | QT → sending → calculate with calcmula.app → calculate on this device first, off |

### QT (Quantum-Tele) preview

| # | what it does | where to toggle |
|---|---|---|
| [435](../patches/tdesktop/0435-feat-encrypt-private-messages-and-files.patch) | encrypt messages and files in private chats and saved messages, with verified keys, local search and password-protected backups | QT → privacy → encryption → encrypted messages (experimental), off |
| [436](../patches/tdesktop/0436-feat-run-quantum-tele-alongside-existing-windows-cli.patch) | run QT alongside other Windows clients with its own shortcuts, notifications, link handler and manual updates | always on |
| [437](../patches/tdesktop/0437-feat-simplify-encryption-setup-and-key-backups.patch) | shorter encryption dialogs, fingerprint verification and direct password-protected key backup and restore | chat → ⋯ → encryption |
| [464](../patches/tdesktop/0464-fix-keep-manually-deleted-messages-until-their-auto-.patch) | add local retention for messages in timed chats, extended by patch 465 | QT → messages → keep deleted messages |
| [438](../patches/tdesktop/0438-feat-use-the-black-telegram-plane-for-qt-on-windows.patch) | use the Telegram paper plane on a black circle as the QT icon on Windows | default icon |

### [tele 33](https://github.com/gettele/desktop/releases/tag/v7.5.3-tele.33)

| # | what it does | where to toggle |
|---|---|---|
| [393](../patches/tdesktop/0393-fix-kept-one-time-video-messages-show-their-video.patch) | kept view-once video messages show their video instead of a black circle | with 25 |
| [394](../patches/tdesktop/0394-feat-back-up-telegram-s-own-settings-too.patch) | tele's settings backup can include telegram's own settings too, without device-bound things like download paths, devices and window positions | tele → backup, on, needs a restart to import |
| [395](../patches/tdesktop/0395-feat-what-s-new-links-each-change-to-its-setting.patch) | each change in what's new links to its setting, or to its settings page | with 72 |
| [396](../patches/tdesktop/0396-fix-files-saved-as-a-draft-in-a-topic-stay-in-that-t.patch) | files saved as a draft in a topic stay in that topic instead of going to the general one | with 97 |
| [397](../patches/tdesktop/0397-fix-editing-a-message-shows-its-link-preview-right-a.patch) | editing a message shows its link preview right away instead of loading the first link again | always on |
| [398](../patches/tdesktop/0398-fix-kept-deleted-messages-survive-busy-groups-reload.patch) | kept deleted messages survive busy groups and channels reloading their history | with 19 |
| [399](../patches/tdesktop/0399-fix-topics-comments-and-saved-chats-show-kept-delete.patch) | topics, comments and saved chats show kept deleted messages too | with 19 |
| [400](../patches/tdesktop/0400-fix-deleted-messages-are-kept-in-auto-delete-chats.patch) | messages deleted in auto-delete chats are kept unless they were about to expire anyway | with 19 |
| [401](../patches/tdesktop/0401-fix-server-history-cleanup-keeps-deleted-messages.patch) | history cleaned up by the server keeps deleted messages, while clearing it yourself still removes them | with 19 |
| [402](../patches/tdesktop/0402-fix-chat-names-can-t-make-kept-deleted-messages-expi.patch) | kept deleted messages can't expire when you look at chat names or profile info | with 19 |
| [403](../patches/tdesktop/0403-fix-messages-that-only-looked-deleted-come-back-on-t.patch) | messages that only looked deleted while history reloaded come back once the server shows them again | with 19 |
| [404](../patches/tdesktop/0404-fix-clearing-history-also-clears-kept-deleted-messag.patch) | clearing history, on this device or another, also clears its kept deleted messages | with 19 |
| [405](../patches/tdesktop/0405-fix-open-threads-show-newly-kept-deleted-messages-ri.patch) | open topics, comments and saved chats show newly kept deleted messages right away | with 19 |
| [406](../patches/tdesktop/0406-feat-what-s-new-shows-each-setting-as-an-inline-butt.patch) | what's new shows each setting as a button under its change | with 72 |
| [407](../patches/tdesktop/0407-feat-what-s-new-appears-only-in-the-first-account-op.patch) | what's new shows up only in the first account you open after an update | with 72 |
| [408](../patches/tdesktop/0408-feat-let-it-snow-in-chats.patch) | snow falls over chats | tele → interface, off |
| [409](../patches/tdesktop/0409-feat-find-people-across-cyrillic-and-latin-spellings.patch) | search finds people across cyrillic and latin spellings: "шард" finds shard, "ksenia" and "xenia" find ксения, and the like, in chats, contacts, boxes and @ suggestions. global search can ask telegram for the latin spelling too | always on, global search: tele → chats, off |
| [410](../patches/tdesktop/0410-feat-turn-off-loading-placeholders-one-by-one.patch) | telegram's loading placeholders can be turned off one by one: chat list and folders at startup, sticker and emoji packs, link preview shine, people lists, and search, ai and translation | tele → interface, on |
| [411](../patches/tdesktop/0411-feat-settings-links-can-open-settings-instead-of-a-c.patch) | links to a setting can open settings and highlight it, like before telegram 7.5.2, instead of showing it in a card. tele's own setting links get the card too | tele → messages, on |
| [426](../patches/tdesktop/0426-feat-add-eight-new-app-icons.patch) | sunny, sleepy, sticker, plush, origami, sakura, lcd and blueprint join the app icon picker | with 366 |
| [412](../patches/tdesktop/0412-feat-choose-how-much-of-a-rich-message-shows-before-.patch) | choose how much of a rich message shows before show more, from a few blocks to the whole message, and let show more open it in the chat instead of a window | tele → messages → rich messages |
| [413](../patches/tdesktop/0413-feat-show-hidden-characters-inside-messages.patch) | messages show the invisible characters hidden inside their text too, while ordinary spaces, line breaks and tabs stay as they are | with 206 |
| [414](../patches/tdesktop/0414-fix-channels-no-longer-leave-empty-space-below-new-p.patch) | channels no longer leave an empty gap below new posts | always on |
| [415](../patches/tdesktop/0415-feat-remember-where-shorter-media-stopped.patch) | videos, music and voice messages over 10 seconds resume where you left off | tele → interface, off |
| [416](../patches/tdesktop/0416-feat-show-the-edit-time-on-edited-messages.patch) | edited messages show when they were edited | tele → messages, off |
| [417](../patches/tdesktop/0417-feat-show-when-forwarded-messages-were-first-sent.patch) | forwarded messages show when the original was first sent | tele → messages, off |
| [418](../patches/tdesktop/0418-feat-edit-history-shows-what-changed.patch) | edit history shows what changed between versions word by word, with each version's time, and can copy a version or edit the message back to it | with 59 |
| [419](../patches/tdesktop/0419-feat-return-after-jumping-to-pinned-messages-search-.patch) | the down button also takes you back after jumping to a pinned message, a search result or a date | tele → messages, off |
| [420](../patches/tdesktop/0420-feat-go-to-the-first-message-from-the-calendar.patch) | the chat calendar can go straight to the first message | tele → chats, off |
| [421](../patches/tdesktop/0421-feat-show-mutual-contacts-in-profiles.patch) | profiles show a mutual contact row when you're in each other's contacts | tele → profiles and ids, off |
| [422](../patches/tdesktop/0422-feat-name-saved-files-with-a-template.patch) | downloaded files are named and sorted into folders by a template you write | tele → chats → file name template |
| [423](../patches/tdesktop/0423-feat-download-sticker-and-emoji-sets-as-zip.patch) | download sticker and emoji sets as a zip, in the formats and size you pick, with a list of their emoji | tele → chats, off |
| [424](../patches/tdesktop/0424-feat-open-ton-sites-and-wallet-addresses-outside-tel.patch) | .ton sites can open in your browser through ton.run, and wallet addresses in tonviewer or tonscan instead of money | tele → messages, off |
| [425](../patches/tdesktop/0425-feat-translate-a-selection-in-the-composer.patch) | translate just the selected part of your message from the field's menu | always on |
| [427](../patches/tdesktop/0427-fix-unread-count-changes-no-longer-flicker-rounded-w.patch) | rounded windows no longer flicker when the unread count changes | with 378 |
| [428](../patches/tdesktop/0428-feat-edit-side-menu-items-with-right-click.patch) | right-click a side menu item to rename it, change its icon, hide it or open the menu editor | tele → menus, on |
| [429](../patches/tdesktop/0429-feat-save-single-stickers-as-png-or-gif.patch) | single stickers and emoji get one save as… that saves the original file, a png, a gif or the lottie json | with 423 |
| [430](../patches/tdesktop/0430-feat-hide-the-staking-offer-in-money.patch) | the earn per year staking card in money can be hidden while you have nothing staked | tele → chats, off |
| [431](../patches/tdesktop/0431-fix-bot-commands-picked-with-docked-media-keep-the-m.patch) | bot commands picked from the list keep the media attached above the field | with 105 |
| [432](../patches/tdesktop/0432-feat-save-selected-media-to-a-folder-or-a-zip.patch) | a save button for selected messages and profile media puts all their files into a folder or one zip | tele → chats, on |
| [433](../patches/tdesktop/0433-build-use-telegram-s-fixed-qt-timer-patch-on-linux-a.patch) | linux and macos builds take telegram's fixed qt timer patch, since telegram desktop 7.5.3 pins a version that only applies on windows | always on |
| [1019](../patches/Telegram/lib_ui/0016-fix-checkboxes-and-radios-keep-their-hover-state.patch) | checkboxes and radio buttons with formatted labels highlight on hover again | always on |
| [1020](../patches/Telegram/lib_ui/0017-fix-rounded-window-corners-no-longer-flicker.patch) | the part of the rounded corners flicker fix that lives in the ui library | with 378 |

### [tele 32](https://github.com/gettele/desktop/releases/tag/v7.5.1-tele.32)

| # | what it does | where to toggle |
|---|---|---|
| [368](../patches/tdesktop/0368-fix-private-chats-and-channels-only-suggest-aliases-.patch) | private chats and channels only suggest aliases of bots in the @ list, people's aliases stay in groups | with 69 |
| [369](../patches/tdesktop/0369-fix-ghost-mode-goes-offline-right-after-every-read-a.patch) | with your online status hidden, ghost mode goes offline right after every read and send, so marking as read, reading when you reply, polls and scheduled sends no longer show you online for 5 minutes | with 62 |
| [370](../patches/tdesktop/0370-feat-turn-off-post-reading-statistics.patch) | stop telling telegram how long you look at each channel post, forwarded ones included. ghost mode's hidden read receipts stop it too | tele → privacy, off |
| [371](../patches/tdesktop/0371-feat-hide-sponsored-messages-also-hides-ads-in-news.patch) | hiding sponsored messages also hides the ads in news | with 23 |
| [372](../patches/tdesktop/0372-fix-people-and-channels-seen-in-comments-and-news-lo.patch) | people and channels you only meet in comments or news open their real profile, instead of "last seen a long time ago" or "1 subscriber" | always on |
| [373](../patches/tdesktop/0373-feat-customize-the-side-menu.patch) | the side menu joins the menu editor: reorder, hide, rename and re-icon its items, add any tele option as a switch, settings pages, telegram switches and your own buttons to a person, chat, message or link, and put badges with your own text and color on any item, telegram's "new" included | tele → menus |
| [374](../patches/tdesktop/0374-fix-deleting-one-photo-of-an-album-marks-only-that-p.patch) | deleting one photo of an album fades only that photo, or gives it a trash badge with the trash icon option. the whole album is marked only when every part of it is deleted | with 19 |
| [375](../patches/tdesktop/0375-feat-customize-the-tray-menu.patch) | the tray menu joins the menu editor: reorder, hide and rename its items, both states of show/hide and notifications included, add tele options and telegram switches with a checkmark, settings pages and your own buttons, with icons on windows | tele → menus |
| [376](../patches/tdesktop/0376-fix-docked-media-shows-the-size-of-trimmed-videos.patch) | docked media shows the estimated size of a trimmed video, marked with ~ | with 105 |
| [377](../patches/tdesktop/0377-fix-settings-that-need-a-restart-apply-on-the-first-.patch) | settings that need a restart, like tele's language or turning off widgets, take effect on the first restart instead of the second | always on |
| [378](../patches/tdesktop/0378-feat-round-window-corners-on-windows-10.patch) | rounded corners for the main window and its shadow on windows 10, in beta | tele → interface, off |
| [379](../patches/tdesktop/0379-fix-picking-a-custom-tray-icon-turns-off-the-monochr.patch) | picking your own tray icon turns off telegram's monochrome tray icon, which used to win over it | with 82 |
| [380](../patches/tdesktop/0380-fix-tele-settings-search-results-no-longer-overlap-l.patch) | long titles in tele's settings search, like in russian, no longer overlap their descriptions | with 40 |
| [381](../patches/tdesktop/0381-chore-say-that-selecting-several-chats-takes-alt-cli.patch) | select several chats says it takes over alt+click from chat previews | with 162 |
| [382](../patches/tdesktop/0382-feat-edit-the-caption-of-an-uploading-message-in-the.patch) | with media attached above the field, editing the caption of a message that is still uploading happens in the field instead of a box | with 105 |
| [383](../patches/tdesktop/0383-feat-ask-a-question-opens-the-tele-support-bot-tele-.patch) | ask a question opens the tele support bot @teleAppSupportBot, and telegram features becomes tele updates and opens @teleAppUpdates | always on |
| [384](../patches/tdesktop/0384-feat-accept-updates-from-gettele-desktop-too.patch) | updates also come from github.com/gettele/desktop, ready for this repository's move | with 6 |
| [385](../patches/tdesktop/0385-feat-scripting-follows-telegram-7.5.patch) | scripting catches up with telegram 7.5: rich messages go through the send hook, new draft fields stay behind the drafts grant, silent sending per chat survives scripts, checklists, video streams and widgets get their own media types, 230 menu icons with a fallback for unknown names, and script menu items show only in their own account's window | with 299 |
| [386](../patches/tdesktop/0386-fix-tighten-script-permissions-and-file-access.patch) | scripts ask for stronger grants: tiers follow what a grant can do and the consent box sorts by them, it warns when a script can read your data and send it out, file access can't reach tele's folders, other clients' data, shortcuts or network shares, money, passwords and login stay hidden from scripts, and install links must use https | with 299 |
| [387](../patches/tdesktop/0387-feat-scripts-can-provide-ai-read-money-and-use-topic.patch) | scripts can answer telegram's translate, summarize, rewrite and transcribe buttons without premium, read the money balance and incoming transfers, know the open topic, vote in polls, tick checklists, post video stories and open more settings pages | with 299 |
| [388](../patches/tdesktop/0388-feat-app-wide-scripts-version-checks-and-localized-s.patch) | app-wide scripts run once for the whole app and reach every account, tg.version and a minimum tele version, and script names and descriptions in several languages | with 299 |
| [389](../patches/tdesktop/0389-feat-zip-script-packages-and-hook-timing.patch) | scripts install and update from zip packages with their assets, and the scripts manager shows how much time each script spends in its hooks | with 299 |
| [390](../patches/tdesktop/0390-feat-streaming-fetch-and-abort-signals-for-scripts.patch) | scripts get streaming fetch with the web's Response, Headers, Blob and FormData, abort signals for calls, downloads, uploads, files and websockets, and fetch in workers | with 299 |
| [391](../patches/tdesktop/0391-feat-choose-the-avatar-shape.patch) | avatars can be circles, rounded squares or squares everywhere, story rings and the online dot included | tele → interface, circle, needs a restart |
| [392](../patches/tdesktop/0392-fix-ghost-reading-counts-read-messages-locally-and-t.patch) | with read receipts hidden, the unread counter drops as you scroll and the jump down button goes to the newest message | with 31 |
| [1015](../patches/Telegram/lib_ui/0013-feat-let-settings-buttons-override-their-text.patch) | the part of renaming side menu items that lives in the ui library | with 373 |
| [1016](../patches/Telegram/lib_ui/0014-fix-window-shadows-no-longer-stack-up-when-the-windo.patch) | window shadows on windows 10 no longer pile up into several outlines when a window gets a new native handle | always on |
| [1017](../patches/Telegram/lib_ui/0015-feat-let-windows-round-their-corners-on-windows-10.patch) | the part of rounded window corners that lives in the ui library | with 378 |
| [1018](../patches/Telegram/lib_base/0001-feat-let-the-app-write-pending-options-right-away.patch) | the part of applying restart settings on the first restart that lives in the base library | with 377 |

### [tele 31](https://github.com/gettele/desktop/releases/tag/v7.5.1-tele.31)

| # | what it does | where to toggle |
|---|---|---|
| [1014](../patches/Telegram/lib_ui/0012-feat-let-menus-detach-items-and-move-submenus.patch) | the part of the menu layout that lives in the ui library | with 168 |
| [362](../patches/tdesktop/0362-feat-turn-off-widgets-also-turns-off-bot-profile-pag.patch) | turn off widgets also turns off bots' html profile pages | with 327 |
| [363](../patches/tdesktop/0363-feat-choosing-silent-sending-per-chat-builds-on-tele.patch) | sending silently per chat builds on telegram's own silent default from chat settings, and a saved send silently by default moves there once | with 126 |
| [364](../patches/tdesktop/0364-feat-turn-off-news.patch) | turn off telegram's news feed of channel and recommended posts. channels already moved to news stay out of the chat list | tele → chats, off, needs a restart |
| [365](../patches/tdesktop/0365-feat-the-local-password-guards-gram-staking.patch) | the local password can guard staking grams | with 184 |
| [366](../patches/tdesktop/0366-feat-pick-the-app-icon-from-tele-s-icon-set.patch) | pick the app icon from tele's own set: 22 designs, round or squircle, with or without liquid glass, and a different one for the dark theme | with 82 |
| [367](../patches/tdesktop/0367-feat-the-local-password-guards-sending-grams.patch) | the local password can guard sending grams from the wallet | with 184 |

### [tele 30](https://github.com/gettele/desktop/releases/tag/v7.4.6-tele.30)

| # | what it does | where to toggle |
|---|---|---|
| [1011](../patches/Telegram/lib_ui/0009-fix-links-keep-their-hover-between-their-lines.patch) | a link or monospace text that wraps onto the next line keeps its hover in the gap between the two lines | always on |
| [354](../patches/tdesktop/0354-feat-cycle-code-formatting-with-ctrl-shift-m.patch) | ctrl+shift+m on whole lines cycles through monospace, code block and plain text. inside a line it still switches monospace on and off | tele → messages → composer, off |
| [1012](../patches/Telegram/lib_ui/0010-feat-let-ctrl-shift-m-cycle-code-formatting.patch) | the part of code formatting cycling that lives in the ui library | with 354 |
| [355](../patches/tdesktop/0355-feat-merge-consecutive-messages.patch) | a text message sent soon after your last one is added to it by editing, after a blank line, a new line, a space or your own separator. only in private chats and groups, while your message is still the last one, plain text and editable; send as new message in the send menu skips it. the added parts don't notify | tele → messages → composer, off |
| [356](../patches/tdesktop/0356-feat-export-a-whole-forum-with-a-folder-per-topic.patch) | export chat history works in forum groups and exports every topic at once, each into its own folder, plus the history from before the group had topics | always on |
| [357](../patches/tdesktop/0357-feat-limit-the-total-media-size-of-an-export.patch) | the export box can cap the total size of downloaded media, and files past the cap are listed as not downloaded. exported stories can follow the media type and size settings too | always on |
| [358](../patches/tdesktop/0358-feat-bring-back-the-classic-open-sans.patch) | use the open sans version telegram desktop had before 7.4.6, with its letter shapes and the sizes fonts picked in chat settings got from it | tele → debug, off, needs a restart |
| [1013](../patches/Telegram/lib_ui/0011-feat-let-the-app-swap-the-bundled-open-sans.patch) | the part of classic open sans that lives in the ui library | with 358 |
| [359](../patches/tdesktop/0359-feat-calcmula-reuses-the-answer-you-reply-to.patch) | a calcmula message that replies to @calcmulabot puts its answer in front of what you typed or in place of `#` or `?`, like the bot does, so `= in $` converts the answer. a quote from any message is used the same way, and the preview while typing shows the same result | with 43 |
| [360](../patches/tdesktop/0360-fix-deleting-the-message-you-edit-closes-the-edit-ba.patch) | deleting the message you are editing closes the editing bar, also when the deleted message stays in the chat | with 19 |
| [361](../patches/tdesktop/0361-fix-reply-headers-say-via-before-the-bot.patch) | reply headers of messages sent through an inline bot say via before the bot's username | always on |

### [tele 29](https://github.com/gettele/desktop/releases/tag/v7.4.6-tele.29)

| # | what it does | where to toggle |
|---|---|---|
| [344](../patches/tdesktop/0344-feat-show-matching-blockquotes-as-reply-quotes.patch) | move a leading blockquote into the reply header when it uniquely matches the original rich message, including formatted selections and mixed blocks. expand rich quotes in place and jump back to the source; sent messages and native quotes stay unchanged | tele → messages, off |
| [345](../patches/tdesktop/0345-fix-stalled-media-downloads-fall-back-to-the-regular.patch) | media downloads that keep timing out on a data center's media endpoint switch to its regular connection | always on |
| [346](../patches/tdesktop/0346-feat-ship-the-widget-helper-with-updates.patch) | the updater installs telegram's widget helper next to tele, and a build missing its helper fetches it once, so bot widgets keep working | always on |
| [347](../patches/tdesktop/0347-fix-replying-to-the-next-message-no-longer-steps-pas.patch) | ctrl+down on the newest message of a topic, thread or saved chat cancels the reply instead of stepping past the end of the list | always on |
| [348](../patches/tdesktop/0348-feat-hide-bot-previews.patch) | hide the screenshots and videos bots show on their profile | tele → privacy, off |
| [349](../patches/tdesktop/0349-fix-folder-emoji-icons-render-sharp.patch) | emoji folder icons render at their own size instead of a blurry scaled-down frame. emoji folder icons keep their size when folder tabs of different sizes are open, like the side bar and the tabs in the forward box | always on |
| [350](../patches/tdesktop/0350-feat-plain-search-calendar.patch) | the chat search calendar without photo and video thumbnails on its days, like before telegram desktop 7.4.6 | tele → chats, off |
| [351](../patches/tdesktop/0351-feat-hide-gift-offers.patch) | hide incoming offers to buy your gifts in chats and the chat list, without notifications | tele → profiles and ids, off |
| [352](../patches/tdesktop/0352-feat-turn-off-money-also-covers-on-chain-gift-offers.patch) | turn off money also hides incoming gift offers, the review and withdraw buttons on offer cards, the grams filter of the gift market and buying stars-listed gifts with grams | with 285 |
| [353](../patches/tdesktop/0353-feat-notify-about-incoming-money-transfers.patch) | incoming money transfers can show up on tele's notifications page and as a +N pill next to Money in the main menu until you open it. tele checks when telegram reports a new balance and every 10 minutes while Money is closed | tele → chats, off |

### [tele 28](https://github.com/gettele/desktop/releases/tag/v7.4.4-tele.28)

| # | what it does | where to toggle |
|---|---|---|
| [337](../patches/tdesktop/0337-feat-restore-the-classic-update-button-optionally.patch) | restore the update button's full gradient background in dark themes, with white text and icon. switches live, the update button in tele → updates shows it; light themes and update behaviour stay unchanged | tele → updates, off |
| [338](../patches/tdesktop/0338-feat-delete-and-drag-select-several-gifts.patch) | gift selection can permanently delete eligible gifts after two confirmations, without receiving stars. delete is unavailable if any selected gift is ineligible. drag a contiguous range to select or deselect, with edge scrolling and ordinary clicks unchanged | with 182 |
| [339](../patches/tdesktop/0339-fix-discard-old-tempo-audio-when-changing-speed.patch) | changing playback speed no longer reuses a waiting audio buffer at the old tempo, preventing duplicated or wrong-speed sound | always on |
| [340](../patches/tdesktop/0340-fix-stop-marking-money-as-new.patch) | money is no longer marked as new in the main menu | always on |
| [341](../patches/tdesktop/0341-feat-strip-invisible-links-when-copying.patch) | remove hyperlinks carried only by spaces or invisible characters when copying messages or selections, including formatted and rich-message copies. ordinary spacing, visible links, emoji and the original message stay unchanged | tele → messages → links, off |
| [1010](../patches/Telegram/lib_ui/0008-feat-filter-hidden-text-links-on-copy.patch) | the native text exporters omit invisible link targets from both plain text and clipboard formatting | with 341 |
| [342](../patches/tdesktop/0342-fix-keep-emoji-in-message-ranks.patch) | custom ranks beside sender names in message bubbles keep their emoji, including emoji-only ranks. ranks in the Members list render emoji using the same emoji set as message bubbles instead of relying on the system font. show member ranks as soon as the Members list opens, without waiting for a scroll | always on |
| [343](../patches/tdesktop/0343-fix-show-sender-avatars-beside-forum-topic-tabs.patch) | incoming messages in forum groups keep their sender avatars when the topic tabs are on the left | always on |

### [tele 27](https://github.com/gettele/desktop/releases/tag/v7.4.4-tele.27)

Telegram Desktop 7.4.4 brings widget and wallet hardening; no new tele features.

| # | what it does | where to toggle |
|---|---|---|
| [336](../patches/tdesktop/0336-chore-refresh-bundled-release-history.patch) | the bundled release history includes tele 27 | always on |

### [tele 26](https://github.com/gettele/desktop/releases/tag/v7.4.3-tele.26)

| # | what it does | where to toggle |
|---|---|---|
| [1009](../patches/Telegram/ThirdParty/widget-sandbox/packages/ios/Sources/CQuickJS/quickjs/0001-fix-bound-eval-closure-scope-indexes.patch) | an extra bounds check rejects invalid scope indexes during direct eval instead of reading beyond the engine's variable table | always on |

### [tele 25](https://github.com/gettele/desktop/releases/tag/v7.4.0-tele.25)

| # | what it does | where to toggle |
|---|---|---|
| [328](../patches/tdesktop/0328-feat-turn-off-text-sending-animation.patch) | turn off the text sending animation immediately, without changing media animations or the order messages are sent in | tele → sending, off |
| [329](../patches/tdesktop/0329-feat-pad-extreme-image-shapes-for-photo-sending.patch) | narrow and wide images get just enough black padding to send as photos, without stretching or cropping. the preview shows the padding; the original file stays untouched and sending as a file stays unpadded | tele → sending, off |
| [330](../patches/tdesktop/0330-feat-add-optional-composer-editing-helpers.patch) | three independent composer helpers: wrap selected text in quotes, brackets, bold markers or backticks; auto-close brackets and end-of-line triple-backtick blocks; keep indentation on newlines. doubled angle brackets produce matching «guillemets». untouched automatic pairs delete together, each operation undoes in one step, and sending shortcuts stay unchanged. works in chats, topics, replies and captions. auto-completed code blocks render as live markdown immediately. bracket auto-closing leaves typed emoticons such as `:(`, `=(` and `:-((` unchanged | tele → messages, off |
| [331](../patches/tdesktop/0331-feat-separate-music-video-voice-and-round-video-volu.patch) | music, videos, voice messages and round videos have separate saved volumes and mute levels. interface → playback → volumes has four sliders; the player, viewer, picture-in-picture and system controls change only their current media's volume | tele → interface |
| [332](../patches/tdesktop/0332-fix-put-off-first-in-the-auto-delete-picker.patch) | the per-chat auto-delete picker starts with off, selected when auto-delete is disabled, instead of a separate disable button | always on |
| [333](../patches/tdesktop/0333-feat-stop-selected-bots-without-deleting-their-chats.patch) | stop selected bots without deleting their chats, with a confirmation showing how many. people, groups and already stopped bots are skipped; narrow chat columns keep the action in an overflow menu | with 162 |
| [334](../patches/tdesktop/0334-fix-keep-pending-sends-stable-on-confirmation.patch) | pending messages keep their place as more messages are sent and confirmed, including in topics, replies, Saved Messages and channel DMs. genuinely late sends still follow Telegram's server order, with text sending animations on or off | always on |
| [335](../patches/tdesktop/0335-feat-indent-selected-composer-lines.patch) | Tab indents selected lines and Shift+Tab removes one level, using 2 spaces, 4 spaces or tabs. formatting, custom emoji and selection direction stay intact, and each operation undoes in one step. ordinary Tab completion and focus navigation stay unchanged; works in chats, topics, replies and captions | tele → messages, off |

### [tele 24](https://github.com/gettele/desktop/releases/tag/v7.4.0-tele.24)

| # | what it does | where to toggle |
|---|---|---|
| [326](../patches/tdesktop/0326-feat-translate-tele-into-russian-and-ukrainian.patch) | tele's own settings, menus, boxes and messages come in russian and ukrainian. by default they follow telegram's language, or pick one for tele alone with the translate button in the header of tele's settings; anything not translated yet stays english | always on |
| [327](../patches/tdesktop/0327-feat-turn-off-bot-widgets.patch) | turn off bot widgets: after restarting, they show a static notice and keep their captions, without running scripts or making widget requests. turn off widgets also hides widget results in inline bot lists | tele → chats, off, needs a restart |
| [1008](../patches/Telegram/lib_rpl/0001-fix-topic-tabs-no-longer-crash-after-you-move-them.patch) | topic and direct message tabs no longer crash after you move them to the top, bottom or side and then scroll them. the cause was in the library that passes events around, so anything else that lost updates the same way is fixed too | always on |

### [tele 23](https://github.com/gettele/desktop/releases/tag/v7.3.3-tele.23)

| # | what it does | where to toggle |
|---|---|---|
| [316](../patches/tdesktop/0316-fix-deleted-chats-with-people-and-bots-stay-writable.patch) | kept chats with people and bots stay writable: the message box, unblock and restart bot work as usual, and the first new message turns the chat back into a normal one. kept groups and channels stay read-only | with 280 |
| [317](../patches/tdesktop/0317-feat-show-the-last-activity-next-to-a-hidden-last-se.patch) | for people whose last seen is hidden, the chat header and profile show when tele last saw them write, type, read your messages or react: last seen recently (14:32). remembered across restarts. opening read info also remembers the DM and group read timestamps Telegram exposes. cached results count too, older receipts never replace newer activity, and no background lookups are added | tele → profiles and ids, off |
| [318](../patches/tdesktop/0318-feat-update-buttons-open-tele-s-updates.patch) | telegram's update buttons (unsupported messages, rich pages, stories, login) open tele's updates and check for a new version instead of telegram's download site. builds that can't update themselves open gettele.app, and so does the link in older unsupported messages | always on |
| [319](../patches/tdesktop/0319-fix-quote-rich-messages-chooses-tele-s-or-telegram-s.patch) | with quote rich messages on, quoting part of a rich message from its menu or by swiping to reply puts it into your message as a blockquote, as before. turn it off to get telegram's own rich reply quotes, new in telegram desktop 7.3.2 | with 196 |
| [320](../patches/tdesktop/0320-feat-show-typing-in-the-chat-list-with-a-hidden-last.patch) | chat list rows show typing, recording and choosing a sticker for people whose last seen is hidden, which telegram only shows in the open chat. bots stay as they are | tele → profiles and ids, off |
| [321](../patches/tdesktop/0321-fix-deleted-messages-only-lists-messages-deleted-one.patch) | messages kept because you left or deleted the whole chat no longer count as deleted messages: while the chat is kept they have no trash icon or fade, and the chat's deleted messages page and its count only list messages deleted one by one. when a deleted chat with a person or bot comes back, its old messages get the mark but stay off the page | with 280 |
| [322](../patches/tdesktop/0322-feat-bigger-video-messages-while-playing.patch) | video messages grow to 400 px while they play or are paused, as far as the chat's width allows, and shrink back when they stop | tele → messages, off |
| [323](../patches/tdesktop/0323-feat-seek-anywhere-on-video-messages.patch) | drag anywhere on a video message except its middle to seek, not only along its edge | tele → messages, off |
| [324](../patches/tdesktop/0324-fix-file-pickers-on-macos-no-longer-crash-when-their.patch) | on macos, tele no longer crashes when the window a file picker was opened from closes while the picker is open | always on |
| [325](../patches/tdesktop/0325-fix-picking-files-on-macos-no-longer-freezes-tele.patch) | on macos, picking files to send or open and choosing folders opens a sheet on the window, so tele keeps running until you close it instead of freezing | always on |

### [tele 22](https://github.com/gettele/desktop/releases/tag/v7.3.1-tele.22)

| # | what it does | where to toggle |
|---|---|---|
| [311](../patches/tdesktop/0311-fix-gifts-in-money-look-like-gift-cards-instead-of-a.patch) | telegram gifts in money are drawn sharp at their real size, with the full backdrop pattern around the model. the model plays in the transaction and collectible windows | always on |
| [312](../patches/tdesktop/0312-feat-close-the-media-viewer-with-mouse-back.patch) | the mouse back button (mouse 4) closes the media viewer: photos, videos, the windowed viewer and stories | tele → interface, off |
| [313](../patches/tdesktop/0313-feat-show-skipped-messages-in-shots.patch) | a shot of messages that aren't next to each other can show how many were skipped between them, as a "2 messages skipped" badge | with 85 |
| [314](../patches/tdesktop/0314-feat-restrict-members-from-message-menus-and-find-th.patch) | group admins can restrict someone from their message or userpic menu without deleting the message, and the add exception, add admin and remove user pickers find people tele already knows by their numeric id, members or not | tele → menus, on |
| [315](../patches/tdesktop/0315-feat-open-json-code-text-and-csv-files-in-tele.patch) | json, code, text, log and csv files up to 1 mb open in tele's markdown viewer instead of another app: json is pretty-printed, code is highlighted, csv and tsv show as tables. long files come in parts of about 2,000 lines with continuing line numbers. html files keep opening in the browser | tele → chats, on |

### [tele 21](https://github.com/gettele/desktop/releases/tag/v7.3.1-tele.21)

| # | what it does | where to toggle |
|---|---|---|
| [300](../patches/tdesktop/0300-feat-fill-the-whole-profile-with-the-blurred-photo-s.patch) | with the blurred photo background on, the whole profile takes the colour of the photo's lower edge, not only its header, with the text kept readable | with 296 |
| [301](../patches/tdesktop/0301-feat-scroll-to-zoom-in-the-media-viewer.patch) | scroll to zoom in the media viewer. hold ctrl or cmd while scrolling to switch photos | tele → interface, off |
| [302](../patches/tdesktop/0302-feat-smoother-wheel-glides-in-chats.patch) | wheel glides step at your monitor's refresh rate, chats move a cached image while they glide, animated stickers, emoji and gifs pause until the glide ends, and the chat list only repaints rows that changed. tele → debug → log scroll frame rate writes each glide's timings to log.txt | with 272 |
| [303](../patches/tdesktop/0303-fix-quote-the-fee-of-a-wallet-key-update-again.patch) | updating a wallet's key in money no longer fails with "the update could not be completed" | always on |
| [304](../patches/tdesktop/0304-build-take-wallet-engine-from-gettele-money-for-priv.patch) | tele builds money's wallet engine from gettele/money, a copy of telegram's engine that can import private keys | with 305 |
| [305](../patches/tdesktop/0305-feat-import-wallets-from-private-keys.patch) | import a wallet into money from its private key, not only from secret words. such a wallet is never backed up to telegram, and you can switch it to 12 secret words later | tele → debug, off |
| [306](../patches/tdesktop/0306-feat-copy-secret-words-without-waiting.patch) | every list of secret words in money gets a copy words link, and showing them no longer ends with the "sure done?" check | tele → debug, on |
| [307](../patches/tdesktop/0307-feat-hide-the-other-balances-above-the-money-card.patch) | hide the "you also have …" rows above the money card | tele → chats, off |
| [308](../patches/tdesktop/0308-fix-confirm-stickers-sent-from-sticker-set-boxes.patch) | stickers sent from a sticker set's box also wait for a second click | with 128 |
| [309](../patches/tdesktop/0309-feat-recover-deleted-channel-posts-from-forwards.patch) | open a deleted channel post from a forward of it and tele shows it again: it rebuilds the post from the forward in its place in the channel, marked like other kept deleted messages, and the time's tooltip says which forward it came from | with 19 |
| [310](../patches/tdesktop/0310-feat-filter-stickers-and-emoji-by-format.patch) | filter your sticker and emoji sets by format (static, animated, video or mixed), sort them, and archive or remove every shown set at once. the panel's search filters by format too, and custom emoji sets get their own list under stickers you have | tele → chats, off |
| [1007](../patches/Telegram/lib_ui/0007-feat-glide-at-the-screen-refresh-rate.patch) | the part of smoother glides that lives in the ui library: a glide ticks at the monitor's refresh rate while other animations keep their pace | with 272 |

### [tele 20](https://github.com/gettele/desktop/releases/tag/v7.3.1-tele.20)

| # | what it does | where to toggle |
|---|---|---|
| [282](../patches/tdesktop/0282-feat-update-the-secret-phrase-of-wallets-without-a-b.patch) | a wallet without a backup gets an update secret phrase button in keys & backup: you write down new words, the old ones stop working and the network takes a small fee | tele → debug, off |
| [283](../patches/tdesktop/0283-feat-copy-links-to-wallet-transactions.patch) | right-click a transaction in the money window to copy its link or open it in the explorer. transaction and address links open on tonscan.org | always on |
| [284](../patches/tdesktop/0284-feat-send-while-an-old-wallet-stays-on-this-device.patch) | keep using your wallet while the keys of a wallet you used before stay on this device, instead of having to remove them first. only when this device also holds your current wallet's key | tele → debug, off |
| [285](../patches/tdesktop/0285-feat-turn-off-money.patch) | turn off money, telegram's wallet: it's gone from the app, including profile balances, ton connect requests can't be opened, money transfers in chats show as plain service messages, and money links only say it's off | tele → chats, off, needs a restart |
| [286](../patches/tdesktop/0286-feat-say-that-the-money-passcode-is-tele-s-passcode.patch) | the money passcode option says it's tele's local passcode, which only locks tele at startup when lock app is on | always on |
| [287](../patches/tdesktop/0287-feat-dim-every-other-address-group-like-ios.patch) | wallet addresses show as lines of four groups with every other group dimmed, like on ios, so they're easier to check | always on |
| [288](../patches/tdesktop/0288-fix-clicking-another-collage-item-switches-the-open-.patch) | clicking another photo or video of an album while the media viewer shows one of them switches the viewer to it | always on |
| [289](../patches/tdesktop/0289-fix-double-click-selects-words-in-service-messages-a.patch) | double-click selects a word in service messages, and the comment of a money transfer can be selected in its details | always on |
| [290](../patches/tdesktop/0290-fix-closing-the-rich-editor-keeps-drafts-on-this-dev.patch) | closing the rich message editor saves its draft on this device and closes, when drafts stay on this device and in secret chats, instead of trying the cloud | with 92 |
| [291](../patches/tdesktop/0291-fix-dismissing-the-draft-save-box-no-longer-blocks-c.patch) | dismissing the box that saves the draft when you close the rich message editor no longer stops the editor from closing afterwards | always on |
| [292](../patches/tdesktop/0292-feat-copy-the-text-of-service-messages.patch) | right-click a service message, like a join, a pin or a gift, to copy its text | always on |
| [293](../patches/tdesktop/0293-feat-copy-and-open-transaction-links-from-money-tran.patch) | right-click a money transfer message in a chat to copy its transaction link or open it in the explorer | always on |
| [294](../patches/tdesktop/0294-feat-resize-the-money-window.patch) | the money window can be resized, its content stays in a column in the middle | always on |
| [295](../patches/tdesktop/0295-feat-open-the-mtproto-inspector-and-console-as-panel.patch) | the mtproto inspector and console open as tele panels, like the money window, that can be resized and keep the keyboard focus in their page | with 86 |
| [296](../patches/tdesktop/0296-feat-use-the-blurred-profile-photo-as-the-profile-ba.patch) | profiles use a blurred, darkened copy of the profile photo as the background of their header, instead of the profile colour or gift backdrop | tele → profiles and ids, off |
| [297](../patches/tdesktop/0297-feat-compact-icon-only-folders.patch) | folders shown as icons only get smaller icons and buttons, in the side bar and in the tabs above the chat list. compact folders show emoji folder icons at the compact size, in the side bar and in the tabs | tele → interface, off |
| [298](../patches/tdesktop/0298-feat-remove-all-your-messages-from-a-chat.patch) | remove my messages in the chat menu deletes all your messages in a chat, group or topic for everyone, newest first, after saying how many. the same item stops it | tele → menus, off |
| [1005](../patches/Telegram/lib_ui/0005-fix-the-maximize-button-follows-the-real-window-stat.patch) | the maximize button of a window shows and does the right thing after resizing or moving the window drops its maximized or full screen state | always on |
| [299](../patches/tdesktop/0299-feat-scripting-prototype.patch) | tele runs scripts: typescript or javascript files in a scripts folder that can call any telegram method, watch every update and change requests on their way. each script is off until you turn it on, and tele asks you, in plain words, before it gets any grant. everything a script can do is in the [scripting reference](scripting.md). tele writes typings for every telegram method and type next to your scripts, so editors complete and check them, and a script only gets the grants it declares. scripts can keep their own data on this device and look up the chats and users tele already knows. the mtproto console gets a scripts tab with your scripts and their logs, and an editor that runs code against your account right away. results in the console's script editor unfold like in a browser's devtools, and the editor and its output sit side by side. scripts declare grants like inugram plugins and can hold a request or an update while they decide what to do with it. no script can log in or out, touch your sessions or password, or read login codes. scripts get simple ways to read chats and history, send, edit, delete, forward and react to messages, and to hear about new, edited and deleted ones. scripts can download and upload files, check or rewrite your messages before they go out, and ask you things in tele's own boxes. scripts can add items to the message, chat and profile menus and get a settings page of their own. scripts can add /commands, which show up among the suggestions when you type a slash. scripts can show messages that exist only on this device and never reach telegram. scripts can change how users and chats look on this device: name, color, emoji status, premium star and verification marks. scripts have no limit on menu items, commands, boxes and toasts, and can watch every request with one grant. scripts can put badges and highlights on messages, read messages tele has already loaded, and see the messages you send yourself. scripts can open chats and profiles, read and change the text you're typing, add keyboard shortcuts, and check links and notifications before tele opens or shows them. scripts can add buttons to the chat header and next to the message field, rows to profiles, text fields to their settings pages and buttons to their toasts, and open or save files when you pick them. scripts can post to the notification centre, which gets a scripts tab and a switch for them in its settings. scripts can put badges next to names, add a line under messages, and change a chat's label, preview and badge in the chat list or hide it there. tele → scripts β opens a scripts manager: search, filters, and a page per script with its switch, settings, grants, storage and log. scripts can also read tele's local data and settings, talk to each other, react to the connection and to sleep, and send big files. scripts can recolor the theme, set the window title and badge, control the music player and calls, switch accounts, add items to the main and tray menus, settings sections and quick buttons next to messages, and, if you allow it, run programs. scripts can read and change anything in tele's windows, like adding rows to the gift box, and check inline bot results before they're sent. scripts need a display grant, which tele asks you about, before they change how messages, people and chats look or show messages that were never sent, so a script can't quietly make a message say something it doesn't. scripts get the web platform (urls, abort signals, structured clone, intl, websockets, workers, full webcrypto, compression and images), a file area of their own, sounds, webview panels, npm packages, stories, gifts and stars, tele's own data, video chats, the media viewer, banners, selection, compose state, search providers, sticker and gif panels, mini apps, inline answers and buttons under messages. scripts installed from a link check for updates, gettele.app has a catalog of scripts, and new scripts show up in the scripts manager without a restart. scripts can give their menu items, drawer items and settings entries an icon: one of tele's own, an emoji, a custom emoji, an svg or an image, see [scripting](scripting.md) | tele → scripts β, off |
| [1006](../patches/Telegram/lib_ui/0006-feat-let-scripts-swap-label-texts-and-find-full-widt.patch) | text a script changed in tele's windows comes back exactly as it was, formatting and custom emoji included, when the script stops, and rows a script adds to info tables stay above their last full-width line | with 299 |

### [tele 19](https://github.com/gettele/desktop/releases/tag/v7.3.0-tele.19)

| # | what it does | where to toggle |
|---|---|---|
| [273](../patches/tdesktop/0273-feat-badges-on-forwarded-and-reply-headers.patch) | with badges next to sender names on, forwarded from headers and the names above replies show the custom verification icon and the checkmark too | with 12 |
| [274](../patches/tdesktop/0274-feat-select-table-cells-as-a-range.patch) | drag from one table cell to another to select whole cells as a rectangle, like in a spreadsheet. copying them pastes into excel or sheets as a grid | always on |
| [275](../patches/tdesktop/0275-feat-turn-on-the-wallet-before-telegram-does.patch) | the wallet from telegram desktop 7.3 can be turned on before telegram enables it for your account. the server may still refuse it | tele → debug, off, needs a restart |
| [276](../patches/tdesktop/0276-feat-hide-birthday-banners-and-effects.patch) | no birthday banners above the chat list, no confetti in profiles, no cake in the birthday row and no extra gift button in the message field on birthdays | tele → chats, off |
| [277](../patches/tdesktop/0277-feat-mention-several-people-in-a-row.patch) | right-click or tab in the @ list adds the person and opens the list again for the next one, and ctrl+click mentions by name instead of @username | tele → sending, off |
| [278](../patches/tdesktop/0278-feat-filter-chat-search-by-message-type.patch) | search a chat by message type: photos, videos, files, music, voice messages, round videos, gifs or links. without text it lists every message of that type. it works for one person's messages too: tele asks the server both ways and filters the rest itself | tele → chats, off |
| [279](../patches/tdesktop/0279-feat-peek-at-a-hidden-last-seen.patch) | peek at a last seen your own privacy hides: tele briefly shares yours with that person, reads theirs and puts your settings back, even after a crash | tele → profiles and ids, off |
| [280](../patches/tdesktop/0280-feat-keep-deleted-chats-and-topics.patch) | chats and topics that get deleted, or that you leave or get removed from, stay in the list with their loaded messages until you delete them again | with 19 |
| [281](../patches/tdesktop/0281-feat-secret-chats-prototype.patch) | a secret chats prototype, ported from [freshGram](https://github.com/Snowy-Fluffy/freshGram): start and accept secret chats with text, replies, typing and read marks, and compare encryption keys. needs a local passcode. secret chats send and receive photos, videos, files, music, voice and round messages, gifs and stickers up to 100 mb, and show locations and contacts they receive. set a self-destruct timer in a secret chat from the button in the message field or the chat menu: messages disappear for both of you after they're read. timed photos and videos open while you hold them, and screenshots are announced. a partner's new name shows in the chat when it changes | tele → debug, off, needs a restart |

### [tele 18](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.18)

| # | what it does | where to toggle |
|---|---|---|
| [247](../patches/tdesktop/0247-fix-unbreakable-characters-no-longer-push-message-te.patch) | a long run of characters that can't wrap, like hangul fillers, no longer pushes the message text or its selection past the bubble | always on |
| [248](../patches/tdesktop/0248-fix-the-failed-send-badge-is-clock-sized-and-no-long.patch) | the red mark on a message that failed to send is the size of the sending clock and no longer covers the time, in the chat list and in the bubble | always on |
| [249](../patches/tdesktop/0249-fix-messages-with-relative-dates-no-longer-freeze-te.patch) | a message with a countdown or relative date, like "resets in 5 minutes", no longer makes tele freeze after a while | always on |
| [250](../patches/tdesktop/0250-fix-copy-peer-ids-as-plain-digits.patch) | copying a peer id from its profile row gives plain digits, even when the row shows them with spaces | with 14 |
| [251](../patches/tdesktop/0251-feat-send-quick-replies-by-their-exact-name.patch) | a message that is exactly /name sends your quick reply with that name instead of the text, and that quick reply is the first suggestion | tele → chats, off |
| [252](../patches/tdesktop/0252-feat-copy-file-paths-from-the-message-menu.patch) | copy the full path of a downloaded file from its message menu | tele → menus, off |
| [253](../patches/tdesktop/0253-feat-leave-kept-deleted-messages-out-of-the-chat-lis.patch) | kept deleted messages can stay out of the chat list and unread counts: the chat shows its last message that wasn't deleted, and their unread marks, mentions and notifications go away | with 19 |
| [254](../patches/tdesktop/0254-fix-a-line-under-every-open-group-of-tele-settings.patch) | an open group of tele settings ends with a thin line, so you can see where its settings end | with 40 |
| [255](../patches/tdesktop/0255-feat-lowercase-the-default-title-bar-label.patch) | the title bar label is `tele #N` by default instead of `TELE #N` | with 10 |
| [256](../patches/tdesktop/0256-feat-forward-messages-one-by-one.patch) | forwarded messages go out one at a time instead of as one batch. albums stay together, and forwarding many at once can hit rate limits | tele → sending, off |
| [257](../patches/tdesktop/0257-feat-record-voice-in-higher-quality.patch) | voice messages can be recorded at 128 kbps instead of 32, for clearer sound and 4 times bigger files | tele → sending, off |
| [258](../patches/tdesktop/0258-feat-compress-photos-less.patch) | photos are compressed at jpeg quality 94 instead of 87 | tele → sending, off |
| [259](../patches/tdesktop/0259-feat-thinner-brush-in-the-photo-editor.patch) | the photo editor's brush goes down to 1 px instead of 3.4 px | tele → sending, off |
| [260](../patches/tdesktop/0260-feat-bigger-faster-chat-export.patch) | chat export puts 10000 messages in each html file instead of 1000 and downloads files in 1 MB parts instead of 128 KB | tele → backup, off |
| [261](../patches/tdesktop/0261-feat-smaller-minimum-window-size.patch) | the window can be made as small as 256x256 instead of 380x480 | tele → interface, off |
| [262](../patches/tdesktop/0262-feat-show-when-media-was-uploaded-in-the-media-viewe.patch) | the media viewer shows when a photo or file was uploaded, when that differs from the message date, like in forwards | tele → profiles and ids, off |
| [263](../patches/tdesktop/0263-feat-copy-the-owner-id-of-sticker-sets.patch) | copy the id of the account that made a sticker or emoji set from the set's menu | tele → profiles and ids, off |
| [264](../patches/tdesktop/0264-feat-hide-bubble-tails.patch) | message bubbles can lose their tails: the corner that pointed at the sender is rounded like the others | tele → messages, off |
| [265](../patches/tdesktop/0265-feat-show-online-members-in-big-groups.patch) | big groups show how many members are online in the chat header and profile, like small groups do | tele → chats, off |
| [266](../patches/tdesktop/0266-feat-select-more-than-100-messages.patch) | select up to 10000 messages instead of 100; deleting and forwarding them goes out in parts of 100 | tele → chats, off |
| [267](../patches/tdesktop/0267-feat-no-outline-on-large-emoji.patch) | messages with a single emoji lose the white outline around it | tele → messages, off |
| [268](../patches/tdesktop/0268-feat-add-tele-to-the-start-menu.patch) | tele adds itself to the start menu as "tele" on every launch, so windows search finds it, and stops overwriting the "Telegram" shortcut there (windows) | always on |
| [269](../patches/tdesktop/0269-feat-classic-text-padding-in-bubbles.patch) | bubbles without tails can use the text padding of older telegram desktop: 13 px on the sides and 7 on top | with 264 |
| [270](../patches/tdesktop/0270-feat-fix-fonts-picked-in-chat-settings.patch) | a font picked in chat settings that comes out shifted or cut off, like google sans, can be measured by its real letters and drawn through directwrite, which reads the line heights such fonts mean (windows) | tele → debug, off, needs a restart |
| [271](../patches/tdesktop/0271-fix-sharp-boost-icons-and-button-emoji-in-scaled-sho.patch) | shots scaled up keep boost icons and custom emoji in bot buttons sharp | with 103 |
| [272](../patches/tdesktop/0272-feat-smooth-wheel-scrolling.patch) | each mouse wheel step glides instead of jumping in chats, the chat list, sections, boxes and settings, like profiles already do. touchpads are unchanged | tele → interface, off |
| [1001](../patches/Telegram/lib_ui/0001-fix-unbreakable-characters-no-longer-scroll-text-fie.patch) | a text field with a long run of characters that can't wrap no longer scrolls sideways and hides everything else | always on |
| [1002](../patches/Telegram/lib_ui/0002-feat-let-picked-fonts-use-their-real-metrics-on-wind.patch) | the part of the picked font fix that lives in the ui library | with 270 |
| [1003](../patches/Telegram/lib_ui/0003-fix-icon-emoji-stay-sharp-in-renders-at-a-higher-rat.patch) | icons drawn inside text, like the boost mark next to names, stay sharp in shots scaled up | with 103 |
| [1004](../patches/Telegram/lib_ui/0004-feat-ease-mouse-wheel-steps-in-scroll-areas.patch) | the part of smooth wheel scrolling that lives in the ui library's scroll areas | with 272 |

### [tele 17](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.17)

| # | what it does | where to toggle |
|---|---|---|

### [tele 16](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.16)

| # | what it does | where to toggle |
|---|---|---|
| [205](../patches/tdesktop/0205-feat-show-usernames-for-invisible-names.patch) | people whose name is empty or invisible show their @username instead, or a phrase you choose when they have none | tele → profiles and ids, off |
| [206](../patches/tdesktop/0206-feat-show-hidden-characters.patch) | names, bios and other profile texts made only of invisible characters show those characters, so you can see something is there | tele → profiles and ids, off |
| [207](../patches/tdesktop/0207-feat-multiple-quotes-in-one-reply.patch) | quote several parts of a message in one reply: quoting again while replying with a quote adds the new part | tele → messages, on |
| [208](../patches/tdesktop/0208-feat-quote-voice-message-transcriptions.patch) | select part of a voice message's transcription and quote it in a reply | always on |
| [209](../patches/tdesktop/0209-fix-rate-limit-notices-for-slowmode-and-download-thr.patch) | slowmode and download throttling count as rate limits too, and rate limits can be logged in the notification centre | tele → notifications, on |
| [210](../patches/tdesktop/0210-fix-gift-batches-survive-flood-waits-and-bad-items.patch) | bulk gift actions wait out telegram's limits and skip gifts that can't be done yet instead of stopping, then say what was skipped and why | with 187 |
| [211](../patches/tdesktop/0211-fix-say-why-a-download-couldn-t-be-saved.patch) | when a download can't be saved, tele says why, and a chat's download folder can be reset when it's gone | always on |
| [212](../patches/tdesktop/0212-fix-retry-failed-upload-parts.patch) | a failed piece of an upload is retried instead of failing the whole file | always on |
| [213](../patches/tdesktop/0213-fix-teleoffline-keeps-features-that-only-use-telegra.patch) | with -teleoffline, features that only talk to telegram (gif and video conversion, link previews, shots) keep working | always on |
| [214](../patches/tdesktop/0214-feat-local-password-for-bot-payments-and-paid-messag.patch) | the local password can also be asked before bot payments, paid messages and suggested posts | with 184 |
| [215](../patches/tdesktop/0215-fix-confirm-more-irreversible-methods-in-the-mtproto.patch) | the mtproto console asks before more methods that can't be undone | with 192 |
| [216](../patches/tdesktop/0216-fix-deletions-that-fail-on-the-server-come-back.patch) | messages whose deletion fails on the server come back with a note instead of silently disappearing | always on |
| [217](../patches/tdesktop/0217-feat-retry-failed-messages.patch) | failed messages can all be sent again at once from the menu of any of them | always on |
| [218](../patches/tdesktop/0218-feat-find-any-group-member-when-mentioning.patch) | typing @ in a big group finds any member on the server, not only the ones already loaded | always on |
| [219](../patches/tdesktop/0219-fix-load-the-call-log-in-the-right-page-sizes.patch) | the call log loads all of its pages | always on |
| [220](../patches/tdesktop/0220-fix-read-archived-stickers-from-cache-for-every-acco.patch) | archived sticker sets show for every account, not only the first | always on |
| [221](../patches/tdesktop/0221-fix-retry-loading-gift-collections.patch) | gift collections that fail to load are retried | always on |
| [222](../patches/tdesktop/0222-fix-shared-media-calendar-follows-the-open-sublist.patch) | the shared media calendar jumps within the saved messages chat you have open | always on |
| [223](../patches/tdesktop/0223-feat-see-and-release-messages-queued-behind-an-uploa.patch) | messages waiting behind an upload say what they wait for, and can be sent now or dropped from their menu | with 48 |
| [224](../patches/tdesktop/0224-feat-show-pending-ghost-scheduled-messages.patch) | messages ghost mode holds back to send later show in the chat: right-click one to send it now or cancel it | tele → privacy, on |
| [225](../patches/tdesktop/0225-feat-ignored-users-and-hidden-words-can-stay-silent.patch) | messages from ignored users and with hidden words don't notify or count as unread, and the chat list doesn't preview them | tele → privacy, on |
| [226](../patches/tdesktop/0226-fix-invisible-stories-follow-ghost-settings-and-surv.patch) | watching stories invisibly follows per-chat ghost settings, keeps who you watched across restarts, and asks before a live story, which shows you to its author | with 4 |
| [227](../patches/tdesktop/0227-fix-tgs-stickers-telegram-would-reject.patch) | a .tgs sticker with the gzip header most windows tools write is fixed before sending, so telegram doesn't turn it into a file, and gift studio exports always load as stickers | always on |
| [228](../patches/tdesktop/0228-feat-show-the-start-parameter-on-the-start-button.patch) | a bot opened by a link shows the start parameter on its start button | tele → bots, off |
| [229](../patches/tdesktop/0229-feat-mentions-and-replies-in-the-notification-centre.patch) | mentions and replies from groups, muted ones included, are logged in the notification centre. click one to open the message | tele → notifications, on |
| [230](../patches/tdesktop/0230-feat-no-edited-mark-on-bot-messages.patch) | bot messages don't show the edited mark, since bots edit messages to update them | tele → bots, off |
| [231](../patches/tdesktop/0231-feat-more-gifts-and-models-in-the-gift-studio.patch) | the gift studio opens on a random gift, lists the newest collections first, and adds the original model, your own .tgs models, regular gifts, a teddy bear collection and renaming the model, backdrop and symbol on the card | with 194 |
| [232](../patches/tdesktop/0232-feat-your-own-reaction-strip.patch) | choose how many reactions sit above the message menu and their order: click a reaction in the live preview to replace and pin it, drag to reorder | tele → chats, off |
| [233](../patches/tdesktop/0233-feat-captioned-stickers-go-to-the-docked-media.patch) | stickers with a caption go to the media attached above the field, and stickers and gifs can be attached there from their panels | with 105 |
| [234](../patches/tdesktop/0234-feat-browse-every-tele-version-s-changes.patch) | browse and search every tele version's changes | with 108 |
| [235](../patches/tdesktop/0235-fix-late-sent-messages-show-their-real-sent-time.patch) | a message that went out late shows the time telegram actually sent it | always on |
| [236](../patches/tdesktop/0236-fix-notification-centre-shows-whole-entries.patch) | the notification centre shows whole entries, long ones with show more, and plays the press ripple | with 202 |
| [237](../patches/tdesktop/0237-feat-copied-values-in-the-notification-centre.patch) | copy toasts are logged in the notification centre with the copied value: click it to copy it again | tele → notifications, on |
| [238](../patches/tdesktop/0238-feat-what-s-new-as-a-settings-page-with-live-toggles.patch) | what's new is a settings page: every setting a version added is a live toggle right there | with 234 |
| [239](../patches/tdesktop/0239-feat-choose-how-silent-videos-are-sent.patch) | choose whether videos without sound are sent as gifs or as videos | tele → sending |
| [240](../patches/tdesktop/0240-feat-skip-the-mini-app-terms-box-for-trusted-apps.patch) | links to a mini app you've already opened skip its terms box | tele → bots, off |
| [241](../patches/tdesktop/0241-feat-live-previews-in-settings.patch) | the ghost mode, invisible names and peer ids settings show a live preview of what they change | always on |
| [242](../patches/tdesktop/0242-feat-markdown-renders-as-you-type.patch) | markdown renders while you type: bold, italic, strike, spoilers, code and code blocks, with the markers kept and dimmed. lines starting with > become quotes, >! expandable quotes | tele → sending, off |
| [243](../patches/tdesktop/0243-feat-reply-and-mention-badges-in-the-notification-ce.patch) | replies and mentions in the notification centre have a reply or @ badge on the sender's userpic | with 229 |
| [244](../patches/tdesktop/0244-feat-open-anyone-s-gifts-in-the-gift-grid.patch) | open anyone's gifts, or one of their collections, in the gift grid, or import them into a grid. big grids scroll, rows can be left out of the export and single gifts hidden | with 201 |
| [245](../patches/tdesktop/0245-feat-rarity-tiers-and-pills-in-the-gift-studio.patch) | crafted models show their rarity tier, and rarities in the gift studio sit in coloured pills | with 194 |
| [246](../patches/tdesktop/0246-feat-never-open-web-apps-in-fullscreen.patch) | mini apps always open in a window and can't go fullscreen | tele → bots, off |

### [tele 14](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.14)

| # | what it does | where to toggle |
|---|---|---|
| [191](../patches/tdesktop/0191-fix-show-oversized-stickers-as-files-like-the-server.patch) | a .tgs sticker telegram would turn into a file (over 64 kb, not 512×512, wrong fps or too long) shows as a file to you too, like everyone else sees it | always on |
| [192](../patches/tdesktop/0192-feat-mtproto-console.patch) | an mtproto console: call any api method with your own session in text, json or json5, with autocomplete, schema hints, validation, a result tree and history. destructive methods ask first, star methods ask for the local password. peers can be written as `me`, `@user` or an id wherever a method wants a peer | tele → debug, ctrl+alt+m |
| [193](../patches/tdesktop/0193-feat-show-the-media-s-data-center-in-the-media-viewe.patch) | the media viewer shows which data center the open photo, video or file is stored on | with 22 |
| [194](../patches/tdesktop/0194-feat-gift-studio.patch) | a gift studio: build any collectible from real parts (collection, model, backdrop, symbol, number) on a live cover in several layouts, and export png, mp4, gif or a tgs sticker that passes telegram's checks, with text as outlines. favorites, sweeps and contact sheets, parts from @GiftChanges (api.changes.tg). tgs stickers from the gift studio carry an invisible mark saying they were made with tele's gift studio. it holds no user, account, device or time data | tele → profiles and ids, gift menus |
| [195](../patches/tdesktop/0195-feat-fake-gift-upgrades.patch) | fake upgrades: the real upgrade box and spin for any upgradable gift, with the model, backdrop and symbol rolled locally by rarity and the real next number. nothing is sent and no stars are spent | tele → profiles and ids, on |
| [196](../patches/tdesktop/0196-feat-quote-rich-messages.patch) | select part of a rich message and pick quote and reply: the rich editor opens with the selection as a blockquote. a quote without an author no longer disappears when it's sent | tele → messages, on |
| [197](../patches/tdesktop/0197-feat-select-service-messages.patch) | select service messages (joins, pins, photo changes) like normal ones and delete them in bulk | always on |
| [198](../patches/tdesktop/0198-fix-hide-the-upgraded-gift-s-number-and-model-until-.patch) | while a gift upgrade spins, its number and model roll and stay hidden until it lands, like on mobile | always on |
| [199](../patches/tdesktop/0199-feat-send-crash-reports-without-a-dump.patch) | after a crash, sending the report is offered even without a dump, from another version or after a graphics crash, with the reason in the window and in the report | always on |
| [200](../patches/tdesktop/0200-feat-report-freezes.patch) | when tele freezes for 15 seconds it writes a dump, and the next launch offers to send a freeze report (windows and linux). waiting in the windows passkey prompt doesn't count as a freeze | always on |
| [201](../patches/tdesktop/0201-feat-gift-grid-builder.patch) | a gift grid builder: fill a profile-like grid cell by cell with collectibles or regular gifts, custom ribbons, pins and hidden marks, drag to reorder, save grids, and export png, gif or mp4 with an optional profile frame | tele → profiles and ids |
| [202](../patches/tdesktop/0202-feat-notification-centre.patch) | a notification centre in the main menu: tele toasts, updates, sent crash reports, online alerts and server notices in one list, kept per account for 30 days. rate limits show a toast with a countdown from 5 seconds, a bar above the chat list from a minute, and a notice when they end, instead of a silent hang. the toasts and the bar are off by default and only count waits on things you do | tele → notifications, on |
| [203](../patches/tdesktop/0203-feat-server-notices.patch) | notices from the tele server in the notification centre, optionally as a one-time coloured toast | tele → server, on |
| [204](../patches/tdesktop/0204-feat-copy-a-gift-collection-s-link.patch) | right-click a gift collection in a profile to copy its link or share it | always on |

### [tele 13](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.13)

| # | what it does | where to toggle |
|---|---|---|
| [172](../patches/tdesktop/0172-feat-sticker-captions.patch) | show the text attached to stickers in a bubble under them, and send or edit stickers with a caption. select part of a sticker's caption and quote it in a reply | tele → chats, off |
| [173](../patches/tdesktop/0173-feat-inline-calcmula-results-after.patch) | type an expression and = to see the calcmula result greyed out after it, → or tab inserts it | with 43 |
| [174](../patches/tdesktop/0174-fix-stop-the-chat-list-repainting-while-idle.patch) | the chat list no longer repaints all the time while idle, which froze tele after a few hours | always on |
| [175](../patches/tdesktop/0175-fix-send-large-crash-dumps-zipped.patch) | crash dumps over 20 mb are sent zipped, and a report says why when its dump couldn't be attached | always on |
| [176](../patches/tdesktop/0176-feat-copy-or-delete-aliases-from-their-menu.patch) | right-click an alias in a profile or a message to copy or delete it, or open the profile | with 69 |
| [177](../patches/tdesktop/0177-fix-userpics-in-compact-chat-list-rows.patch) | userpics with a story ring or a badge show correctly in compact chat list rows | always on |
| [178](../patches/tdesktop/0178-feat-preview-chats-in-the-chat-area.patch) | alt+click or holding a userpic opens the chat read-only in the chat area, leaving messages unread | tele → interface, off |
| [179](../patches/tdesktop/0179-feat-keep-deleted-messages-and-edit-history-after-a-.patch) | kept deleted messages and edit history survive a restart, encrypted, for 1, 7 or 30 days or forever. older tele versions can't read the kept history after this update | with 19 |
| [180](../patches/tdesktop/0180-fix-who-reacted-list-matches-the-reaction-count.patch) | the list of who reacted matches the reaction count | always on |
| [181](../patches/tdesktop/0181-feat-send-several-gifts-at-once.patch) | send several copies of a gift at once, each with the same caption | tele → profiles and ids, off |
| [182](../patches/tdesktop/0182-feat-dim-hidden-gifts-and-select-several.patch) | hidden gifts are dimmed with a clear badge, and a select mode shows, hides, pins and transfers several gifts at once | tele → profiles and ids, off |
| [183](../patches/tdesktop/0183-feat-search-gifts.patch) | search a profile's collectible gifts by name, number, model, backdrop or symbol, with filter chips | tele → profiles and ids, off |
| [184](../patches/tdesktop/0184-feat-local-password-for-stars-and-gift-actions.patch) | a local password before transferring, converting, selling, upgrading, buying or sending gifts, paid reactions, paid media and subscriptions, each switchable. the local password also asks before buying, selling, repricing or unlisting a gift on-chain, making or withdrawing an offer and accepting one | tele → privacy |
| [185](../patches/tdesktop/0185-fix-who-read-list-follows-the-read-state.patch) | the list of who read your message follows the read state, and readers that aren't loaded yet show up instead of nobody viewed | always on |
| [186](../patches/tdesktop/0186-fix-show-a-chat-s-data-center-from-its-first-photo.patch) | a group's or channel's data center comes from its first photo, marked uncertain when its photos disagree | with 22 |
| [187](../patches/tdesktop/0187-feat-more-bulk-gift-actions.patch) | the gift select mode also sells, removes from sale, converts to stars and adds to a collection, and says why an action doesn't fit the selection | with 182 |
| [188](../patches/tdesktop/0188-feat-page-keys-in-lists-and-safer-box-edges.patch) | page up, page down, home and end scroll lists and boxes, and a click just outside a box no longer closes it | tele → interface, off |
| [189](../patches/tdesktop/0189-feat-search-filter-and-export-star-transactions.patch) | search, filter, total and export star and ton transactions to csv | tele → interface, off |
| [190](../patches/tdesktop/0190-feat-filter-long-lists-by-date.patch) | filter star and ton transactions, shared media and profile gifts by a day or a date range | tele → interface, off |

### [tele 12](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.12)

| # | what it does | where to toggle |
|---|---|---|
| [123](../patches/tdesktop/0123-feat-hide-the-gift-button-in-the-message-field.patch) | hide the gift button in the message field | tele → sending, off |
| [124](../patches/tdesktop/0124-feat-bookmark-messages-and-return-to-where-you-were-.patch) | bookmark messages from the message menu and jump back to them from the chat menu. after you send a message while scrolled up, a button returns you to where you were reading | tele → messages, off |
| [125](../patches/tdesktop/0125-feat-pin-sticker-and-emoji-sets.patch) | pin sticker and emoji sets to the front of the panel | tele → chats, off |
| [126](../patches/tdesktop/0126-feat-send-silently-by-default.patch) | send silently or with sound per chat from the chat menu, on top of telegram's silent default. the send menu offers the other one | tele → notifications, off |
| [127](../patches/tdesktop/0127-feat-hide-message-previews-in-the-chat-list.patch) | hide message previews in the chat list, with compact rows | tele → interface, off |
| [128](../patches/tdesktop/0128-feat-confirm-stickers-gifs-and-voice-messages-before.patch) | stickers, gifs and voice messages wait for a second click before sending | tele → sending, off |
| [129](../patches/tdesktop/0129-feat-turn-off-touchpad-gestures.patch) | turn off touchpad gestures: swipe to reply and swipe back, each switchable | tele → chats, off |
| [130](../patches/tdesktop/0130-feat-hide-similar-channels.patch) | hide similar channels after joining and in profiles, each switchable | tele → chats, off |
| [131](../patches/tdesktop/0131-feat-hide-unread-counters.patch) | hide unread counters on folder tabs and the taskbar or tray, leave out the archive, and leave out accounts from their right-click menu | tele → notifications, off |
| [132](../patches/tdesktop/0132-feat-hide-and-show-the-pinned-bar-from-the-chat-menu.patch) | hide or show the pinned bar from the chat menu in chats where you can't unpin | tele → chats, on |
| [133](../patches/tdesktop/0133-fix-close-the-tele-chat-profile-card-after-a-resize.patch) | the tele chat's profile card closes after a window resize on macos | always on |
| [134](../patches/tdesktop/0134-feat-turn-off-ai-features.patch) | turn off telegram's ai features with one switch, including the ai rewrite button, rewrite with ai and auto-rewrite in the send menu, the translate actions when editing your bot's info, and dictation, which turns a spoken voice message into text | tele → chats, off |
| [135](../patches/tdesktop/0135-feat-choose-the-map-service-for-locations.patch) | choose the map service that opens locations | tele → messages → open links in apps |
| [136](../patches/tdesktop/0136-feat-copy-messages-as-markdown-or-html.patch) | copy messages as markdown or html from the message menu | tele → menus, off |
| [137](../patches/tdesktop/0137-feat-loop-videos-in-the-media-viewer.patch) | r loops the video in the media viewer | always on |
| [138](../patches/tdesktop/0138-fix-count-typed-emoji-in-recent-emoji.patch) | emoji you type count in recent emoji | always on |
| [139](../patches/tdesktop/0139-feat-number-the-lines-of-long-code-blocks.patch) | long code blocks get line numbers, in regular and rich messages | tele → messages, off |
| [140](../patches/tdesktop/0140-feat-hide-the-collectible-status-tooltip-in-profiles.patch) | no tooltip for collectible statuses in profiles | tele → profiles and ids, off |
| [141](../patches/tdesktop/0141-feat-rewrite-only-the-link-preview.patch) | link rewrites can change only the link preview and keep your link as it is | with 75 |
| [142](../patches/tdesktop/0142-feat-open-the-message-menu-next-to-the-bubble.patch) | right-clicking beside a bubble opens its message menu | tele → menus, off |
| [143](../patches/tdesktop/0143-fix-taller-shot-box-docked-shot-sending-and-a-center.patch) | the shot box is taller, shots send from attached media above the field, and the draft button is centered | always on |
| [144](../patches/tdesktop/0144-feat-remember-when-your-messages-were-read.patch) | the message menu keeps showing when a private chat read your message, even after telegram stops telling | tele → messages, on |
| [145](../patches/tdesktop/0145-feat-calcmula-suggestions-and-sending-without-calcul.patch) | calcmula suggestions while typing, each can be sent as its own result, and alt+enter sends without calculating | with 78 |
| [146](../patches/tdesktop/0146-feat-open-view-as-tl-inside-tele.patch) | view as tl opens inside tele, titled with the object's constructor. with -teleoffline it opens in the browser | with 32 |
| [147](../patches/tdesktop/0147-feat-make-build-the-bare-build-number.patch) | {build} in the title bar label is the bare build number, the default label is TELE #{build}, and custom labels are updated once | with 10 |
| [148](../patches/tdesktop/0148-feat-choose-which-deleted-messages-to-keep.patch) | choose which deleted messages to keep: in bot chats, in saved messages, and the ones you delete yourself | with 19 |
| [149](../patches/tdesktop/0149-feat-interface-scale-in-1-steps.patch) | the interface scale slider moves in 1% steps | tele → interface, off |
| [150](../patches/tdesktop/0150-fix-send-mkv-files-as-videos.patch) | .mkv files are sent as videos | always on |
| [151](../patches/tdesktop/0151-feat-reduce-motion.patch) | reduce motion: every animation limit except calls on, no sticker loops, reaction bursts or message effects. turning it off restores your settings | tele → interface, off |
| [152](../patches/tdesktop/0152-feat-notify-when-people-come-online.patch) | get a notification when chosen people come online, from their profile or chat menu | tele → notifications, off |
| [153](../patches/tdesktop/0153-feat-mute-folders-and-silence-chats-completely.patch) | mute a whole folder on this device, and silence chats completely, mentions and replies included | tele → notifications, on |
| [154](../patches/tdesktop/0154-feat-send-an-audio-file-as-a-voice-message.patch) | send an audio file as a voice message with a waveform, from its right-click menu in the send box | tele → sending, on |
| [155](../patches/tdesktop/0155-feat-download-folders-per-chat.patch) | downloads go into a folder per chat, and any chat can get its own folder from the chat menu | tele → sending, off |
| [156](../patches/tdesktop/0156-feat-resize-the-message-field.patch) | drag the edge above the message field to set its minimum height. the message field's resize handle stays hidden when resizing is off, including after opening topics or replies | tele → sending, off |
| [157](../patches/tdesktop/0157-feat-streamer-mode.patch) | streamer mode: tele is hidden from screen capture, notifications show no names or text, and the window title and every phone number are hidden | tele → privacy, off |
| [158](../patches/tdesktop/0158-feat-translate-your-message-before-sending.patch) | translate your message before sending from the field's right-click menu or the send menu. ctrl+z brings the original back | tele → sending, on |
| [159](../patches/tdesktop/0159-feat-unsorted-folder.patch) | an unsorted folder with every chat that isn't in another folder, archived ones aside. chats with unread messages stay in it | tele → interface, off |
| [160](../patches/tdesktop/0160-fix-gif-frame-timing-and-same-name-downloads.patch) | gif frames show for their own duration, and downloads with the same name no longer overwrite each other | always on |
| [161](../patches/tdesktop/0161-feat-keep-saved-gifs-and-stickers-past-the-limit.patch) | saved gifs and favorite stickers past telegram's limit stay on this device | tele → chats, off |
| [162](../patches/tdesktop/0162-feat-select-several-chats-in-the-list.patch) | alt+click selects chats, shift+click a range. a bar marks them read, archives, mutes, adds them to a folder, deletes or leaves them | tele → interface, off |
| [163](../patches/tdesktop/0163-feat-hide-messages-by-keyword-or-regex.patch) | hide messages by keyword or regex, everywhere and per chat, like ignored users | tele → privacy |
| [164](../patches/tdesktop/0164-fix-show-tele-menu-items-only-when-their-feature-is-.patch) | tele's menu items only show while their feature is on, and each one can be turned off | always on |
| [165](../patches/tdesktop/0165-feat-regex-search-in-loaded-history.patch) | a .* button in the chat search finds messages by regex among the loaded ones, without asking the server | tele → chats, off |
| [166](../patches/tdesktop/0166-feat-regroup-tele-settings-pages.patch) | tele settings are split into interface, chats, messages, sending, notifications, menus, privacy, profiles and ids, bots and debug. old links still work | always on |
| [167](../patches/tdesktop/0167-feat-collapsible-sub-toggles-in-tele-settings.patch) | a setting with sub-settings folds them away, shows how many are on and switches them all off without forgetting them. turning one on with nothing selected turns all of them on | always on |
| [168](../patches/tdesktop/0168-feat-rearrange-menus-with-groups-and-submenus-in-a-m.patch) | tele's own layout for the message, chat, profile, chat list, folder, send and field menus, with groups, submenus and thin or thick separators. an editor rearranges, hides and groups items with a live preview and presets, alt+right-click opens it from a menu. clicking the eye on a greyed item in the editor turns on the setting it needs | tele → menus |
| [169](../patches/tdesktop/0169-feat-hide-phone-numbers-in-profiles.patch) | the mobile row is hidden in every profile, yours included | tele → profiles and ids, off |
| [170](../patches/tdesktop/0170-feat-choose-how-quoted-names-of-deleted-messages-lin.patch) | the name in a quote of a deleted message can link to the author's profile or mention them | with 19 |
| [171](../patches/tdesktop/0171-fix-land-the-send-animation-where-the-message-really.patch) | the sending animation lands on the message even when another message arrives during it | always on |

### [tele 11](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.11)

| # | what it does | where to toggle |
|---|---|---|
| [105](../patches/tdesktop/0105-feat-attach-media-above-the-field-beta.patch) | attach media above the input field instead of in a full-window box: reorder, remove, group or send as files right there, edit photos, see the album as a grid, and the unsent media stays in the chat. attached media above the field get a caption each and everything the send box has: self-destruct timer, caption above, hd, price, effects and the send menu. they can be saved as drafts, which keep video edits and price, and an edited draft video says its edits apply when sent | tele → sending, off |
| [106](../patches/tdesktop/0106-fix-show-server-badges-on-the-personal-channel-in-pr.patch) | checkmarks and custom verification from the tele server show on a profile's personal channel too | always on |
| [107](../patches/tdesktop/0107-fix-explain-a-missing-changelog-instead-of-doing-not.patch) | when a version's changelog can't be found, the tele chat says so instead of doing nothing | always on |
| [108](../patches/tdesktop/0108-feat-show-new-settings-after-an-update.patch) | after an update, a new in tele page lists the settings that version added. the what's new message links to it | always on |
| [109](../patches/tdesktop/0109-feat-never-block-screen-capture.patch) | tele never blocks screenshots, screen recording or screen sharing, protected chats and disappearing media included | tele → privacy, on |
| [110](../patches/tdesktop/0110-feat-choose-what-shots-show.patch) | choose what shots show: names, userpics, reactions, time and checks, replies, forwarded headers, buttons and link previews | with 85 |
| [111](../patches/tdesktop/0111-fix-trim-settings-descriptions.patch) | setting descriptions only say what their names can't | always on |
| [112](../patches/tdesktop/0112-feat-forward-protected-messages-as-copies.patch) | forward messages from chats that forbid it: tele sends copies and uploads their media again | tele → messages, off |
| [113](../patches/tdesktop/0113-fix-stop-videos-at-their-end.patch) | videos stop at their end, and play starts them again | always on |
| [114](../patches/tdesktop/0114-feat-hide-settings-until-their-parent-is-on.patch) | settings that only matter while another one is on stay hidden until it is | always on |
| [115](../patches/tdesktop/0115-feat-hide-communities.patch) | hide communities: their chats stay in the list as regular chats | tele → interface, off |
| [116](../patches/tdesktop/0116-feat-send-replies-to-older-messages-past-the-queue.patch) | replies to messages older than the uploading media don't wait in the queue | with 48 |
| [117](../patches/tdesktop/0117-feat-send-right-away-on-double-enter.patch) | enter twice sends a queued message right away | with 48 |
| [118](../patches/tdesktop/0118-feat-regroup-the-sending-settings.patch) | the sending settings are split into sending order, uploads, message field and scheduled messages | always on |
| [119](../patches/tdesktop/0119-feat-use-aliases-for-inline-bots.patch) | username aliases work for inline bots too: `@alias query` asks the real bot | with 69 |
| [120](../patches/tdesktop/0120-feat-hide-mention-and-reaction-badges-in-the-chat-li.patch) | the options that hide the mentions and reactions buttons also hide the @ and ❤️ badges in the chat list and topic tabs | with 70 |
| [121](../patches/tdesktop/0121-feat-pin-chats-past-the-limit.patch) | pin more chats than telegram allows: the extra pins stay on this device, have a hollow pin icon and can be dragged anywhere among the server pins | tele → interface, off |
| [122](../patches/tdesktop/0122-feat-folders-past-the-limit.patch) | more folders and more chats per folder than telegram allows: what doesn't fit stays on this device | tele → interface, off |

### [tele 10](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.10)

| # | what it does | where to toggle |
|---|---|---|
| [80](../patches/tdesktop/0080-feat-move-chats-instantly-in-the-chat-list.patch) | chats move to their new place in the chat list right away, without the pause while the mouse moves over the list | tele → interface, off |
| [81](../patches/tdesktop/0081-feat-show-collectible-prices-at-the-purchase-date.patch) | collectible usernames and numbers show their dollar price at the purchase date, not today's | tele → profiles and ids, off |
| [82](../patches/tdesktop/0082-feat-set-your-own-app-and-tray-icons.patch) | your own app and tray icons from any image, and the tray icon can follow the app icon | tele → interface → app icon |
| [83](../patches/tdesktop/0083-feat-choose-when-links-get-previews-and-set-your-own.patch) | choose when links get previews: for all links, not for pasted links, or only ones you add. add a preview of any link to any message, with its size and position | tele → messages |
| [84](../patches/tdesktop/0084-feat-turn-username-into-a-t.me-link-in-the-link-box.patch) | in the link box (ctrl+k) and in the button links of the rich message editor, @username becomes a t.me link | always on |
| [85](../patches/tdesktop/0085-feat-save-messages-as-a-picture.patch) | shot: save selected messages, or one message, as a picture from the message menu, with or without the chat background and dates. playing gifs and videos use the same rounded corners as in the chat | tele → menus, off |
| [86](../patches/tdesktop/0086-feat-debug-logs-and-an-mtproto-inspector.patch) | a debug page: debug logs on or off, open the logs or tele folder, clear logs, and an mtproto inspector for the logs that filters requests, expands objects, opens entries on [schema.jppgr.am](https://schema.jppgr.am) and opens things from message and chat menus | tele → debug |
| [87](../patches/tdesktop/0087-feat-new-tele-app-and-tray-icons.patch) | tele's own app and tray icons. the telegram service chat shows telegram's logo until its photo loads, not tele's icon | always on |
| [88](../patches/tdesktop/0088-fix-name-the-item-Copy-Callback-Data-like-telegram-d.patch) | the menu item is called copy callback data, like in telegram | with 27 |
| [89](../patches/tdesktop/0089-feat-usernames-from-the-tele-server.patch) | the tele server can give accounts extra @usernames, see [running your own server](server.md#running-your-own-server). a server username wins over the real one, your own aliases win over both | tele → server, on |
| [90](../patches/tdesktop/0090-fix-open-custom-emoji-in-rich-and-emoji-only-message.patch) | custom emoji in rich messages and in emoji-only messages open their pack on click, and every pack is counted | always on |
| [91](../patches/tdesktop/0091-feat-send-gifs-as-videos-and-videos-as-gifs.patch) | send gifs as videos and videos as gifs: in the send box, from a message's menu, and with right-click in the gif panel. a gif becomes a video without re-encoding, a video becomes a gif by dropping its sound | tele → sending, on |
| [92](../patches/tdesktop/0092-feat-keep-drafts-on-this-device.patch) | drafts stay on this device and never go to the cloud. a button clears the ones already there | tele → privacy, off |
| [93](../patches/tdesktop/0093-feat-send-scheduled-messages-on-time.patch) | scheduled messages are sent by tele itself at the set time while it's online, archived chats included, and one that can't be sent says why | tele → sending, off |
| [94](../patches/tdesktop/0094-feat-show-id-and-dc-in-one-row.patch) | when both are shown, the dc goes next to the id in one profile row | tele → profiles and ids, off |
| [95](../patches/tdesktop/0095-feat-redesign-the-title-template-editor.patch) | a new title template editor: variables as chips, a palette with modifiers and presets | with 10 |
| [96](../patches/tdesktop/0096-fix-ignore-reply-counters-on-scheduled-messages.patch) | edited scheduled messages don't show junk reply counters | always on |
| [97](../patches/tdesktop/0097-feat-save-drafts-for-later.patch) | saved drafts: keep several drafts per chat, with media or rich messages, in a drafts section that looks like a chat. edit them like messages, send them now or to another chat, and bring back drafts you discarded | tele → sending → drafts |
| [98](../patches/tdesktop/0098-feat-send-photos-in-hd-by-default.patch) | photos go out in hd by default | tele → sending, on |
| [99](../patches/tdesktop/0099-feat-find-chats-by-their-aliases.patch) | chat search finds chats by their aliases, yours and the server's | with 69 |
| [100](../patches/tdesktop/0100-fix-show-seen-and-reacted-counts-separately.patch) | the seen and reacted menu shows both counts separately | always on |
| [101](../patches/tdesktop/0101-feat-send-an-inline-bot-query-as-text.patch) | an inline bot query can be sent as plain text | always on |
| [102](../patches/tdesktop/0102-feat-choose-which-app-opens-each-service.patch) | choose which app opens each service's links: the official app, an alternative like spotifast, the browser, or any program | tele → messages → open links in apps |
| [103](../patches/tdesktop/0103-feat-scale-shots-up-to-4x-and-show-your-messages-as-.patch) | shots render at 1x to 4x with sharp text, bubbles, userpics, icons, media and animated emoji, can show your own messages as incoming, and the selection clears when a shot opens | with 85 |
| [104](../patches/tdesktop/0104-feat-export-and-import-tele-settings.patch) | export tele settings to a file or as text and import them on any account, system or tele version, with a preview first. people and device settings are optional | tele → backup |

### [tele 9](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.9)

| # | what it does | where to toggle |
|---|---|---|
| [56](../patches/tdesktop/0056-feat-keep-messages-you-delete-yourself.patch) | messages you delete yourself are kept too, not only ones deleted by others | with 19 |
| [57](../patches/tdesktop/0057-feat-show-server-and-updates-on-the-tele-settings-pa.patch) | the server and updates rows sit right on the tele settings page | always on |
| [58](../patches/tdesktop/0058-feat-pick-brush-colors-from-the-image.patch) | an eyedropper in the photo editor picks the brush color from the image | always on |
| [59](../patches/tdesktop/0059-feat-show-edit-history-as-a-chat.patch) | edit history opens as its own chat: every version as a full message with its media and time | with 18 |
| [60](../patches/tdesktop/0060-feat-hide-or-confirm-call-and-voice-chat-buttons.patch) | call and voice chat buttons can each be shown, hidden, or ask before calling | tele → chats |
| [61](../patches/tdesktop/0061-feat-group-the-tele-interface-and-profile-settings.patch) | the interface and the profiles and ids pages are split into groups | always on |
| [62](../patches/tdesktop/0062-feat-more-ghost-mode-options.patch) | more ghost mode: its main menu toggle is optional, sending a message while the online status is hidden sets you offline again right away, and reaction animations play once instead of over and over | tele → privacy |
| [63](../patches/tdesktop/0063-feat-show-ids-on-regular-gifts.patch) | a copyable id on regular gifts too, not only on collectible ones | tele → profiles and ids, off |
| [64](../patches/tdesktop/0064-feat-send-inline-results-without-via.patch) | inline bot results go out as your own messages, without via @bot. inline results with buttons still go out via @bot, since the bot usually updates those messages later | tele → bots, off |
| [65](../patches/tdesktop/0065-feat-skip-the-rich-message-prompt-on-paste.patch) | no rich message prompt when you paste formatted text | tele → sending, off |
| [66](../patches/tdesktop/0066-feat-set-or-remove-chat-backgrounds-only-for-you.patch) | set your own background for any chat, or remove its background, only for you, from the chat menu | tele → chats → chat backgrounds |
| [67](../patches/tdesktop/0067-feat-skip-or-quote-deleted-messages-when-replying.patch) | replying to a message that got deleted meanwhile either drops the reply or quotes the deleted text | tele → messages |
| [68](../patches/tdesktop/0068-feat-add-test-server-accounts-with-a-plain-right-cli.patch) | a plain right-click on add account offers the test server | always on |
| [69](../patches/tdesktop/0069-feat-link-usernames-to-profiles-locally.patch) | username aliases: your own @alias for any profile, in any letters, clickable and in autocomplete, only for you. aliases in sent messages become real mentions, a toast says what changed | tele → chats → username aliases |
| [70](../patches/tdesktop/0070-feat-hide-the-mentions-and-reactions-buttons.patch) | the jump to mentions and jump to reactions buttons can be hidden | tele → chats, off |
| [71](../patches/tdesktop/0071-feat-pick-ignored-users-and-ghost-chats-like-privacy.patch) | ignored users and ghost chats are picked from a searchable list, like privacy exceptions | tele → privacy |
| [72](../patches/tdesktop/0072-feat-show-what-s-new-in-a-local-tele-chat.patch) | what's new comes from a local tele chat with its own profile, grouped by settings page, once per account the first time you open it after an update. a button opens the full changelog | with 37 |
| [73](../patches/tdesktop/0073-feat-show-names-instead-of-phone-numbers-in-chat-hea.patch) | people who shared their number with you but aren't in your contacts keep their name in the chat header instead of the number | tele → profiles and ids, off |
| [74](../patches/tdesktop/0074-feat-open-the-emoji-panel-and-attach-menu-by-click-o.patch) | the emoji, sticker and gif panel and the attach menu open on click only, not on hover | tele → chats, off |
| [75](../patches/tdesktop/0075-feat-rewrite-pasted-links-with-your-own-rules.patch) | links you paste are rewritten by your own rules, like x.com to fixupx.com. ctrl+z brings the original back. an editor for link rewrite rules: domains or regex patterns, presets for x, instagram, tiktok, reddit, bluesky and pixiv, and a field to test a link. the tiktok preset rewrites to tnktok.com, and the x preset can also rewrite to samekosabax.com and drops x's tracking parameters | tele → messages → link rewrites |
| [76](../patches/tdesktop/0076-feat-name-people-only-for-you.patch) | give people a name only you see, from their chat menu. their profile keeps the real one | tele → profiles and ids → custom names |
| [77](../patches/tdesktop/0077-feat-add-launch-flags-to-turn-off-tele-s-own-network.patch) | launch flags that keep tele off the network for one launch, see [launch flags](launch-flags.md) | always on |
| [78](../patches/tdesktop/0078-feat-preview-calcmula-results-while-typing.patch) | the calcmula result shows above the input field while you type, like an inline bot. a failed calcmula message goes back into the field once instead of doubling | tele → sending, off |
| [79](../patches/tdesktop/0079-feat-clear-server-data-and-explain-custom-verificati.patch) | clear the tele server's saved data, badges included. click a custom verification icon to see what it means: its description, with the icon next to it | tele → server → clear cached data |

### [tele 8](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.8)

| # | what it does | where to toggle |
|---|---|---|
| [36](../patches/tdesktop/0036-feat-turn-off-animated-userpics.patch) | animated userpics can stay still: separately in the chat list and in chats and profiles | tele → interface, off, in chats and profiles: tele → chats, off |
| [37](../patches/tdesktop/0037-feat-show-what-s-new-in-tele-after-an-update.patch) | after an update, you get a message with what's new in that tele version, visible only to you. fresh installs skip it | tele → updates, on |
| [38](../patches/tdesktop/0038-feat-call-the-app-tele-everywhere.patch) | the app calls itself tele everywhere: tray menu, crash window, system menus and more | always on |
| [39](../patches/tdesktop/0039-feat-customize-the-window-title-and-format-template-.patch) | the window title (taskbar, alt+tab, system window frame) can be a template too, or follow the title bar label. every [template](title-template.md) variable takes modifiers like `{weekday|short|lower}` or `{chat|max:20}` | tele → interface |
| [40](../patches/tdesktop/0040-feat-group-and-search-tele-settings.patch) | tele settings are grouped into pages like the main settings, with short descriptions and their own search field, and the main settings search finds them too. old links to tele settings open the right page | always on |
| [41](../patches/tdesktop/0041-feat-upload-media-in-several-chats-at-once.patch) | media uploads in several chats at once instead of waiting for each other. files in one chat still go one after another | tele → sending, off |
| [42](../patches/tdesktop/0042-feat-reply-timestamps-for-media-in-rich-messages.patch) | time codes like 1:23 in a reply to a rich message link to its video or audio, the first one if there are several | always on |
| [43](../patches/tdesktop/0043-feat-compute-messages-starting-with-via-calcmula.patch) | messages and captions starting with `= ` are computed with [calcmula](https://calcmula.app) and sent as the quoted query with `= result` below it. if it fails, nothing is sent and the text goes back into the field | tele → sending, off |
| [44](../patches/tdesktop/0044-feat-move-show-peer-ids-into-tele-settings.patch) | show peer ids moved from experimental settings into tele | tele → profiles and ids |
| [45](../patches/tdesktop/0045-feat-show-the-tele-build-in-the-main-menu.patch) | the main menu shows the tele build next to the version | always on |
| [46](../patches/tdesktop/0046-feat-open-collectible-gifts-in-see.tg.patch) | an open in see.tg link on collectible gift cards | tele → profiles and ids, off |
| [47](../patches/tdesktop/0047-feat-move-late-sent-messages-to-the-bottom.patch) | a message that took long to send moves to the bottom of the chat once it's sent, so it's clear when it went out | tele → sending, off |
| [48](../patches/tdesktop/0048-feat-queue-messages-behind-an-uploading-media.patch) | messages sent while a media is uploading wait for it and go out after it, in order | tele → sending, off |
| [49](../patches/tdesktop/0049-feat-open-links-in-their-desktop-apps.patch) | spotify, steam, discord, zoom, teams, notion, slack and epic links open in their desktop apps when they're installed | tele → messages → open links in apps |
| [50](../patches/tdesktop/0050-feat-clean-tracking-parameters-from-links.patch) | the SUPER MAGA PALANTIR ICE PETER THIEL AI DATA HARVESTER 9000 remover: opened links lose their tracking parameters (utm, fbclid, si, gclid and [more](link-cleaner.md)). when it would change a link, its right-click menu offers open without cleaning. the same remover works on links in sent messages and captions, the rest of the text stays as it is | tele → messages, off |
| [51](../patches/tdesktop/0051-feat-reveal-spoilers-automatically.patch) | text and media spoilers are revealed right away, in chats and the chat list | tele → messages, off |
| [52](../patches/tdesktop/0052-feat-move-tele-tools-to-the-bottom-of-the-message-me.patch) | tele's items sit at the bottom of the message menu: view as tl, then the message id | always on |
| [53](../patches/tdesktop/0053-feat-copy-custom-emoji-ids-from-the-message-menu.patch) | right-click a custom emoji in a message to copy its id | tele → menus, off |
| [54](../patches/tdesktop/0054-fix-change-the-speed-instead-of-moving-the-media-vie.patch) | dragging while holding a video to speed it up changes the speed instead of moving the media viewer window, and the speedup no longer stops by itself | always on |
| [55](../patches/tdesktop/0055-feat-reorder-and-hide-message-menu-items.patch) | reorder and hide items of the message menu, items it doesn't know keep their place | tele → menus |

### [tele 7](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.7)

| # | what it does | where to toggle |
|---|---|---|
| [17](../patches/tdesktop/0017-feat-show-seconds-in-message-times.patch) | message times show seconds, like 14:03:21. service messages like joins and pins show their time too, with seconds | tele → messages, off |
| [18](../patches/tdesktop/0018-feat-keep-the-edit-history-of-messages.patch) | remembers what edited messages looked like while tele runs: right-click an edited message → edit history | tele → messages, off |
| [19](../patches/tdesktop/0019-feat-keep-deleted-messages.patch) | messages deleted by others or from your other devices stay in the chat until tele restarts, service messages too, faded as a whole or with a trash icon by the time. each chat gets a page with its kept deleted messages and a clear all button: chat menu → deleted messages | tele → messages, off |
| [20](../patches/tdesktop/0020-feat-hide-call-buttons.patch) | no call button in private chats and profiles | tele → chats |
| [21](../patches/tdesktop/0021-feat-lowercase-every-interface-text.patch) | lowercases the whole interface. messages and names stay as they are | tele → interface, off, needs a restart |
| [22](../patches/tdesktop/0022-feat-show-the-data-center-in-profiles.patch) | a dc row in profiles: the data center the account or chat lives in | tele → profiles and ids, off |
| [23](../patches/tdesktop/0023-feat-hide-sponsored-messages.patch) | no ads: no sponsored messages in channels and bots, no video ads, no sponsored search results | tele → chats, off |
| [24](../patches/tdesktop/0024-feat-open-links-without-confirmation.patch) | links with custom text open right away, without the confirmation | tele → messages, off |
| [25](../patches/tdesktop/0025-feat-open-disappearing-media-without-burning-it.patch) | view-once and timed media open without burning, and the sender still sees them unopened. message menu → mark as viewed burns them | tele → messages, off |
| [26](../patches/tdesktop/0026-feat-allow-screenshots-of-disappearing-media.patch) | view-once and timed media can be screenshotted and recorded | tele → privacy, off |
| [27](../patches/tdesktop/0027-feat-copy-the-callback-data-of-bot-buttons.patch) | right-click over a bot button to copy its callback data, inline query, web app url and so on | always on |
| [28](../patches/tdesktop/0028-feat-show-the-message-id-in-the-message-menu.patch) | the message menu ends with the message id, click it to copy | tele → menus, off |
| [32](../patches/tdesktop/0032-feat-view-messages-and-telegram-objects-as-tl.patch) | view as tl in the message menu, and for chats, profiles, members, topics, stickers and sets, custom emoji, gifts, stories and folders: fetches the object from the server and opens it on [schema.jppgr.am](https://schema.jppgr.am) | tele → menus, off |
| [29](../patches/tdesktop/0029-feat-hide-the-all-chats-folder.patch) | hides the all chats folder when you have other folders, the list opens on your first one | tele → interface, off |
| [30](../patches/tdesktop/0030-feat-jump-to-the-first-message-of-a-chat.patch) | jump to the first message, in the chat menu | tele → menus, off |
| [31](../patches/tdesktop/0031-feat-add-ghost-mode.patch) | ghost mode: no read receipts, typing, online status or story views, each switchable, and per chat always or never from the chat menu. optionally reads a chat when you reply, and sends messages as scheduled a few seconds ahead so sending doesn't put you online. the message menu has mark as read up to here, and the side menu has a quick toggle | tele → privacy, off |
| [33](../patches/tdesktop/0033-feat-hide-the-mtproxy-sponsor-channel.patch) | no sponsor channel pinned to the chat list when you connect through an mtproxy | tele → chats, off |
| [34](../patches/tdesktop/0034-feat-lowercase-tele-s-own-texts-too.patch) | lowercase covers tele's own texts and the crash window too | with 21 |
| [35](../patches/tdesktop/0035-feat-send-crash-reports-to-the-tele-server.patch) | when tele crashed, the next start offers to send the crash report to the tele server instead of telegram. nothing leaves without your click | tele → server, on with the server |

### [tele 5](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.5)

| # | what it does | where to toggle |
|---|---|---|
| [13](../patches/tdesktop/0013-feat-show-gift-ids.patch) | a copyable gift id at the top of the collectible gift card, which only says a gift is on the ton blockchain while it really is there | tele → profiles and ids, off |
| [14](../patches/tdesktop/0014-feat-show-the-peer-id-as-its-own-profile-row.patch) | the peer id gets its own profile row instead of trailing the bio, optionally without spaces or in bot api style (-100… for channels) | tele → profiles and ids, off (see 44) |
| [15](../patches/tdesktop/0015-feat-copy-links-to-tele-settings.patch) | right-click any tele setting to copy a link that opens it | always on |
| [16](../patches/tdesktop/0016-feat-ignore-users-by-hiding-or-fading-their-messages.patch) | ignore users from their userpic menu: their messages fade or disappear, the list lives in settings | tele → privacy |

### [tele 4](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.4)

| # | what it does | where to toggle |
|---|---|---|
| [8](../patches/tdesktop/0008-feat-send-quick-replies-in-groups-and-channels.patch) | business quick replies in groups and channels too. telegram only sends them in private chats, so tele posts the messages as ordinary ones (no bot keyboards, via-bot labels or effects) | tele → chats, off |
| [9](../patches/tdesktop/0009-feat-apply-verification-and-marks-from-the-tele-serv.patch) | checkmarks, custom verification, scam, fake and support marks from the [tele server](server.md), shown exactly like telegram's own. custom verification icons animate, member lists update as soon as the data arrives, and refresh now fetches it right away | tele → server, on |
| [10](../patches/tdesktop/0010-feat-make-the-title-bar-label-a-live-template.patch) | the title bar label is a template with live variables, see [title bar template](title-template.md) | tele → interface |
| [11](../patches/tdesktop/0011-feat-remove-the-account-limit.patch) | no account limit (well, 1536) | always on |
| [12](../patches/tdesktop/0012-feat-show-checkmarks-and-custom-verification-everywh.patch) | checkmarks and custom verification in the account list, the main menu, the settings header and, optionally, next to sender names in messages. badges go in telegram's order everywhere: custom verification, name, emoji status, checkmark, and the premium star stays visible next to checkmarks | always on, in messages: tele → chats, off |

### [tele 3](https://github.com/gettele/desktop/releases/tag/v7.2.9-tele.3)

| # | what it does | where to toggle |
|---|---|---|
| [1](../patches/tdesktop/0001-feat-show-the-tele-build-number-in-the-title-bar.patch) | the title bar shows which tele build you're on | always on, see 10 |
| [2](../patches/tdesktop/0002-feat-add-a-tele-section-to-the-settings.patch) | the tele section in settings | always on |
| [3](../patches/tdesktop/0003-feat-add-an-option-to-hide-stories-everywhere.patch) | hides stories everywhere: no stories bar, no rings around userpics, no stories in profiles. hide stories also hides every way to post one: the my story placeholder, the add story buttons in the chat list, search field and profile, post story in menus, reposting and links that open story posting | tele → privacy, off, needs a restart |
| [4](../patches/tdesktop/0004-feat-add-an-option-to-watch-stories-invisibly.patch) | watch stories without showing up among the viewers. reactions and replies still reveal you | tele → privacy, off |
| [5](../patches/tdesktop/0005-feat-show-bot-button-payloads-in-tooltips.patch) | hovering a bot button shows what it carries: callback data, links, inline queries, web apps and more | tele → bots, off |
| [6](../patches/tdesktop/0006-feat-update-from-the-tele-github-releases.patch) | self-updates from these releases on windows, linux and macos, signed with ed25519. a failed update is retried sooner and a broken download continues where it stopped. macos updates preserve the app's dock pin | tele → updates, on |
| [7](../patches/tdesktop/0007-feat-rename-the-app-to-tele.patch) | the app is called tele: `tele.exe`, its own taskbar entry, links point here. linux and macos builds are their own app, so they don't clash with an installed telegram | always on |
