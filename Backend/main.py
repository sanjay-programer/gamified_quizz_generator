from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import mysql.connector
from mysql.connector import Error
import random

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Database config
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "Eternal_Flame"
DB_NAME = "gamified_quiz"

def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        if conn.is_connected():
            return conn
        else:
            raise Exception("Database connection failed")
    except Error as e:
        raise Exception(f"MySQL Connection Error: {str(e)}")


def fetch_user_stats(cursor, user_id: int):
    cursor.execute(
        "SELECT coins, xp_points, no_correct_answer, no_wrong_answer, total_questions FROM user_stats WHERE user_id = %s",
        (user_id,)
    )
    stats = cursor.fetchone()
    if not stats:
        raise HTTPException(status_code=404, detail="User stats not found")
    return stats


def get_world_coin_cost(cursor, world_id: int) -> int:
    cursor.execute("SELECT coin_cost FROM world_requirements WHERE world_id = %s", (world_id,))
    row = cursor.fetchone()
    return row["coin_cost"] if row and row.get("coin_cost") is not None else 0


def get_dungeon_xp_requirement(cursor, world_id: int, dungeon_id: int) -> int:
    cursor.execute(
        "SELECT xp_required FROM dungeon_requirements WHERE world_id = %s AND dungeon_id = %s",
        (world_id, dungeon_id)
    )
    row = cursor.fetchone()
    return row["xp_required"] if row and row.get("xp_required") is not None else 0

# Models
class SignupModel(BaseModel):
    user_name: str  # frontend sends user_name, we store it in DB column `name`
    email: str
    password: str

class LoginModel(BaseModel):
    email: str
    password: str

class QuestionRequest(BaseModel):
    user_id: int
    world_id: int
    dungeon_id: int

class QuizResultModel(BaseModel):
    user_id: int
    world_id: int
    dungeon_id: int
    correct_answers: int
    wrong_answers: int
    total_questions: int

class UnlockWorldModel(BaseModel):
    user_id: int
    world_id: int

class UnlockDungeonModel(BaseModel):
    user_id: int
    world_id: int
    dungeon_id: int

# Signup endpoint
@app.post("/api/signup")
async def signup(data: SignupModel):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Check if email exists
        cursor.execute("SELECT user_id FROM users WHERE email = %s", (data.email,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Insert user (password stored as plain text - no hashing)
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (data.user_name, data.email, data.password)
        )
        user_id = cursor.lastrowid
        
        # Create initial stats for player
        cursor.execute(
            "INSERT INTO user_stats (user_id, coins, xp_points) VALUES (%s, %s, %s)",
            (user_id, 1000, 1000)
        )
        
        conn.commit()
        
        return {
            "success": True,
            "user_id": user_id,
            "message": "Account created successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

# Login endpoint
@app.post("/api/login")
async def login(data: LoginModel):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Check email and password (plain text comparison - no hashing)
        cursor.execute(
            "SELECT user_id, name AS user_name FROM users WHERE email = %s AND password = %s",
            (data.email, data.password)
        )
        user = cursor.fetchone()
        
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        return {
            "success": True,
            "user_id": user['user_id'],
            "user_name": user['user_name'],
            "message": "Login successful"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

def record_asked_questions(cursor, user_id: int, world_id: int, dungeon_id: int, question_nos: list):
    if not question_nos:
        return
    params = [(user_id, world_id, dungeon_id, qn) for qn in question_nos]
    cursor.executemany(
        "INSERT INTO user_question_history (user_id, world_id, dungeon_id, question_no) VALUES (%s, %s, %s, %s)",
        params
    )

# Get questions endpoint (10 random questions per world/level)
@app.post("/api/questions")
async def get_questions(data: QuestionRequest):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Verify user exists
        cursor.execute("SELECT user_id FROM users WHERE user_id = %s", (data.user_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=401, detail="Invalid user_id")

        # Ensure world and dungeon relationship exists
        cursor.execute(
            "SELECT dungeon_id FROM dungeons WHERE dungeon_id = %s AND world_id = %s",
            (data.dungeon_id, data.world_id)
        )
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Dungeon not found for this world")

        # Check if world is unlocked
        cursor.execute(
            "SELECT unlock_id FROM user_world_unlocks WHERE user_id = %s AND world_id = %s",
            (data.user_id, data.world_id)
        )
        world_unlocked = cursor.fetchone()
        if not world_unlocked:
            raise HTTPException(status_code=403, detail="World is locked. Unlock it first by spending coins.")

        # Check if dungeon is unlocked
        cursor.execute(
            "SELECT unlock_id FROM user_dungeon_unlocks WHERE user_id = %s AND dungeon_id = %s",
            (data.user_id, data.dungeon_id)
        )
        dungeon_unlocked = cursor.fetchone()
        if not dungeon_unlocked:
            raise HTTPException(status_code=403, detail="Dungeon is locked. Unlock it first by spending XP points.")
        
        # Fetch all questions for this dungeon
        cursor.execute(""" 
            SELECT q.question_no, q.question, q.op1, q.op2, q.op3, q.op4, q.correct_op
            FROM dungeon_questions dq
            INNER JOIN questions q ON dq.question_no = q.question_no
            WHERE dq.world_id = %s AND dq.dungeon_id = %s
        """, (data.world_id, data.dungeon_id))
        
        all_questions = cursor.fetchall()
        
        if not all_questions:
            raise HTTPException(status_code=404, detail="No questions configured for this dungeon")
        
        # Get history of asked questions for this user/world/dungeon
        cursor.execute("""
            SELECT question_no FROM user_question_history
            WHERE user_id = %s AND world_id = %s AND dungeon_id = %s
        """, (data.user_id, data.world_id, data.dungeon_id))
        asked_rows = cursor.fetchall()
        asked_qnos = {r['question_no'] for r in asked_rows} if asked_rows else set()

        # Prepare candidate questions excluding asked ones
        candidates = [q for q in all_questions if q['question_no'] not in asked_qnos]

        # If not enough candidates remain, reset history for this dungeon for the user (to allow reuse)
        DESIRED = 10
        if len(candidates) < DESIRED:
            # If there were zero candidates, clear history for this user/world/dungeon and reuse full pool
            if len(candidates) == 0 and len(all_questions) > 0:
                cursor.execute(""" 
                    DELETE FROM user_question_history
                    WHERE user_id = %s AND world_id = %s AND dungeon_id = %s
                """, (data.user_id, data.world_id, data.dungeon_id))
                conn.commit()  # commit deletion before re-querying
                candidates = all_questions.copy()

        # Randomly select up to DESIRED questions
        if len(candidates) > DESIRED:
            selected = random.sample(candidates, DESIRED)
        else:
            selected = candidates.copy()

        # Record selected question_nos in history
        selected_qnos = [q['question_no'] for q in selected]
        record_asked_questions(cursor, data.user_id, data.world_id, data.dungeon_id, selected_qnos)
        conn.commit()

        # Format questions for response
        answer_map = {'op1': 0, 'op2': 1, 'op3': 2, 'op4': 3}
        formatted_questions = []
        for q in selected:
            options = [q['op1'], q['op2'], q['op3'], q['op4']]
            answer_key = q['correct_op']
            formatted_questions.append({
                "question_no": q['question_no'],
                "question": q['question'],
                "options": options,
                "answer_index": answer_map.get(answer_key, 0)
            })
        
        return {
            "success": True,
            "questions": formatted_questions,
            "total": len(formatted_questions)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

# Submit quiz results endpoint
@app.post("/api/submit-quiz")
async def submit_quiz(data: QuizResultModel):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Verify user exists
        cursor.execute("SELECT user_id FROM users WHERE user_id = %s", (data.user_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=401, detail="Invalid user_id")

        stats = fetch_user_stats(cursor, data.user_id)
        xp_change = (data.correct_answers * 5) - (data.wrong_answers * 3)
        coin_change = data.correct_answers * 10

        new_xp = max(0, stats["xp_points"] + xp_change)
        new_coins = max(0, stats["coins"] + coin_change)

        cursor.execute("""
            UPDATE user_stats
            SET xp_points = %s,
                coins = %s,
                no_correct_answer = no_correct_answer + %s,
                no_wrong_answer = no_wrong_answer + %s,
                total_questions = total_questions + %s
            WHERE user_id = %s
        """, (new_xp, new_coins, data.correct_answers, data.wrong_answers, data.total_questions, data.user_id))

        conn.commit()
        
        return {
            "success": True,
            "xp_change": xp_change,
            "coin_change": coin_change,
            "new_stats": {
                "coins": new_coins,
                "xp_points": new_xp
            },
            "message": "Quiz results saved successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

# Get user profile endpoint
@app.get("/api/profile")
async def get_profile(user_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT 
                u.user_id, 
                u.name AS user_name, 
                u.email,
                COALESCE(us.coins, 0) AS coins,
                COALESCE(us.xp_points, 0) AS xp_points,
                COALESCE(us.no_correct_answer, 0) AS no_correct_answer,
                COALESCE(us.no_wrong_answer, 0) AS no_wrong_answer,
                COALESCE(us.total_questions, 0) AS total_questions
            FROM users u
            LEFT JOIN user_stats us ON u.user_id = us.user_id
            WHERE u.user_id = %s
        """, (user_id,))
        
        profile = cursor.fetchone()
        if not profile:
            raise HTTPException(status_code=404, detail="User not found")
        
        profile["badges"] = ""
        return {
            "success": True,
            "profile": profile
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

# Get worlds endpoint
@app.get("/api/worlds")
async def get_worlds(user_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT 
                w.world_id, 
                w.world_name,
                COALESCE(wr.coin_cost, 0) AS coin_cost,
                CASE WHEN uwu.unlock_id IS NOT NULL THEN 1 ELSE 0 END AS is_unlocked
            FROM worlds w
            LEFT JOIN world_requirements wr ON w.world_id = wr.world_id
            LEFT JOIN user_world_unlocks uwu ON w.world_id = uwu.world_id AND uwu.user_id = %s
            ORDER BY w.world_id
        """, (user_id,))
        worlds = cursor.fetchall()
        return {
            "success": True,
            "worlds": worlds
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


@app.get("/api/dungeons")
async def get_dungeons(world_id: int, user_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT 
                d.dungeon_id,
                d.dungeon_name,
                COALESCE(dr.xp_required, 0) AS xp_required,
                CASE WHEN udu.unlock_id IS NOT NULL THEN 1 ELSE 0 END AS is_unlocked
            FROM dungeons d
            LEFT JOIN dungeon_requirements dr ON d.dungeon_id = dr.dungeon_id
            LEFT JOIN user_dungeon_unlocks udu ON d.dungeon_id = udu.dungeon_id AND udu.user_id = %s
            WHERE d.world_id = %s
            ORDER BY d.dungeon_id
        """, (user_id, world_id))
        dungeons = cursor.fetchall()
        return {
            "success": True,
            "dungeons": dungeons
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

# Unlock world endpoint
@app.post("/api/unlock-world")
async def unlock_world(data: UnlockWorldModel):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Verify user exists
        cursor.execute("SELECT user_id FROM users WHERE user_id = %s", (data.user_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=401, detail="Invalid user_id")

        # Check if already unlocked
        cursor.execute(
            "SELECT unlock_id FROM user_world_unlocks WHERE user_id = %s AND world_id = %s",
            (data.user_id, data.world_id)
        )
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="World is already unlocked")

        # Get coin cost and user stats
        stats = fetch_user_stats(cursor, data.user_id)
        coin_cost = get_world_coin_cost(cursor, data.world_id)

        if stats["coins"] < coin_cost:
            raise HTTPException(status_code=403, detail=f"Not enough coins. You need {coin_cost} coins but have {stats['coins']}")

        # Deduct coins and unlock world
        new_coins = stats["coins"] - coin_cost
        cursor.execute(
            "UPDATE user_stats SET coins = %s WHERE user_id = %s",
            (new_coins, data.user_id)
        )
        cursor.execute(
            "INSERT INTO user_world_unlocks (user_id, world_id) VALUES (%s, %s)",
            (data.user_id, data.world_id)
        )

        conn.commit()

        return {
            "success": True,
            "coins_spent": coin_cost,
            "remaining_coins": new_coins,
            "message": "World unlocked successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

# Unlock dungeon endpoint
@app.post("/api/unlock-dungeon")
async def unlock_dungeon(data: UnlockDungeonModel):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Verify user exists
        cursor.execute("SELECT user_id FROM users WHERE user_id = %s", (data.user_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=401, detail="Invalid user_id")

        # Check if world is unlocked first
        cursor.execute(
            "SELECT unlock_id FROM user_world_unlocks WHERE user_id = %s AND world_id = %s",
            (data.user_id, data.world_id)
        )
        if not cursor.fetchone():
            raise HTTPException(status_code=403, detail="World must be unlocked first")

        # Check if already unlocked
        cursor.execute(
            "SELECT unlock_id FROM user_dungeon_unlocks WHERE user_id = %s AND dungeon_id = %s",
            (data.user_id, data.dungeon_id)
        )
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Dungeon is already unlocked")

        # Get XP requirement and user stats
        stats = fetch_user_stats(cursor, data.user_id)
        xp_required = get_dungeon_xp_requirement(cursor, data.world_id, data.dungeon_id)

        if stats["xp_points"] < xp_required:
            raise HTTPException(status_code=403, detail=f"Not enough XP. You need {xp_required} XP but have {stats['xp_points']}")

        # Deduct XP and unlock dungeon
        new_xp = stats["xp_points"] - xp_required
        cursor.execute(
            "UPDATE user_stats SET xp_points = %s WHERE user_id = %s",
            (new_xp, data.user_id)
        )
        cursor.execute(
            "INSERT INTO user_dungeon_unlocks (user_id, dungeon_id, world_id) VALUES (%s, %s, %s)",
            (data.user_id, data.dungeon_id, data.world_id)
        )

        conn.commit()

        return {
            "success": True,
            "xp_spent": xp_required,
            "remaining_xp": new_xp,
            "message": "Dungeon unlocked successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


