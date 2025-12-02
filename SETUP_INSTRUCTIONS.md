# Setup Instructions for Gamified Quiz Generator

## Backend Setup

### 1. Install Python Dependencies

```bash
cd Backend
pip install -r requirements.txt
```

### 2. Database Setup

1. Make sure MySQL is running on your system
2. Update database credentials in `Backend/main.py` if needed:
   - `DB_HOST` (default: "localhost")
   - `DB_USER` (default: "root")
   - `DB_PASSWORD` (default: "Eternal_Flame")
   - `DB_NAME` (default: "quiz_game")

3. Run the database structure file:
   ```bash
   mysql -u root -p < db_structure.txt
   ```

**Note:** No need to add API key column anymore - authentication is simplified!

### 3. Start the Backend Server

```bash
cd Backend
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## Frontend Setup

### 1. Update API Base URL (if needed)

If your backend is running on a different URL, update `api.js`:
```javascript
const API_BASE_URL = 'http://localhost:8000'; // Change this if needed
```

### 2. Open the Application

Simply open `index.html` in your browser, or serve it using a local server:

```bash
# Using Python
python -m http.server 8080

# Using Node.js
npx http-server
```

Then navigate to `http://localhost:8080` (or the port you chose)

## API Endpoints

### Authentication (Simple - No API Keys!)
- `POST /api/signup` - Create new account (returns user_id, gives 2000 XP by default)
- `POST /api/login` - Login with email/password (returns user_id)

### Quiz
- `POST /api/questions` - Get 10 random questions (requires user_id in body)
- `POST /api/submit-quiz` - Submit quiz results (requires user_id in body)

### Profile
- `GET /api/profile?user_id={id}` - Get user profile
- `GET /api/worlds` - Get list of worlds

## How It Works (Simplified!)

1. **Signup/Login**: User creates account or logs in, receives `user_id`
2. **User ID Storage**: `user_id` is stored in browser localStorage
3. **Quiz Flow**:
   - User selects a world
   - Frontend sends `user_id` in request body to get questions
   - User answers questions with lifelines
   - Results are submitted with `user_id` in request body
   - Backend calculates points: +100 per correct, -30 per wrong
   - If 10+ correct answers, user levels up
4. **Progress Tracking**: All progress is stored in MySQL database

## Authentication Details

- **No password hashing** - Passwords stored as plain text (simple for development)
- **No API keys** - Just `user_id` stored in localStorage
- **New users get 2000 XP** automatically on signup

## Database Structure

- `users` - User accounts (password stored as plain text)
- `worlds` - Available quiz worlds
- `questions` - Question bank
- `world_levels` - Links questions to worlds/levels
- `user_world_progress` - Tracks user progress per world/level
- `user_profile` - User XP (starts at 2000), badges, etc.

## Notes

- Each quiz session returns exactly 10 questions (randomly selected)
- Level up occurs when user answers 10+ questions correctly in a quiz
- Wrong answers deduct 30 points each
- Correct answers award 100 points each
- New users automatically get 2000 XP on signup
