# 🐦 Enhanced Flappy Bird

A professional, feature-rich Flappy Bird clone built with **Python** and **Pygame**. This version includes modern gameplay mechanics, visual polish, and performance optimizations.

---

## 🚀 Features

### 🎮 Gameplay Enhancements
*   **🏆 Persistence High Score**: Your best score is automatically saved and tracked across sessions.
*   **📈 Dynamic Difficulty**: The game speed increases every 5 points, keeping you on your toes!
*   **🌙 Day/Night Cycle**: The environment transitions between day and night every 10 points for a dynamic experience.
*   **🎯 Precision Collisions**: Uses `pygame.Rect` for reliable and fair hit detection.

### ✨ Visual & Audio Polish
*   **🐦 Bird Tilting**: Realistic bird rotation logic—tilts up when flapping and down when falling.
*   **🔇 Sound Controls**: Press **'M'** at any time to toggle sound on/off.
*   **💀 Game Over Screen**: A dedicated screen to view your final score and celebrate new records.

---

## 🕹️ Controls

| Action | Key |
| :--- | :--- |
| **Flap / Start** | `SPACE` or `UP ARROW` |
| **Toggle Mute** | `M` |
| **Quit Game** | `ESC` |

---

## 🛠️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Rahul132003/Flappy-Bird.git
   cd Flappy-Bird
   ```

2. **Install Pygame:**
   ```bash
   pip install pygame
   ```

3. **Run the game:**
   ```bash
   python bird.py
   ```

---

## 📂 Project Structure
*   `bird.py`: The main game logic and entry point.
*   `gallery/`: Contains all sprites (images) and audio files.
*   `highscore.txt`: (Auto-generated) Stores your record score.
*   `.gitignore`: Keeps the repository clean by ignoring temporary files.

---

## 📜 License
This project is for educational purposes. Feel free to fork and enhance it!
