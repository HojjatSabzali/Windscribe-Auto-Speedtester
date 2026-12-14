# Windscribe Auto Speedtester (Neon Pro)

![Application Screenshot](screenshot.png)

A standalone, feature-rich desktop application built with **PyQt6** that automates testing, qualifying, and monitoring Windscribe VPN servers across multiple protocols, ports, and anti-censorship configurations, with live telemetry, GUI vision catalog syncing, and automatic Excel reporting.

## Introduction

Navigating heavily restricted network environments, such as the internet in Iran, often requires Windscribe subscribers to constantly test various servers across different countries, protocols, ports, and anti-censorship presets to establish a stable and fast connection. Manually checking these combinations is a tedious and time-consuming process.

Originally built as a simple command-line script, **Windscribe Auto Speedtester (Neon Pro)** has evolved into a complete desktop suite. It systematically benchmarks, fast-qualifies, randomly explores, or passively monitors Windscribe connections—automatically recovering from hung CLI states and logging everything cleanly so you can effortlessly identify and connect to the optimal configuration for your network.

## Features

* **Modern Neon Pro Desktop Interface:** Built with PyQt6 featuring a dark cyber-neon theme, custom Windows dark title bar integration, a 3-column resizable workspace (Locations Tree, Mode/Rule Controls & Live Telemetry, and Sortable Results Table), and real-time speed/hold progress bars.
* **Four Specialized Testing & Monitoring Modes:**
  * **Mode 1 — Standard Full Speedtest:** Runs complete sequential Ping, Download, and Upload tests using `speedtest-cli` with real-time throughput monitoring and strict timeouts.
  * **Mode 2 — Fast Smart Qualifier (Green Pass):** Rapidly filters servers using customizable thresholds (Min Download, Min Upload, Max Ping, Hold Duration, and Max Window). As soon as a metric sustains your target for the configured hold time, it highlights the cell in neon green (`QUALIFIED`) and moves on immediately—saving hours of testing time.
  * **Mode 3 — Stability & Drop Monitor:** Supports both a **Passive Live VPN Watcher** (monitors your active Windscribe connection in the background, distinguishing automatic drops from manual user server switches) and an **Active Sequential Test** (measures uptime %, drop count, downtime, and average ping per server).
  * **Mode 4 — Random Explorer:** Shuffles and samples unique Server × Protocol combinations (or unique servers) with zero repeats per run, optionally paired with the Fast Smart Qualifier.
* **Global Server Database & Interactive Location Tree:** Includes 69+ countries (splitting US into East/Central/West and Canada into East/West), locally cached circular country flags, Windscribe-style load rings, live search filtering, sorting by Country (A–Z) or Lowest Ping, and one-click Direct TCP Ping & Load scanning.
* **Persistent Google Gemini Compatibility Tracker (`✨ Gem`):** Dedicated tree column (pre-configured for known restricted regions and toggleable per country or server) to tag and remember which servers open Google Gemini without region-restriction errors (`gemini_memory.json`), complete with a one-click `✨ Gemini` filter button to test only Gemini-compatible locations.
* **Automated Catalog Sync & 2-Pass GUI Vision Scanner (`👁️ Scan`):** Keep your server list accurate via CLI + web sync, or run the built-in **GUI Vision Scanner** (powered by OpenCV, MSS, PyAutoGUI, and RapidOCR) to visually scroll and inspect the Windscribe Desktop app—automatically detecting added, renamed, removed, and under-maintenance (`🚧`) servers and locking maintenance nodes from selection.
* **Full Protocol, Port & Anti-Censorship Matrix:** Test across **WireGuard, IKEv2, UDP, TCP, Stealth, and WStunnel** ports, alongside Anti-Censorship profiles including **AmneziaWG presets (G–K)**, Protocol Tweaks, Server Routing, Large TLS, and Custom SNI.
* **CLI Auto-Recovery Watchdog & Smart Handshake Polling:** Continuously verifies real tunnel states via `windscribe-cli status` to prevent false connection failures. If a broken server causes the Windscribe CLI daemon to freeze past the watchdog timeout, the app automatically kills and relaunches `Windscribe.exe` and resumes the queue seamlessly.
* **Interactive Controls & One-Click Connect:** True **Pause** (suspends the active speedtest process and freezes timers), **Skip**, and **Stop** controls. Double-click any row in the results table (or press **Connect Row**) to immediately connect to that exact Server and Protocol:Port. Smart numeric sorting always keeps `Fail` and `time_out` entries neatly at the bottom.
* **Auto-Excel Export, Rotating Backups & Presets:** Saves results live to `Windscribe_Outputs/windscribe_speedtest_results.xlsx`, maintains up to 50 timestamped Excel backups automatically in `Excel_Backups/`, and lets you save/load all UI settings and selections as JSON presets.

## Prerequisites

To run this application, you need the following installed on your system:

1. **Python 3.10 – 3.13 (Python 3.13 recommended).** *(Note: Stick to Python 3.13 or earlier; newer versions such as Python 3.14+ may not yet be supported by some third-party dependencies like `rapidocr-onnxruntime` / `onnxruntime`.)*
2. **Windscribe Desktop Application** (Installed and logged in to your account).
3. **Git** (Optional, for cloning).

### Crucial System Setup (Windows)

For this application to control Windscribe, the `windscribe-cli` command must be accessible from your terminal. Add the Windscribe installation folder to your system's **PATH** Environment Variable:

1. Find where Windscribe is installed (usually `C:\Program Files\Windscribe` or `C:\Program Files (x86)\Windscribe`).
2. Open Windows Search and type **"Environment Variables"** → Click **"Edit the system environment variables"**.
3. Click **Environment Variables...** at the bottom.
4. Under **System variables**, select the `Path` variable and click **Edit**.
5. Click **New** and paste the path to your Windscribe folder.
6. Click **OK** on all windows and restart your terminal / VS Code.

## Installation

1. Clone this repository or download the source code:
```bash
git clone [https://github.com/HojjatSabzali/Windscribe-Auto-Speedtester.git](https://github.com/HojjatSabzali/Windscribe-Auto-Speedtester.git)
cd Windscribe-Auto-Speedtester
```

2. (Optional but recommended) Create and activate a virtual environment (using Python 3.13):
```bash
py -3.13 -m venv venv
venv\Scripts\activate
```

3. Install the required Python packages:
```bash
pip install -r requirements.txt
```
*(Note: Core dependencies will also auto-install on first launch if missing. Optional packages `opencv-python`, `mss`, `pyautogui`, `numpy`, and `rapidocr-onnxruntime` are only required if you want to use the `👁️ Scan` GUI Vision Scanner.)*

## Usage

Make sure your Windscribe Desktop application is running in the background, then launch the GUI:

```bash
python main.py
```

1. *(Optional)* Click **👁️ Scan** (or **Sync**) on the left panel to update the server catalog directly from your Windscribe Desktop app and automatically detect added, renamed, removed, or under-maintenance (`🚧`) servers.
2. *(Optional)* Click **⟳ Ping & Load** to measure direct TCP latency and server load, then select your desired countries/servers from the **Locations** tree on the left.
3. Pick your testing **Mode** (1–4) and adjust thresholds, protocols, or anti-censorship rules in the center panel.
4. Click **▶ START** and watch live telemetry and color-coded results populate in real time.
5. Double-click any passing row to connect instantly, or click **📊 Excel** / **🗂️ Backups** to view saved reports in `Windscribe_Outputs/`.

## Author's Note on Development Methodology

In the spirit of full transparency, please note that the core Python codebase of this application was generated using Gemini 3.1 Pro. My primary role in this project was focused on high-level system design, logic orchestration via detailed prompting, and rigorous debugging during the execution phases.

## Disclaimer

This project is not affiliated with, maintained, authorized, endorsed, or sponsored by Windscribe. It is an independent automation tool created for personal use and testing purposes.

## License

Copyright © 2026 Hojjat Sabzali

This project is open-source and available under the MIT License.

## Contact

* **Email:** sabzali.hojjat@gmail.com
* **LinkedIn:** https://www.linkedin.com/in/hojjat-sabzali
* **GitHub:** https://github.com/HojjatSabzali/

Project Link: https://github.com/HojjatSabzali/Windscribe-Auto-Speedtester