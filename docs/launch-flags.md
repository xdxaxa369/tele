# Connection privacy

Open **Settings → QT → Privacy → Devices**. All three controls start off and apply to all accounts on this device.

| Control | Effect | When it applies |
|---|---|---|
| Reduce connection details | Sends a generic desktop name, OS family and app language. Omits time zone, OS version and CPU type from session initialization. | After restart |
| Require a proxy for Telegram messages | Blocks Telegram messaging connections, including sign-in and media, unless a SOCKS5, HTTP or MTProto proxy is selected by IP address. Hostnames and automatic system proxy settings do not qualify. | After restart |
| Hide IP in private calls | Requires a relay for one-to-one calls. Calls fail when a relay is unavailable. | New calls |

Configure an IP-based proxy in **Settings → Advanced → Connection type** before enabling the proxy requirement. If you lose connectivity, change the selected proxy or switch off the requirement and restart.

Telegram still receives the account identity, app version and language, and can observe connection timing. A proxy or call relay can see the address you connect from. The messaging proxy requirement does not route calls, updates, scripts or embedded web pages. Group calls are outside the private-call setting.

## Launch flags

- `-noteleupdate` disables QT update requests for this launch.
- `-teleoffline` also disables integrated third-party services such as remote calculations and script update checks. Telegram can still connect.
- `-noteleserver` remains accepted for compatibility. QT no longer connects to the Tele badge, notice or crash service.

The flags persist across an app-initiated restart. Add them after `QT.exe` in a Windows shortcut, or run `./QT/QT -teleoffline` on Linux.

## Local data

QT disables its diagnostic logs, crash reports and freeze dumps. It keeps account sessions, cached chats and media, and any edit or deletion history you choose to save. Older records are left in place. Your operating system, external apps, scripts and websites can keep their own records.
