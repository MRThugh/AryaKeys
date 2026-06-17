# ⌨️ AryaKeys (v2.0)

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-1f6feb?style=for-the-badge)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-success?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-2.0-red?style=for-the-badge)
![Open Source](https://img.shields.io/badge/Open%20Source-Yes-brightgreen?style=for-the-badge)

A clean, modern, and smooth typing test application inspired by MonkeyType — built with Python and CustomTkinter.

</div>

---

## 🚀 About The Project

**AryaKeys v2** is a fast, minimal, and beautifully designed desktop typing test app that tracks your typing performance in real-time. 

This major update introduces professional-grade typing test features including a custom, zero-dependency WPM trend graph, a dynamic pause system based on window focus, and an distraction-free focus mode that hides UI selectors during the test.

Built with clean architecture and performance optimizations in mind.

---

## ✨ Features (What's New in v2.0)

- 📈 **Custom Canvas WPM Chart**: A lightweight, native Tkinter-based line chart that dynamically plots your typing consistency at the end of every test. Features auto-scaling axis ranges to keep visualizations clean.
- ⏸ **Smart Focus & Pause System**: Automatically pauses the timer, halts caret blinking, and displays a "Pause" screen if you click away or change windows during a test. Focus is restored instantly upon clicking the screen.
- 👁 **Distraction-Free Mode**: Configuration selectors and sub-elements automatically disappear once you begin typing, leaving a pristine, high-focus interface.
- ⚡ **Real-time WPM & Accuracy Metrics**: Improved WPM calculation that ignores sudden initial spikes for precise real-time performance evaluation.
- 🎯 **Accurate Keystroke & Error Tracking**: Tracks total keystrokes, correct characters, and exact errors.
- ⏱ **Time-based Tests**: Configurable thresholds (15 / 30 / 60 seconds).
- 📝 **Word-based Tests**: Configurable thresholds (10 / 25 / 50 words) with robust completion checks that handle Backspace recovery seamlessly.
- 💾 **Automatic local JSON history saving**: Trims entries automatically to 500 records and features robust recovery in case of file corruption.
- 🎨 **Per-character highlighting**: Distinct colors for correct, incorrect, and untyped text characters.
- ✨ **Layer-Raised Blinking Caret**: Caret priority is raised over character color styles and stays beautifully locked onto the last character upon reaching the end of the text.
- 🔁 **Instant Restart**: Fast restart utilizing `<Tab>` (at any time, without losing widget focus) or `<Ctrl + R>`.

---

## 🏗 Architecture

The project follows a modular structure:

- **TextProvider** → Supplies lowercase word arrays and common quote lists.
- **TypingEngine** → Processes key triggers, cursor coordinates, and character state checks.
- **StatsTracker** → Tracks metrics, records chronological WPM points, and calculates pauses/active durations.
- **HistoryManager** → Safely persists and loads JSON log history while preventing file corruptions.
- **AryaKeysApp (GUI)** → Coordinates rendering, custom canvas line-graphs, animations, and focus layouts.

---

## 📦 Installation

Clone the repository:

```bash
git clone https://github.com/MRThugh/AryaKeys.git
cd AryaKeys
```

Install dependencies:

```bash
pip install customtkinter
```

Run the application:

```bash
python main.py
```

---

## 📊 How WPM Is Calculated

AryaKeys follows the standard formula:

\[
WPM = \frac{(\text{Correct Characters} / 5)}{\text{Elapsed Minutes}}
\]

Accuracy:

\[
Accuracy = \frac{\text{Correct Characters}}{\text{Total Typed Characters}} \times 100
\]

---

## 📁 Project Structure

```
AryaKeys/
│
├── main.py                 # Main Application containing UI & State
├── aryakeys_history.json   # Auto-created (JSON results storage)
└── README.md               # Documentation
```

---

## 📝 Example Saved Result (v2.0)

```json
{
    "timestamp": "2026-06-17T15:32:10.123456",
    "wpm": 78,
    "accuracy": 97,
    "errors": 4,
    "keystrokes": 315,
    "mode": "time 30",
    "wpm_history": [
        [1.02, 60],
        [2.04, 68],
        [3.06, 75],
        [4.08, 78]
    ]
}
```

---

## 🌍 Open Source

This project is **open source** and open to contributions.

Feel free to:
- Fork the project
- Submit pull requests
- Suggest improvements
- Add new features

Contributions are always welcome ❤️

---

## 📜 License

This project is licensed under the **MIT License**.

You are free to use, modify, distribute, and build upon this software, provided that the original license is included.

See the `LICENSE` file for details.

---

## 👨‍💻 Author

**Ali Kamrani**  
GitHub: https://github.com/MRThugh

---

<div align="center">

⭐ If you like this project, consider giving it a star!

</div>
```
