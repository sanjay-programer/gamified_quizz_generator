// API configuration
const API_BASE_URL = 'http://localhost:8000';

// Helper function to get user_id from localStorage
function getUserId() {
  const user = JSON.parse(localStorage.getItem('kg-user') || 'null');
  return user ? user.user_id : null;
}

// API functions
const API = {
  // Signup
  async signup(userName, email, password) {
    const response = await fetch(`${API_BASE_URL}/api/signup`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_name: userName,
        email: email,
        password: password
      })
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Signup failed');
    }
    return data;
  },

  // Login
  async login(email, password) {
    const response = await fetch(`${API_BASE_URL}/api/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        email: email,
        password: password
      })
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Login failed');
    }
    return data;
  },

  // Get questions for a world/level (always returns 10 questions)
  async getQuestions(worldId, dungeonId) {
    const userId = getUserId();
    if (!userId) {
      throw new Error('User ID not found. Please log in again.');
    }
    const response = await fetch(`${API_BASE_URL}/api/questions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_id: userId,
        world_id: worldId,
        dungeon_id: dungeonId
      })
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Failed to fetch questions');
    }
    return data;
  },

  // Submit quiz results
  async submitQuiz(worldId, dungeonId, correctAnswers, wrongAnswers, totalQuestions) {
    const userId = getUserId();
    if (!userId) {
      throw new Error('User ID not found. Please log in again.');
    }
    const response = await fetch(`${API_BASE_URL}/api/submit-quiz`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_id: userId,
        world_id: worldId,
        dungeon_id: dungeonId,
        correct_answers: correctAnswers,
        wrong_answers: wrongAnswers,
        total_questions: totalQuestions
      })
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Failed to submit quiz results');
    }
    return data;
  },

  // Get user profile
  async getProfile() {
    const userId = getUserId();
    if (!userId) {
      throw new Error('User ID not found. Please log in again.');
    }
    const response = await fetch(`${API_BASE_URL}/api/profile?user_id=${userId}`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      }
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Failed to fetch profile');
    }
    return data;
  },

  // Get worlds
  async getWorlds() {
    const userId = getUserId();
    if (!userId) {
      throw new Error('User ID not found. Please log in again.');
    }
    const response = await fetch(`${API_BASE_URL}/api/worlds?user_id=${userId}`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      }
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Failed to fetch worlds');
    }
    return data;
  },

  async getDungeons(worldId) {
    const userId = getUserId();
    if (!userId) {
      throw new Error('User ID not found. Please log in again.');
    }
    const response = await fetch(`${API_BASE_URL}/api/dungeons?world_id=${worldId}&user_id=${userId}`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      }
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Failed to fetch dungeons');
    }
    return data;
  },

  // Unlock world
  async unlockWorld(worldId) {
    const userId = getUserId();
    if (!userId) {
      throw new Error('User ID not found. Please log in again.');
    }
    const response = await fetch(`${API_BASE_URL}/api/unlock-world`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_id: userId,
        world_id: worldId
      })
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Failed to unlock world');
    }
    return data;
  },

  // Unlock dungeon
  async unlockDungeon(worldId, dungeonId) {
    const userId = getUserId();
    if (!userId) {
      throw new Error('User ID not found. Please log in again.');
    }
    const response = await fetch(`${API_BASE_URL}/api/unlock-dungeon`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_id: userId,
        world_id: worldId,
        dungeon_id: dungeonId
      })
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Failed to unlock dungeon');
    }
    return data;
  }
};

// Make API available globally
window.API = API;
