# Connection privacy

Open **Settings → QT → Privacy**. Connection controls start off and apply to all accounts on this device.

| Control | Effect | When it applies |
|---|---|---|
| Devices → Reduce connection details | Sends a generic desktop name, OS family and app language. Omits time zone, OS version and CPU type from session initialization. Emoji and sticker searches use only the app language. | After restart |
| Connection → Require proxy for messages | Blocks Telegram messaging connections, including sign-in and media, unless a SOCKS5, HTTP or MTProto proxy is selected by IP address. Hostnames and automatic system proxy settings do not qualify. | After restart |
| Connection → Hide IP in private calls | Requires a relay for one-to-one calls. Calls fail when a relay is unavailable. | New calls |

Configure an IP-based proxy in **Settings → Advanced → Connection type** before enabling the proxy requirement. If you lose connectivity, change the selected proxy or switch off the requirement and restart.

Telegram still receives the account identity, app version and language, and can observe connection timing. A proxy or call relay can see the address you connect from. The messaging proxy requirement does not route calls, updates, scripts or embedded web pages. Group calls are outside the private-call setting.

## Sharing data

- **Mini Apps** need permission for each clipboard request. QT refuses requests for protected copies. Pasting text yourself still shares it.
- **Calcmula** asks before sharing a calculation and any quoted text with calcmula.app. Local calculations and cached results need no permission.
- **View as TL** asks before opening a Telegram object on schema.jppgr.am. It can contain message text and account details.

## Launch flags

- `-noteleupdate` disables QT update requests for this launch.
- `-teleoffline` also disables integrated third-party services such as remote calculations, View as TL and script update checks. Telegram can still connect.
- `-noteleserver` remains accepted for compatibility. QT no longer connects to the Tele badge, notice or crash service.

The flags persist across an app-initiated restart. Add them after `QT.exe` in a Windows shortcut, or run `./QT/QT -teleoffline` on Linux.

## Startup recovery

Quit QT first. On macOS, run `open -na /Applications/QT.app --args -qtrecovery` in Terminal. On Windows or Linux, add `-qtrecovery` to the launch command.

For this launch, QT skips scripts, tray account entries and saved window layouts. It keeps the profile and leaves the saved layout untouched. Restart normally to exit recovery.

## Local data

QT disables its diagnostic logs, crash reports and freeze dumps. It keeps account sessions, cached chats and media, and any edit or deletion history you choose to save. Older records are left in place. Your operating system, external apps, scripts and websites can keep their own records.
