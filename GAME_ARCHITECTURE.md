## Gamified Quiz Generator — Experience Blueprint

### 1. Core Loop
1. Player signs in → lands on hub (Knowledge Galaxy) that lists themed **Worlds**.
2. Selecting a world opens a **Level Path** (3–5 levels each, ascending difficulty).
3. Playing a level launches question rounds (5 questions default) with optional **lifelines**.
4. XP, streaks, badges, and titles are updated after every round. Clearing all levels of a world unlocks **Detection World** missions plus bonus loot boxes.

### 2. Worlds & Level Model
```txt
World {
  id, name, emoji, lore, color, minLevel, badge,
  type: "quiz" | "detection",
  levels: [
    Level { id, title, difficulty (1‑3), questionPoolTag, rewards }
  ]
}
```
- **Base Worlds**: Space Frontiers, Wild Biosphere, Aqua Nexus, Geo Forge, Quantum Circuits, Mythic Chronicles, Eco Guardians.
- **Detection World**: unlocked after clearing 2 regular worlds; missions use story cards where the player identifies anomalies.
- **Difficulty Tiers**: Explorer (1), Specialist (2), Legend (3). Each tier increases timer pressure, XP multipliers, and penalty for wrong answers.

### 3. Scoring & Progression
| Event | Points | Notes |
| --- | --- | --- |
| Correct answer | 100 × difficulty multiplier (1, 1.5, 2) |
| Fast bonus | +30 if answered < 8s, +15 if < 12s |
| Streak bonus | +20 × current streak length (resets on miss) |
| Level completion | +150 + 5% of total round XP |
| Detection success | 250 (no multiplier) |
| Lifeline unused | +25 per unused lifeline |
| Wrong answer | −30 (floor at 0) |

- **XP ↔ Titles**  
  - 0‑499: `Novice Seeker`  
  - 500‑1499: `Realm Explorer`  
  - 1500‑2999: `Lore Vanguard`  
  - 3000+: `Master of Realities`

- **Badges** (earned once, displayed in profile rail)  
  - `Perfect Pathfinder`: finish a level without mistakes  
  - `Chrono Ace`: earn 3 fast bonuses in one level  
  - `Tactician`: win without lifelines  
  - `Detection Maven`: solve 3 detection missions

### 4. Lifelines
| Lifeline | Effect | Cooldown |
| --- | --- | --- |
| 50‑50 | Removes two incorrect options | once per level |
| Ask Expert | Shows curated hint from NPC | once per level |
| Ask Audience | Displays simulated poll percentages | once per level |
| Phase Shift | Swap current question with another from pool | twice per level, −10 XP |

### 5. Detection World Mechanics
- Narrative cards describe a scenario (e.g., spaceport sabotage). Player must highlight the anomaly or select the correct culprit.  
- Some missions show image placeholders (text-based for now) with multiple clues.  
- Timer is shorter; no streaks, but accuracy yields higher fixed XP.  
- Failure deducts 100 XP and locks mission for 10 minutes (simulated via message).

### 6. Complexity & Extensibility
- Questions stored as JSON arrays keyed by world + level.  
- Detection missions use richer schema (`prompt`, `clues[]`, `explanation`).  
- State machine (login → hub → level select → round → summary) handled in vanilla JS modules.  
- Progress cached in `localStorage` (XP, completed levels, badge flags) for offline persistence.  
- Future expansion: plug-in data loader (fetch from API) and real-time leaderboards.

### 7. UI/UX Pillars
1. **Universe Hub**: card grid with animated XP ring, badge highlights, detection gate.  
2. **Level Path Modal**: timeline showing nodes (levels) with tooltips (rewards, difficulty).  
3. **Quiz Arena**: dynamic gradient background per world, lifeline tray, timer arc, progress chips.  
4. **Mission Debrief**: stats, loot boxes, new badge highlight, CTA back to hub.

### 8. Implementation Checklist
1. Build consolidated `index.html` with sections (login, hub, level select, arena, detection).  
2. Wire data models + state manager (`GameState`).  
3. Implement quiz engine (question rotation, timers, streak, scoring).  
4. Implement lifeline logic & UI disable states.  
5. Add reward system (badges, titles) and detection missions.  
6. Persist progress (localStorage) and display summary cards.


