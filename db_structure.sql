CREATE DATABASE IF NOT EXISTS gamified_quiz;
USE gamified_quiz;

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE worlds (
    world_id INT AUTO_INCREMENT PRIMARY KEY,
    world_name VARCHAR(100) NOT NULL
);

-- For each world: how many coins are required to enter
CREATE TABLE world_requirements (
    world_id INT PRIMARY KEY,
    coin_cost INT NOT NULL DEFAULT 0,
    FOREIGN KEY (world_id) REFERENCES worlds(world_id) ON DELETE CASCADE
);

CREATE TABLE dungeons (
    dungeon_id INT AUTO_INCREMENT PRIMARY KEY,
    world_id INT NOT NULL,
    dungeon_name VARCHAR(100) NOT NULL,
    FOREIGN KEY (world_id) REFERENCES worlds(world_id)
);

-- For each dungeon: how much XP is required (per world/dungeon combo)
CREATE TABLE dungeon_requirements (
    dungeon_id INT PRIMARY KEY,
    world_id INT NOT NULL,
    xp_required INT NOT NULL DEFAULT 0,
    FOREIGN KEY (dungeon_id) REFERENCES dungeons(dungeon_id) ON DELETE CASCADE,
    FOREIGN KEY (world_id) REFERENCES worlds(world_id) ON DELETE CASCADE
);

CREATE TABLE dungeon_questions (
    dq_id INT AUTO_INCREMENT PRIMARY KEY,
    world_id INT NOT NULL,
    dungeon_id INT NOT NULL,
    question_no INT NOT NULL,
    FOREIGN KEY (world_id) REFERENCES worlds(world_id),
    FOREIGN KEY (dungeon_id) REFERENCES dungeons(dungeon_id)
);

CREATE TABLE questions (
    question_no INT AUTO_INCREMENT PRIMARY KEY,
    question TEXT NOT NULL,
    op1 VARCHAR(255) NOT NULL,
    op2 VARCHAR(255) NOT NULL,
    op3 VARCHAR(255) NOT NULL,
    op4 VARCHAR(255) NOT NULL,
    correct_op ENUM('op1','op2','op3','op4') NOT NULL
);

CREATE TABLE user_stats (
    stats_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    coins INT DEFAULT 1000,
    xp_points INT DEFAULT 1000,
    no_correct_answer INT DEFAULT 0,
    no_wrong_answer INT DEFAULT 0,
    total_questions INT DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Track which worlds each user has unlocked
CREATE TABLE user_world_unlocks (
    unlock_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    world_id INT NOT NULL,
    unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_user_world (user_id, world_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (world_id) REFERENCES worlds(world_id) ON DELETE CASCADE
);

-- Track which dungeons each user has unlocked
CREATE TABLE user_dungeon_unlocks (
    unlock_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    dungeon_id INT NOT NULL,
    world_id INT NOT NULL,
    unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_user_dungeon (user_id, dungeon_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (dungeon_id) REFERENCES dungeons(dungeon_id) ON DELETE CASCADE,
    FOREIGN KEY (world_id) REFERENCES worlds(world_id) ON DELETE CASCADE
);


INSERT INTO worlds (world_name) VALUES
('Space'),
('Geography'),
('Plants'),
('Animals'),
('Water');

INSERT INTO world_requirements (world_id, coin_cost) VALUES
(1, 100),  -- Space
(2, 100),  -- Geography
(3, 100),  -- Plants
(4, 100),  -- Animals
(5, 100);  -- Water


INSERT INTO dungeons (world_id, dungeon_name) VALUES
(1, 'Solar System'),
(1, 'Stars & Galaxies'),
(1, 'Space Missions'),
(1, 'Black Holes'),
(1, 'Asteroids & Comets');

INSERT INTO dungeons (world_id, dungeon_name) VALUES
(2, 'World Capitals'),
(2, 'Landforms'),
(2, 'Maps & Directions'),
(2, 'Climate Zones'),
(2, 'Countries & Borders');

INSERT INTO dungeons (world_id, dungeon_name) VALUES
(3, 'Plant Basics'),
(3, 'Photosynthesis'),
(3, 'Plant Kingdom'),
(3, 'Fruits & Seeds'),
(3, 'Trees & Forests');

INSERT INTO dungeons (world_id, dungeon_name) VALUES
(4, 'Wild Animals'),
(4, 'Birds'),
(4, 'Reptiles'),
(4, 'Aquatic Animals'),
(4, 'Insects');

INSERT INTO dungeons (world_id, dungeon_name) VALUES
(5, 'Oceans'),
(5, 'Rivers & Lakes'),
(5, 'Water Cycle'),
(5, 'Marine Life'),
(5, 'Underwater Geography');

INSERT INTO dungeon_requirements (dungeon_id, world_id, xp_required) VALUES
(1, 1, 200),
(2, 1, 300),
(3, 1, 400),
(4, 1, 500),
(5, 1, 600),

(6, 2, 200),
(7, 2, 300),
(8, 2, 400),
(9, 2, 500),
(10, 2, 600),

(11, 3, 150),
(12, 3, 250),
(13, 3, 350),
(14, 3, 450),
(15, 3, 550),

(16, 4, 250),
(17, 4, 350),
(18, 4, 450),
(19, 4, 550),
(20, 4, 650),

(21, 5, 150),
(22, 5, 250),
(23, 5, 350),
(24, 5, 450),
(25, 5, 550);


-- ...existing code...
CREATE TABLE IF NOT EXISTS user_question_history (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    world_id INT NOT NULL,
    dungeon_id INT NOT NULL,
    question_no INT NOT NULL,
    asked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (world_id) REFERENCES worlds(world_id) ON DELETE CASCADE,
    FOREIGN KEY (dungeon_id) REFERENCES dungeons(dungeon_id) ON DELETE CASCADE,
    FOREIGN KEY (question_no) REFERENCES questions(question_no) ON DELETE CASCADE,
    INDEX idx_user_world_dungeon (user_id, world_id, dungeon_id)
);
-- ...existing code...