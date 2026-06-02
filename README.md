# ⚕ BMI Calculator Pro

A sleek, modern **Body Mass Index (BMI) Calculator** with a premium dark UI, animated gauge, trend charts, and personalised health insights — available as both a **web app** and a **desktop app**.

[![Live Demo](https://img.shields.io/badge/🌐%20Live%20Demo-bmi--kp.vercel.app-6366F1?style=for-the-badge)](https://bmi-kp.vercel.app/)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-informational?style=flat-square)
![Matplotlib](https://img.shields.io/badge/Charts-Matplotlib-orange?style=flat-square&logo=matplotlib)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Vercel](https://img.shields.io/badge/Deployed%20on-Vercel-black?style=flat-square&logo=vercel)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## 🌐 Live Demo

👉 **[https://bmi-kp.vercel.app/](https://bmi-kp.vercel.app/)**

> Try it instantly in your browser — no installation needed!

---

## ✨ Features

| Feature | Details |
|---|---|
| 🎨 **Premium Dark UI** | Deep layered dark theme with indigo/violet accent palette |
| ⚡ **Animated Gauge** | Smooth 60fps half-ring needle animation |
| 👤 **Multi-User Profiles** | Save and switch between multiple user profiles |
| 📊 **BMI Trend Chart** | Historical trend with color-coded health zone bands |
| 💡 **Personalised Insights** | Tailored tips and healthy weight range calculation |
| 📋 **History Table** | Alternating rows with category color-coding |
| 🔄 **Metric & Imperial** | Toggle between kg/cm and lbs/inches |
| 💾 **Persistent Storage** | SQLite database stores all records locally |

---

## 📸 Screenshots

> The app opens with a modern dark interface. Enter your name, weight, and height, then hit **Calculate BMI** to see your result, animated gauge, and personalised insights.

**Three tabs available:**
- 📋 **History** — every past record for the selected user
- 📈 **BMI Trend** — line chart with health zone fills
- 💡 **Insights** — healthy weight range, goal gap, and action tips

---

## 🚀 Getting Started

### Prerequisites

- Python **3.10** or higher
- pip

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/KARANSINH-BAPU/BMI-CALCULATOR.git
   cd BMI-CALCULATOR
   ```

2. **Install dependencies**
   ```bash
   pip install matplotlib
   ```
   > Tkinter and SQLite are included with standard Python installations.

3. **Run the app**
   ```bash
   python bmi_calculator.py
   ```

---

## 🛠 How It Works

### BMI Formula
```
BMI = weight (kg) / height (m)²
```

### Categories
| BMI Range | Category | Colour |
|---|---|---|
| < 18.5 | Underweight | 🔵 Blue |
| 18.5 – 24.9 | Normal Weight | 🟢 Green |
| 25.0 – 29.9 | Overweight | 🟡 Amber |
| ≥ 30.0 | Obese | 🔴 Red |

### Data Storage
All records are saved locally in `bmi_data.db` (SQLite). No data is sent anywhere.

```
bmi_data.db
├── users        (id, name)
└── bmi_records  (id, user_id, weight, height, bmi, category, date)
```

---

## 📁 Project Structure

```
bmi-calculator-pro/
├── bmi_calculator.py   # Main application
├── bmi_data.db         # SQLite database (auto-created on first run)
├── README.md           # This file
├── .gitignore          # Git ignore rules
└── requirements.txt    # Python dependencies
```

---

## 📦 Dependencies

| Package | Version | Purpose |
|---|---|---|
| `matplotlib` | ≥ 3.5 | BMI trend charts |
| `tkinter` | built-in | GUI framework |
| `sqlite3` | built-in | Local data storage |

Install all at once:
```bash
pip install -r requirements.txt
```

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the project
2. Create your feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

Made with ❤️ using Python & Tkinter.

🔗 GitHub: [KARANSINH-BAPU](https://github.com/KARANSINH-BAPU)
🌐 Live App: [bmi-kp.vercel.app](https://bmi-kp.vercel.app/)

---

> **Disclaimer:** This tool is for informational purposes only and does not constitute medical advice. Always consult a qualified healthcare professional for health-related decisions.
