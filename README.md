# Gamified Quiz Generator - Complete Documentation

## 📚 Table of Contents
1. [Overview](#overview)
2. [Application Flow](#application-flow)
3. [Title & Badge System](#title--badge-system)
4. [Game Mechanics](#game-mechanics)
5. [Database Structure](#database-structure)
6. [API Endpoints](#api-endpoints)
7. [Setup Instructions](#setup-instructions)

---

## 🎮 Overview

This is a **gamified quiz application** built with:
- **Backend**: FastAPI (Python)
- **Database**: MySQL
- **Frontend**: Vanilla HTML, CSS, and JavaScript

The application gamifies learning through a world-based quiz system where players unlock worlds with coins and dungeons with XP points.

---

## 🔄 Application Flow

### 1. **Authentication**
- User signs up or logs in
- New users start with **1000 coins** and **1000 XP points**
- User session is stored in `localStorage`

### 2. **Home Page (Worlds)**
- Displays all available worlds (Space, Geography, Plants, Animals, Water)
- Each world shows:
  - World name
  - Coin cost required to unlock
  - Lock/unlock status
- Players can unlock worlds by spending coins
- Once unlocked, players can enter to see dungeons

### 3. **Dungeons Page**
- Shows all dungeons within a selected world
- Each dungeon displays:
  - Dungeon name
  - XP points required to unlock
  - Lock/unlock status
- Players unlock dungeons by spending XP points
- Once unlocked, players can enter to play the quiz

### 4. **Quiz Page**
- Displays 10 random questions from the dungeon
- Each question has 4 multiple-choice options
- Players have 20 seconds per question
- Lifelines available:
  - **50-50**: Removes 2 wrong options
  - **Ask Expert**: Shows a helpful hint
  - **Ask Audience**: Shows poll results with percentages
  - **Change Question**: Skip current question (once per quiz)

### 5. **Quiz Completion**
- Shows results:
  - Correct answers count
  - Coins earned
  - XP points gained
- Button to return to dungeons page

---

## 🏆 Title & Badge System

### How Titles Work

Titles are **automatically assigned** based on your total XP points. The system uses a tier-based approach:

#### Title Tiers

| Title | Minimum XP Required | Description |
|-------|-------------------|-------------|
| **Novice Seeker** | 0 XP | Starting title for all new players |
| **Realm Explorer** | 800 XP | Unlocked after gaining 800 XP |
| **Lore Vanguard** | 2000 XP | Unlocked after gaining 2000 XP |
| **Master of Realities** | 3500 XP | Unlocked after gaining 3500 XP |

### How It's Calculated

The title system is implemented in `game.js`:

```javascript
const TITLES = [
  { name: 'Novice Seeker', minXP: 0 },
  { name: 'Realm Explorer', minXP: 800 },
  { name: 'Lore Vanguard', minXP: 2000 },
  { name: 'Master of Realities', minXP: 3500 }
];

function getTitleForXP(xp) {
  return TITLES.filter(t => xp >= t.minXP).pop().name;
}
```

**How it works:**
1. The function filters all titles where your XP is greater than or equal to the minimum XP
2. It takes the last (highest) title you qualify for
3. That becomes your current title

**Example:**
- If you have 500 XP → You get "Novice Seeker" (only qualify for 0+)
- If you have 1000 XP → You get "Realm Explorer" (qualify for 0+ and 800+)
- If you have 2500 XP → You get "Lore Vanguard" (qualify for 0+, 800+, and 2000+)
- If you have 4000 XP → You get "Master of Realities" (qualify for all)

### XP Progress Bar

The progress bar on the home page shows your progress toward the **next title**:

- **Current Title**: The highest title you've unlocked
- **Next Title**: The next title you're working toward
- **Progress**: Calculated as `(Current XP - Current Title Min) / (Next Title Min - Current Title Min) × 100%`

**Example:**
- You have 1200 XP
- Current title: "Realm Explorer" (min 800 XP)
- Next title: "Lore Vanguard" (min 2000 XP)
- Progress: `(1200 - 800) / (2000 - 800) = 400 / 1200 = 33.3%`

### Where Titles Are Displayed

1. **Home Page**: Below "Welcome, [Name]" - shows "Title: [Your Title]"
2. **Dungeons Page**: Same location
3. **Quiz Page**: In the top bar showing player info

---

## 🎯 Game Mechanics

### Earning XP and Coins

#### XP Points
- **Correct Answer**: +5 XP
- **Wrong Answer**: -3 XP (minimum 0)
- **Net XP per quiz**: `(Correct × 5) - (Wrong × 3)`

#### Coins
- **Correct Answer**: +10 coins
- **Wrong Answer**: 0 coins
- **Total coins per quiz**: `Correct × 10`

### Unlocking Worlds

- Each world has a **coin cost** (default: 100 coins)
- To unlock:
  1. Click "Unlock World" button
  2. System checks if you have enough coins
  3. If yes: Coins are deducted, world is unlocked
  4. If no: Button is disabled
- Once unlocked, the badge changes to "✓ Unlocked" (green)

### Unlocking Dungeons

- Each dungeon has an **XP requirement** (varies: 150-650 XP)
- To unlock:
  1. World must be unlocked first
  2. Click "Unlock Dungeon" button
  3. System checks if you have enough XP
  4. If yes: XP is deducted, dungeon is unlocked
  5. If no: Button is disabled
- Once unlocked, the badge changes to "✓ Unlocked" (green)

### Quiz Mechanics

- **10 Questions**: Randomly selected from all questions in the dungeon
- **20 Seconds**: Time limit per question
- **Auto-submit**: If time runs out, answer is marked as wrong
- **Immediate Feedback**: Shows correct/wrong after answering
- **Progress Bar**: Shows question progress (Q 1/10, Q 2/10, etc.)

### Lifelines

1. **50-50** (Once per quiz)
   - Randomly removes 2 wrong options
   - Correct answer always remains
   - Visual: Disabled options become grayed out

2. **Ask Expert** (Once per quiz)
   - Shows a helpful hint in a modal
   - Hints are randomly selected from a pool
   - Example: "Think carefully about the core concept."

3. **Ask Audience** (Once per quiz)
   - Shows poll results with percentages
   - Correct answer gets 60-80% of votes
   - Wrong answers share the remaining percentage
   - Displayed in a modal with progress bars

4. **Change Question** (Once per quiz)
   - Skips current question
   - Question is moved to the end of the quiz
   - You'll see it again at the end

---

## 🗄️ Database Structure

### Core Tables

#### `users`
- `user_id` (Primary Key)
- `name` (User's display name)
- `email` (Unique, for login)
- `password` (Plain text - for demo purposes)

#### `user_stats`
- `stats_id` (Primary Key)
- `user_id` (Foreign Key → users)
- `coins` (Default: 1000)
- `xp_points` (Default: 1000)
- `no_correct_answer`
- `no_wrong_answer`
- `total_questions`

#### `worlds`
- `world_id` (Primary Key)
- `world_name` (e.g., "Space", "Geography")

#### `world_requirements`
- `world_id` (Primary Key, Foreign Key → worlds)
- `coin_cost` (Default: 100)

#### `dungeons`
- `dungeon_id` (Primary Key)
- `world_id` (Foreign Key → worlds)
- `dungeon_name`

#### `dungeon_requirements`
- `dungeon_id` (Primary Key, Foreign Key → dungeons)
- `world_id` (Foreign Key → worlds)
- `xp_required` (Varies: 150-650)

#### `questions`
- `question_no` (Primary Key)
- `question` (Question text)
- `op1`, `op2`, `op3`, `op4` (Options)
- `correct_op` (ENUM: 'op1', 'op2', 'op3', 'op4')

#### `dungeon_questions`
- `dq_id` (Primary Key)
- `world_id` (Foreign Key → worlds)
- `dungeon_id` (Foreign Key → dungeons)
- `question_no` (Foreign Key → questions)

#### `user_world_unlocks`
- `unlock_id` (Primary Key)
- `user_id` (Foreign Key → users)
- `world_id` (Foreign Key → worlds)
- `unlocked_at` (Timestamp)

#### `user_dungeon_unlocks`
- `unlock_id` (Primary Key)
- `user_id` (Foreign Key → users)
- `dungeon_id` (Foreign Key → dungeons)
- `world_id` (Foreign Key → worlds)
- `unlocked_at` (Timestamp)

---

## 🔌 API Endpoints

### Authentication
- `POST /api/signup` - Create new account
- `POST /api/login` - Login user

### Profile & Worlds
- `GET /api/profile?user_id={id}` - Get user profile and stats
- `GET /api/worlds?user_id={id}` - Get all worlds with unlock status
- `GET /api/dungeons?world_id={id}&user_id={id}` - Get dungeons for a world

### Unlocking
- `POST /api/unlock-world` - Unlock a world (deducts coins)
- `POST /api/unlock-dungeon` - Unlock a dungeon (deducts XP)

### Quiz
- `POST /api/questions` - Get 10 random questions for a dungeon
- `POST /api/submit-quiz` - Submit quiz results (updates XP and coins)

---

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8+
- MySQL Server
- Web browser

### Backend Setup

1. **Install Python dependencies:**
```bash
cd Backend
pip install -r requirements.txt
```

2. **Configure database:**
   - Update `DB_HOST`, `DB_USER`, `DB_PASSWORD` in `Backend/main.py`
   - Create database using `db_structure.txt`:
```bash
mysql -u root -p < db_structure.txt
```

3. **Start the server:**
```bash
cd Backend
python main.py
```
Server runs on `http://localhost:8000`

### Frontend Setup

1. **Open the application:**
   - Simply open `auth.html` in a web browser
   - Or use a local server (e.g., `python -m http.server`)

2. **Configure API URL:**
   - Update `API_BASE_URL` in `api.js` if needed (default: `http://localhost:8000`)

### First Time Setup

1. Start the backend server
2. Open `auth.html` in your browser
3. Create a new account
4. You'll start with 1000 coins and 1000 XP
5. Begin unlocking worlds and playing quizzes!

---

## 📝 Key Features

✅ **Gamified Progression**: Unlock worlds with coins, dungeons with XP  
✅ **Title System**: Earn titles based on XP milestones  
✅ **Lifelines**: 50-50, Ask Expert, Ask Audience, Change Question  
✅ **Real-time Updates**: Coins and XP update immediately after quizzes  
✅ **Progress Tracking**: Visual progress bars and statistics  
✅ **Clean UI**: Modern, responsive design with smooth animations  

---

## 🎨 File Structure

```
gamified_quizz_generator-main/
├── Backend/
│   ├── main.py              # FastAPI backend server
│   ├── DataBase.py          # Database connection utilities
│   └── requirements.txt     # Python dependencies
├── auth.html                # Login/Signup page
├── quiz2.html              # Home page (Worlds)
├── dungeons.html           # Dungeons page
├── quiz3.html              # Quiz page
├── api.js                  # API client functions
├── game.js                 # Game utilities (titles, formatting)
├── db_structure.txt        # Database schema and seed data
└── README.md               # This file
```

---

## 🔧 Customization

### Changing Title Thresholds

Edit `game.js`:
```javascript
const TITLES = [
  { name: 'Your Title 1', minXP: 0 },
  { name: 'Your Title 2', minXP: 1000 },
  // Add more titles...
];
```

### Changing XP/Coin Rewards

Edit `Backend/main.py` in the `submit_quiz` function:
```python
xp_change = (data.correct_answers * 5) - (data.wrong_answers * 3)
coin_change = data.correct_answers * 10
```

### Changing World/Dungeon Costs

Update the `INSERT` statements in `db_structure.txt`:
```sql
INSERT INTO world_requirements (world_id, coin_cost) VALUES
(1, 200),  -- Change 100 to 200, etc.
```

---

## 📞 Support

For issues or questions, check:
- Database connection issues → Verify MySQL credentials in `Backend/main.py`
- API errors → Check browser console and backend logs
- Questions not loading → Verify questions are inserted in database

---

**Happy Quizzing! 🎉**

