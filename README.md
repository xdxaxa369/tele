# Tele Sealed

Tele Sealed is an independent Windows x64 edition of Tele with encrypted messaging built into the chat. The first preview is based on Tele 29 and Telegram Desktop 7.4.6. [Original Tele project](https://github.com/nitreojs/tele)

## Download and use

Windows previews are published on this fork. Extract the complete ZIP into a writable folder of its own, open `Tele Sealed.exe` and sign in. Keep the `TelegramForcePortable` directory beside the executable. Updates are manual. [Windows releases](https://github.com/xdxaxa369/tele/releases)

To try encrypted Saved Messages, set a local app passcode and enable **Settings → Tele → Debug → Encrypted messages (experimental)**. Open **Saved Messages → ⋯ → Encryption → Encryption keys** to create or restore a key. Then choose **Enable automatic encryption** from the same submenu. Messages, pasted photos and files use the regular composer. For a private chat, both people need compatible clients and must verify each other's public-key fingerprints through another trusted channel.

The backup password protects key exports. Keep an encrypted backup before signing out or removing the app passcode. The protocol does not provide forward secrecy. Telegram can still see the participants, timestamps and approximate sizes. [Encryption protocol](tests/sealed/protocol-v1.json)

## Publish a Windows preview

The fork owner sets the GitHub Actions secrets `TDESKTOP_API_ID` and `TDESKTOP_API_HASH` to the credentials for the distributed application. Both values are compiled into the executable. Pushing a new tag in the form `sealed-v7.4.6.N` starts the Windows build from that exact source. Use the version in `UPSTREAM` and a fresh preview number for each release.

The release job checks that the packaged app starts with an empty portable profile, then publishes an unsigned ZIP and its SHA-256 checksum as a prerelease. [Windows build workflow](.github/workflows/sealed-windows.yml)

## highlights

everything tele adds lives in settings → tele, right below the language row.

- [gift studio](docs/features.md#gift-studio): build any collectible from real parts and export it as png, mp4, gif or a tgs sticker.
- [ghost mode](docs/features.md#privacy): no read receipts, typing, online status or story views, for every chat or just some.
- [notification centre](docs/features.md#notifications): tele toasts, updates, crash reports and server notices in one list.
- [mtproto console](docs/features.md#debug): call any api method with your own session, with autocomplete and schema hints.
- [scripts](docs/scripting.md): javascript and typescript plugins that can use telegram's whole api, the web platform and tele's own windows, each power behind your consent. ready ones are in the [catalog](https://gettele.app/scripting/catalog).
- [money card designs](docs/features.md#chats): dress money's card in one of your collectible gifts and put your gifts on it as stickers.
- [kept deleted messages](docs/features.md#messages): messages deleted by others stay in the chat, even after a restart if you want.
- [local folders and pins](docs/features.md#interface): more folders, chats per folder and pinned chats than telegram allows, kept on this device.
- [docked media](docs/features.md#sending): attach media above the field, each with its own caption, and keep it as a draft.
- [shots](docs/features.md#menus): save messages as a picture, with or without the chat background.
- [rich quotes](docs/features.md#messages): quote part of a rich message and reply with it in the rich editor.
- [sticker captions](docs/features.md#chats): send stickers with text, and see the text under them.
- [streamer mode](docs/features.md#privacy): hide tele from screen capture, names and text from notifications, and your phone number.

## more

- [all features](docs/features.md), grouped by settings page.
- [releases](docs/releases.md): every patch, by the release that brought it.
- [launch flags](docs/launch-flags.md) that keep tele off the network for one launch.
- [title bar template](docs/title-template.md): every variable and modifier.
- [link cleaner](docs/link-cleaner.md): the tracking parameters tele removes.
- [tele server](docs/server.md): what it does and how to run your own.
- [contributing](CONTRIBUTING.md).

## credits

- [tdesktop](https://github.com/telegramdesktop/tdesktop), which every tele build is made from.
- [materialgram](https://github.com/kukuruzka165/materialgram) by kukuruzka165, another tdesktop fork. these tele features come from its ideas: hiding bubble tails and the classic bubble padding, no outline on large emoji, selecting more than 100 messages, showing online members in big groups, the upload date in the media viewer, copying a sticker set's owner id, better voice quality and keeping the start of voice messages, less photo compression, a thinner photo editor brush, a smaller minimum window, a bigger, faster chat export and mentioning several people in a row.
- [freshGram](https://github.com/Snowy-Fluffy/freshGram) by Snowy-Fluffy, which combines [AyuGram Desktop](https://github.com/AyuGram/AyuGramDesktop) and materialgram. tele's secret chats prototype is ported from its secret chats, and these tele features come from its ideas: the message type filter in chat search, keeping deleted chats and topics, peeking at a hidden last seen and hiding birthday banners.
- [SPOwnerBot](https://github.com/arynyklas/SPOwnerBot) by arynyklas and [its fork](https://github.com/madrik1337/SPOwnerBot) by madrik1337, for how a sticker set's id holds its owner, including owners past 8 billion.
- [mad](https://github.com/yar2slav/madgram-desktop) by yar2slav, a tele fork, for applying the queue from one mbox so long queues fit windows' command line.

## contributing

bug fixes, conflict fixes and new features are welcome. for a feature, open an issue first. [CONTRIBUTING.md](CONTRIBUTING.md) walks through the whole cycle: getting the patched sources with `tele.py`, building, testing, exporting patches and opening a pull request.

- [docs/architecture.md](docs/architecture.md): the patch queue, `tele.py`, where the fork code lives and what ci does.
- [docs/development.md](docs/development.md): building, running a dev build safely and making a change.
- [docs/conventions.md](docs/conventions.md): code style, commits, patch hygiene and privacy rules.
- [Windows preview notes](docs/sealed-release-notes.md) cover installing and updating this edition.
- [AGENTS.md](AGENTS.md): rules for ai coding agents.
