<div align="center">

**English** · [Deutsch](README.de.md)

<img src="docs/art/banner-en.svg" width="100%" alt="Flux: a small hopping droplet called Fluxi. Is it the internet, or is it just me? Let's ask Fluxi.">

<br><br>

![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-2a56d8?style=flat-square)
![Platform: Linux and Windows](https://img.shields.io/badge/Made_for-Linux_%7C_Windows-0f7c93?style=flat-square)
![Made with Python, PyQt6 and QML](https://img.shields.io/badge/Made_with-Python_%2B_PyQt6_%2B_QML-cf5a22?style=flat-square)
[![Buy me a coffee](https://img.shields.io/badge/Buy_me_a-coffee-7b3fb5?style=flat-square&logo=buymeacoffee&logoColor=white)](https://buymeacoffee.com/elbecode)
[![Website](https://img.shields.io/badge/Web-www.elbecode.dev-22b8cf?style=flat-square)](https://www.elbecode.dev)

[**Install**](#-install) · [**How it works**](#-tested-in-three-steps) · [**Look around**](#-a-little-house-tour) · [**Manners**](#-a-speed-test-with-manners) · [**Questions**](#-frequently-asked)

</div>

## 👋 Hi there!

The video buffers. The download crawls. Somebody in the next room shouts "Is the internet broken?" You would like to know that too.

**Flux measures your line and tells you in one window how it is doing:** download, upload, ping, jitter, and how nervous your ping gets while the line is busy. One big button, no ads, no dancing banners, no "Your PC may be slow!".

## 💧 Meet Fluxi

<div align="center">
<img src="docs/art/fluxi-en.svg" width="760" alt="Fluxi waiting, measuring with wind in the face, and happy when done">
</div>

Fluxi is a droplet who takes bandwidth personally. Lives next to the app's name, holds very still while you read, and gets a faceful of wind while measuring. Poke for a smile.

## 🚀 Tested in three steps

| 1. Press | 2. Watch | 3. Know |
|:---:|:---:|:---:|
| <img src="docs/images/en/step-1.webp" width="250" alt="Flux before a test, with the big Start button and the history below"> | <img src="docs/images/en/step-2.webp" width="270" alt="Flux while measuring the download, with a live value and graph"> | <img src="docs/images/en/step-3.webp" width="270" alt="Finished test with download, upload, ping, jitter and grade"> |
| <kbd>Space</kbd> or the big button. The fastest public server is already picked. | The number counts, the graph grows, and your line does some honest work. | Your result, a grade, a spot in the history, and a one-line version to paste anywhere. |

The grade is about **bufferbloat**: how much longer a ping takes while the line is full. It decides whether your video call stutters when someone else starts a download.

| Grade | Extra delay under load | Feels like |
|:---:|---|---|
| 🟢&nbsp;**A+ / A** | under 30 ms | Call, game and download, all at once. |
| 🟡&nbsp;**B / C** | 30 to 200 ms | "Sorry, you froze for a second." |
| 🔴&nbsp;**D / F** | 200 ms and more | Everyone waits for the download. |

## 🏠 A little house tour

| | |
|:---:|:---:|
| <img src="docs/images/en/servers.webp" alt="Server list with US servers sorted by ping and an own server on top"> | <img src="docs/images/en/tooltip.webp" alt="Tooltip with provider, IPv4 and IPv6 and a masked public IP address"> |
| **The front door: Servers**<br>Picked for where you are and sorted by ping. Cloudflare and public LibreSpeed servers, plus your own. | **The nameplate: LAN / WLAN**<br>Hover to see your provider, IPv4/IPv6 and your public IP, politely masked. A click copies it. |
| <img src="docs/images/en/export.webp" alt="History with average, best value and the export menu"> | <img src="docs/images/en/own-server.webp" alt="Dialog for adding an own LibreSpeed or OpenSpeedTest server"> |
| **The diary: History**<br>Average and best value included. Export as CSV or JSON, handy when you call your provider. | **The spare room: Your own server**<br>Add a LibreSpeed or OpenSpeedTest server, for example on your NAS, and test your home network. |

*All screenshots show made-up sample data.*

<img src="docs/images/en/themes.webp" alt="Flux in the themes Ocean, Forest and Rose, and in light with Amber"><br>
**Four outfits:** Ocean, Forest, Rose and a light Amber. Pick yours behind the slider button in the title bar.

## 🕵️ Honest results

A speed test is easily fooled. Flux tries not to be.

**Somebody else is using the line?** Before every test, Flux listens for one second. If your computer is already busy (a game update, a cloud sync), you are told:

<div align="center">
<img src="docs/images/en/warning.webp" width="560" alt="Warning: 42 Mbps of background traffic detected, the result may be skewed">
</div>

**Packets going missing?** Flux pings the test server during the test. At 0 % you see nothing at all. Above that, a small tag appears:

<div align="center">
<img src="docs/images/en/loss.webp" width="560" alt="Ping card with a small tag showing 1.5 percent packet loss">
</div>

**And a few more nice touches:**

- 🌍 **Speaks English and German:** it follows your system, and you can switch in the settings.
- 🎨 **Your colors:** light, dark or like your system, plus six color themes. The same droplet in new outfits.
- 📋 **Brag in one line:** `Flux · CF·FRA · ↓ 205 Mbps · ↑ 38.4 Mbps · 13.8 ms · Bufferbloat A`
- 📏 **Before and after:** click a history entry and it stays in the graph as a reference line. New router, new cable, new excuses.
- 🔢 **Mbps or MB/s:** click the download or upload card to switch.
- 💸 **Did you get what you pay for?** Put your plan into the settings file and it shows as a dashed line.
- ⚡ **Light on its feet:** no web browser in disguise, no tray icon, nothing running once you close it.

## 📦 Install

**Just download it** from the [latest release](https://github.com/elbecode-dev/Flux/releases/latest):

| You use | Take | Then |
|---|---|---|
| **Linux** (x86_64, glibc 2.34 or newer) | `Flux-x86_64.AppImage` | `chmod +x Flux-x86_64.AppImage`, then start it. It brings its own Python and Qt. |
| **Windows** | `Flux-Windows.zip` | Unzip, then double-click `Flux.exe` in the `Flux` folder. Keep the folder together. It is not signed, so Windows SmartScreen warns you on first start. |

Under X11 some systems also need `libxcb-cursor0`.

**Or into your application menu** on Linux, from the source code (Python 3, PyQt6 and Qt 6.9 or newer):

```bash
git clone https://github.com/elbecode-dev/Flux.git
cd Flux
./install.sh
```

On Arch and CachyOS the two packages are `python-pyqt6` and `qt6-declarative`.

| I want to … | Then … |
|---|---|
| **update** | run `git pull`, then `./install.sh` again |
| **say goodbye** | run `./install.sh --uninstall`. Your history stays, in case you miss Fluxi. |
| **build the downloads myself** | AppImage: `./packaging/build-appimage.sh`. Windows: **Actions → Windows-Build → Run workflow**. |

| You run | How well we know it |
|---|---|
| CachyOS | This is home. Flux is built and tried here. |
| Other Linux | The AppImage is made for it, but we haven't tried it. Report back! |
| Windows | GitHub builds it, runs the tests and opens the window. Daily life is still untested. |

## 🤝 A speed test with manners

- **It is hungry, and says so.** One test moves many hundreds of megabytes, on fast lines several gigabytes. Think twice on a mobile hotspot.
- **No account, no tracking, no ads.**
- **You know who it talks to:** librespeed.org for the server list, the public servers for a short ping, Cloudflare and the server you picked for the test. Each of them sees your IP address, as any website does.
- **Your provider lookup waits for you.** Only when you hover over the LAN/WLAN badge, Flux asks [ipinfo.io](https://ipinfo.io). Set `"isp_lookup": false` to switch that off. The IP is neither stored nor exported.
- **Your history stays home**, in a small file on your computer.

## 💬 Frequently asked

**I'm not in Germany. Will it work?**<br>
Yes. Cloudflare is close to you almost anywhere, and Flux puts the public servers of your country first. How many there are depends on where you live: the USA has plenty, some countries none.

**Why is my result lower than my contract says?**<br>
Wi-Fi, a busy line or a far-away server. Try a cable and a second server before you call anyone.

**Why do two tests differ?**<br>
The internet is a shared place. That is what the average below the history is for.

**Why is there no packet loss value for my server?**<br>
Some servers don't answer pings. Flux then shows nothing rather than a guess.

**Does it measure in the background?**<br>
No. It measures when you say so.

**Were any droplets harmed?**<br>
No. Every test drop is fully recycled.

## ⌨️ For keyboard people

| Key | Action |
|---|---|
| <kbd>Space</kbd> | Start or cancel a test |
| <kbd>R</kbd> | Ping the servers again and sort them |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> | Copy the last result as one line |
| <kbd>Esc</kbd> | Close the dialog, remove the reference line |

<details>
<summary>⚙️ Settings file</summary>

<br>

`config.json` lives in `~/.local/share/flux-app/` (Windows: `%LOCALAPPDATA%\flux-app\`), next to the history.

```json
{
  "plan_download_mbps": 250,
  "plan_upload_mbps": 40,
  "language": "auto",
  "appearance": "dark",
  "color_theme": "aurora",
  "isp_lookup": true,
  "custom_servers": [{"name": "NAS", "url": "http://192.168.1.10:3000"}]
}
```

Flux never picks your own server by itself.

</details>

## 🛠️ Lend a hand

Found a bug, or have an idea? Open an [issue](https://github.com/elbecode-dev/Flux/issues), in English or German, or write to [hallo@elbecode.dev](mailto:hallo@elbecode.dev). We are happy about every message.

<details>
<summary>For developers: run, test and find your way around</summary>

<br>

```bash
python -m flux_app                    # run from the source folder
python -m unittest discover tests     # tests, no internet needed
python packaging/smoke.py --measure   # load the window and do a short real measurement
```

- `flux_app/engine.py`: servers and measurement, plain Python
- `flux_app/probes.py`: packet loss and background traffic
- `flux_app/app.py`: connects both to the interface
- `flux_app/qml/`: the window; `Mascot.qml` is Fluxi

Code comments are in German.

</details>

## ☕ Coffee

<a href="https://buymeacoffee.com/elbecode"><img src="docs/art/coffee-qr.webp" align="right" width="170" alt="QR code to buymeacoffee.com/elbecode"></a>

Flux is free and stays that way. Did it settle an argument about the Wi-Fi, and you feel like saying thanks? Then [buy us a coffee](https://buymeacoffee.com/elbecode). Fluxi only drinks water anyway.

<br clear="right">

<div align="center">

<sub>© 2026 Christian ([elbecode.dev](https://www.elbecode.dev)) · [GPL-3.0](LICENSE): you may use, change and share it. If you share a modified version, it stays open under the same license.</sub>

</div>
