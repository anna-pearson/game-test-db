"""
Generates realistic seed data for the Game Test Automation database.

Models automated test execution for a third-person action game tested
across PS5, Xbox Series X, PC (multiple tiers), Switch, and mobile.

Output: sql/02-seed.sql
"""

import random
import hashlib
from datetime import datetime, timedelta
from pathlib import Path

random.seed(99)

OUT = Path(__file__).resolve().parent.parent / "sql" / "02-seed.sql"


def sql_str(s):
    if s is None:
        return "NULL"
    return "'" + s.replace("'", "''") + "'"


def sql_ts(dt):
    return sql_str(dt.strftime("%Y-%m-%d %H:%M:%S"))


def sql_num(n):
    if n is None:
        return "NULL"
    return str(n)


# ── static data ──────────────────────────────────────────────────────

PLATFORMS = [
    (1, "PS5",            "Sony",      60),
    (2, "Xbox Series X",  "Microsoft", 60),
    (3, "PC",             "Various",   60),
    (4, "Nintendo Switch", "Nintendo",  30),
    (5, "iOS",            "Apple",     30),
    (6, "Android",        "Various",   30),
]

HARDWARE_CONFIGS = [
    # Console / mobile (fixed configs)
    (1, 1, "PS5 Standard",           "AMD RDNA 2 (PS5)",     "AMD Zen 2 (PS5)",      16, "PS5 System Software",   "console"),
    (2, 2, "Xbox Series X Standard", "AMD RDNA 2 (Xbox)",    "AMD Zen 2 (Xbox)",     16, "Xbox OS",               "console"),
    (3, 4, "Switch OLED",            "NVIDIA Tegra X1+",     "ARM Cortex-A57",        4, "Horizon OS",            "console"),
    (4, 5, "iPhone 15 Pro",          "Apple A17 Pro GPU",    "Apple A17 Pro",         8, "iOS 18",                "mobile"),
    (5, 5, "iPhone 14",              "Apple A15 GPU",        "Apple A15 Bionic",      6, "iOS 18",                "mobile"),
    (6, 6, "Samsung Galaxy S24",     "Adreno 750",           "Snapdragon 8 Gen 3",  12, "Android 15",            "mobile"),
    (7, 6, "Google Pixel 8",         "Mali-G715",            "Tensor G3",             8, "Android 15",            "mobile"),
    # PC low tier
    (8,  3, "PC Low: GTX 1650",       "NVIDIA GTX 1650",      "Intel i5-10400",       8,  "Windows 11",           "low"),
    (9,  3, "PC Low: RX 6500 XT",     "AMD RX 6500 XT",       "AMD Ryzen 5 3600",     8,  "Windows 11",           "low"),
    (10, 3, "PC Low: GTX 1060",       "NVIDIA GTX 1060 6GB",   "Intel i5-8400",       8,  "Windows 10",           "low"),
    (11, 3, "PC Low: Arc A380",       "Intel Arc A380",        "Intel i5-12400",       8,  "Windows 11",           "low"),
    # PC mid tier
    (12, 3, "PC Mid: RTX 3060",       "NVIDIA RTX 3060",      "Intel i5-12600K",     16,  "Windows 11",           "mid"),
    (13, 3, "PC Mid: RX 6700 XT",     "AMD RX 6700 XT",       "AMD Ryzen 5 5600X",  16,  "Windows 11",           "mid"),
    (14, 3, "PC Mid: RTX 3060 Ti",    "NVIDIA RTX 3060 Ti",   "AMD Ryzen 7 5700X",  16,  "Windows 11",           "mid"),
    (15, 3, "PC Mid: RTX 2070",       "NVIDIA RTX 2070",      "Intel i7-10700",      16,  "Windows 10",           "mid"),
    # PC high tier
    (16, 3, "PC High: RTX 4070",      "NVIDIA RTX 4070",      "Intel i7-13700K",     32,  "Windows 11",           "high"),
    (17, 3, "PC High: RX 7800 XT",    "AMD RX 7800 XT",       "AMD Ryzen 7 7700X",  32,  "Windows 11",           "high"),
    (18, 3, "PC High: RTX 4070 Ti",   "NVIDIA RTX 4070 Ti",   "Intel i7-14700K",    32,  "Windows 11",           "high"),
    # PC ultra tier
    (19, 3, "PC Ultra: RTX 4090",     "NVIDIA RTX 4090",      "Intel i9-14900K",     64,  "Windows 11",           "ultra"),
    (20, 3, "PC Ultra: RX 7900 XTX",  "AMD RX 7900 XTX",      "AMD Ryzen 9 7950X",  64,  "Windows 11",           "ultra"),
    (21, 3, "PC Ultra: RTX 4080",     "NVIDIA RTX 4080",      "AMD Ryzen 9 7900X",   32,  "Windows 11",           "ultra"),
    # Steam Deck / Linux
    (22, 3, "Steam Deck",             "AMD RDNA 2 (Deck)",    "AMD Zen 2 (Deck)",    16,  "SteamOS 3.6",          "low"),
    (23, 3, "PC Mid: RTX 3060 Linux", "NVIDIA RTX 3060",      "AMD Ryzen 5 5600X",  16,  "Ubuntu 24.04",         "mid"),
]

TEST_SUITES = [
    (1, "Smoke Tests",       "smoke"),
    (2, "Functional Tests",  "functional"),
    (3, "Regression Tests",  "regression"),
    (4, "Performance Tests", "performance"),
    (5, "Compliance Tests",  "compliance"),
    (6, "Integration Tests", "integration"),
    (7, "Soak Tests",        "soak"),
    (8, "Compatibility Tests", "compatibility"),
]

# (suite_id, title, area, priority)
TEST_CASES = [
    # ── Smoke (suite 1) ─────────────────────────────────────────────
    (1, "Game launches to main menu without crash", "UI/UX", "P0"),
    (1, "New game starts and loads tutorial level", "Save/Load", "P0"),
    (1, "Player can move with controller and keyboard", "Combat", "P0"),
    (1, "Basic attack animation plays correctly", "Combat", "P0"),
    (1, "Pause menu opens and resumes gameplay", "UI/UX", "P0"),
    (1, "Save game writes to disk without error", "Save/Load", "P0"),
    (1, "Load saved game restores player state", "Save/Load", "P0"),
    (1, "Audio plays on main menu and in-game", "Audio", "P0"),
    (1, "Multiplayer lobby connects to matchmaking server", "Network", "P0"),
    (1, "Settings menu renders all options correctly", "UI/UX", "P0"),

    # ── Functional: Combat (suite 2) ────────────────────────────────
    (2, "Light attack combo chains 3 hits", "Combat", "P1"),
    (2, "Heavy attack has correct wind-up and cooldown", "Combat", "P1"),
    (2, "Dodge roll grants invincibility frames", "Combat", "P1"),
    (2, "Block reduces incoming damage by shield value", "Combat", "P1"),
    (2, "Critical hit procs at correct rate", "Combat", "P2"),
    (2, "Status effect: poison ticks correct damage per second", "Combat", "P1"),
    (2, "Status effect: stun prevents movement for duration", "Combat", "P1"),
    (2, "Status effect: burn stacks up to 3 times", "Combat", "P2"),
    (2, "Player health regeneration rate matches config", "Combat", "P2"),
    (2, "Enemy health bar displays correct percentage", "UI/UX", "P1"),
    (2, "Boss enrage phase triggers at 25% HP", "Combat", "P1"),
    (2, "Boss phase transitions play correct animations", "Combat", "P1"),
    (2, "Ranged attack projectile has correct hitbox", "Combat", "P2"),
    (2, "Area-of-effect ability hits all enemies in radius", "Combat", "P1"),
    (2, "Weapon switching mid-combo resets attack chain", "Combat", "P2"),
    (2, "Parry window is exactly 200ms", "Combat", "P1"),
    (2, "Death animation plays and respawn timer starts", "Combat", "P1"),
    (2, "Damage numbers display with correct formatting", "UI/UX", "P2"),

    # ── Functional: UI/UX (suite 2) ─────────────────────────────────
    (2, "HUD elements scale with resolution", "UI/UX", "P1"),
    (2, "Inventory grid supports drag-and-drop", "UI/UX", "P1"),
    (2, "Tooltip shows correct item stats on hover", "UI/UX", "P2"),
    (2, "Minimap updates player position in real-time", "UI/UX", "P1"),
    (2, "Quest tracker displays active objectives", "UI/UX", "P1"),
    (2, "Dialog subtitles render at correct timing", "UI/UX", "P2"),
    (2, "Button prompts switch between controller and keyboard icons", "UI/UX", "P1"),
    (2, "Settings changes apply without restart", "UI/UX", "P2"),
    (2, "Photo mode disables HUD and enables free camera", "UI/UX", "P3"),
    (2, "Notification queue displays in correct order", "UI/UX", "P2"),

    # ── Functional: Audio (suite 2) ──────────────────────────────────
    (2, "Footstep sounds match surface material", "Audio", "P2"),
    (2, "3D audio positioning tracks enemy location", "Audio", "P1"),
    (2, "Music transitions smoothly between combat and exploration", "Audio", "P2"),
    (2, "Volume sliders control correct audio channels", "Audio", "P2"),
    (2, "Audio does not clip during heavy combat scenes", "Audio", "P1"),
    (2, "Ambient sounds play in correct biome zones", "Audio", "P2"),
    (2, "Voice lines do not overlap during cutscenes", "Audio", "P1"),

    # ── Functional: Rendering (suite 2) ──────────────────────────────
    (2, "Shadow quality matches graphics preset", "Rendering", "P2"),
    (2, "Dynamic lighting updates with time-of-day cycle", "Rendering", "P1"),
    (2, "LOD transitions are not visible at expected distances", "Rendering", "P2"),
    (2, "Particle effects render at target frame budget", "Rendering", "P1"),
    (2, "Post-processing effects stack without artifacts", "Rendering", "P2"),
    (2, "Texture streaming loads assets without pop-in", "Rendering", "P1"),
    (2, "Water reflections render correctly at all angles", "Rendering", "P2"),
    (2, "HDR mode produces correct tone mapping", "Rendering", "P2"),
    (2, "Ray tracing reflections match material properties", "Rendering", "P3"),

    # ── Functional: Physics (suite 2) ────────────────────────────────
    (2, "Ragdoll activates on enemy death", "Physics", "P2"),
    (2, "Destructible objects break into correct fragments", "Physics", "P2"),
    (2, "Player does not clip through walls during dodge", "Physics", "P1"),
    (2, "Gravity applies correctly to thrown objects", "Physics", "P2"),
    (2, "Collision detection prevents falling through floor", "Physics", "P0"),
    (2, "Rope physics simulate with correct tension", "Physics", "P3"),
    (2, "Vehicle wheel physics respond to terrain type", "Physics", "P2"),

    # ── Functional: AI/Pathfinding (suite 2) ──────────────────────────
    (2, "Enemy patrols follow designated waypoint path", "AI/Pathfinding", "P1"),
    (2, "Enemy aggro triggers at correct detection radius", "AI/Pathfinding", "P1"),
    (2, "Enemies navigate around obstacles without getting stuck", "AI/Pathfinding", "P1"),
    (2, "Ally NPC follows player at correct distance", "AI/Pathfinding", "P1"),
    (2, "Enemy flanking behavior activates with 2+ enemies", "AI/Pathfinding", "P2"),
    (2, "Boss telegraphs attacks with correct warning time", "AI/Pathfinding", "P1"),
    (2, "NPC crowd behavior disperses on combat start", "AI/Pathfinding", "P2"),
    (2, "Enemy retreats when health falls below threshold", "AI/Pathfinding", "P2"),
    (2, "Flying enemies maintain correct altitude above terrain", "AI/Pathfinding", "P1"),
    (2, "Behavior tree resets correctly after state interruption", "AI/Pathfinding", "P1"),

    # ── Functional: Network (suite 2) ────────────────────────────────
    (2, "Co-op session syncs player positions within 50ms", "Network", "P1"),
    (2, "Host migration completes without dropping players", "Network", "P0"),
    (2, "Chat messages deliver in correct order", "Network", "P2"),
    (2, "Player disconnect shows notification to party", "Network", "P1"),
    (2, "Loot distribution syncs across all clients", "Network", "P1"),
    (2, "Lobby invite link joins correct session", "Network", "P1"),
    (2, "Reconnect after disconnect restores player state", "Network", "P1"),

    # ── Functional: Save/Load (suite 2) ──────────────────────────────
    (2, "Autosave triggers at checkpoint locations", "Save/Load", "P1"),
    (2, "Manual save overwrites selected slot correctly", "Save/Load", "P1"),
    (2, "Load screen shows correct save metadata", "Save/Load", "P2"),
    (2, "Save file corruption is detected and reported", "Save/Load", "P1"),
    (2, "Cross-save syncs between platforms", "Save/Load", "P2"),
    (2, "Save file size stays under platform limit", "Save/Load", "P1"),
    (2, "Loading a save restores inventory and quest state", "Save/Load", "P1"),

    # ── Regression (suite 3) ────────────────────────────────────────
    (3, "Fix verification: player clip through wall at bridge", "Physics", "P1"),
    (3, "Fix verification: audio cut-out during boss transition", "Audio", "P1"),
    (3, "Fix verification: inventory dupe exploit via drag cancel", "UI/UX", "P0"),
    (3, "Fix verification: NPC stuck at doorway in tavern", "AI/Pathfinding", "P1"),
    (3, "Fix verification: shadow flicker on foliage", "Rendering", "P2"),
    (3, "Fix verification: save corruption on power loss", "Save/Load", "P0"),
    (3, "Fix verification: multiplayer desync on fast travel", "Network", "P1"),
    (3, "Fix verification: frame drop during waterfall particle effect", "Rendering", "P1"),
    (3, "Fix verification: dodge cancel animation glitch", "Combat", "P1"),
    (3, "Fix verification: enemy aggro through walls", "AI/Pathfinding", "P1"),
    (3, "Fix verification: subtitle timing drift in cutscene 7", "UI/UX", "P2"),
    (3, "Fix verification: GPU hang on shader variant 0x3FA2", "Rendering", "P0"),
    (3, "Fix verification: memory leak in particle pool", "Rendering", "P0"),
    (3, "Fix verification: input lag spike after alt-tab", "UI/UX", "P1"),
    (3, "Fix verification: physics jitter on sloped terrain", "Physics", "P2"),

    # ── Performance (suite 4) ───────────────────────────────────────
    (4, "Main Menu: steady 60 FPS at target settings", "Rendering", "P1"),
    (4, "Hub World: maintains target FPS with 50 NPCs", "Rendering", "P1"),
    (4, "Combat Arena: no drops below P5 threshold during 10-enemy fight", "Rendering", "P0"),
    (4, "Boss Fight: frame time stays under 16.67ms", "Rendering", "P0"),
    (4, "Open World: streaming does not cause hitches > 100ms", "Rendering", "P1"),
    (4, "Cutscene: locked 30 FPS cinematic mode on all platforms", "Rendering", "P1"),
    (4, "Load time: main menu to gameplay under 15s (SSD)", "Save/Load", "P1"),
    (4, "Load time: fast travel under 5s (SSD)", "Save/Load", "P2"),
    (4, "Memory: peak usage under platform limit after 2h session", "Rendering", "P0"),
    (4, "Memory: no growth over 4h soak test (leak detection)", "Rendering", "P0"),
    (4, "GPU utilization: stays under 95% at target settings", "Rendering", "P1"),
    (4, "CPU utilization: main thread under 80%", "Rendering", "P2"),
    (4, "Asset streaming: texture pool stays under budget", "Rendering", "P1"),
    (4, "Network: round-trip latency under 100ms for co-op", "Network", "P1"),
    (4, "Network: bandwidth usage under 256 kbps per player", "Network", "P2"),

    # ── Compliance (suite 5) ────────────────────────────────────────
    (5, "Sony TRC: game suspends correctly on PS button", "UI/UX", "P0"),
    (5, "Sony TRC: trophies unlock and sync to PSN", "UI/UX", "P0"),
    (5, "Sony TRC: Activity Cards display correct state", "UI/UX", "P1"),
    (5, "Sony TRC: DualSense haptic feedback matches events", "UI/UX", "P1"),
    (5, "Microsoft XR: game resumes from Quick Resume", "Save/Load", "P0"),
    (5, "Microsoft XR: achievements unlock correctly", "UI/UX", "P0"),
    (5, "Microsoft XR: Smart Delivery installs correct version", "Save/Load", "P1"),
    (5, "Nintendo: game handles dock/undock without crash", "UI/UX", "P0"),
    (5, "Nintendo: touch controls respond in handheld mode", "UI/UX", "P1"),
    (5, "Apple: App Store review guidelines compliance", "UI/UX", "P0"),
    (5, "Google: Play Store content rating requirements", "UI/UX", "P0"),
    (5, "ESRB: content descriptors match rating submission", "UI/UX", "P1"),
    (5, "Accessibility: colorblind mode remaps all indicators", "UI/UX", "P1"),
    (5, "Accessibility: text-to-speech reads all menu items", "Audio", "P1"),
    (5, "Accessibility: controller remapping saves correctly", "UI/UX", "P1"),

    # ── Integration (suite 6) ───────────────────────────────────────
    (6, "Backend: player profile syncs with game server", "Network", "P1"),
    (6, "Backend: leaderboard submits and retrieves scores", "Network", "P1"),
    (6, "Backend: matchmaking finds session within 30s", "Network", "P1"),
    (6, "Backend: in-app purchase flow completes end-to-end", "Network", "P0"),
    (6, "Backend: cloud save uploads and downloads correctly", "Save/Load", "P1"),
    (6, "Backend: friend invite delivers push notification", "Network", "P2"),
    (6, "Backend: analytics events fire on level complete", "Network", "P2"),
    (6, "Backend: anti-cheat validates client state", "Network", "P1"),

    # ── Soak (suite 7) ──────────────────────────────────────────────
    (7, "4-hour continuous play: no memory growth", "Rendering", "P0"),
    (7, "4-hour continuous play: no frame rate degradation", "Rendering", "P0"),
    (7, "4-hour continuous play: no audio channel exhaustion", "Audio", "P1"),
    (7, "8-hour idle: game does not crash in pause menu", "UI/UX", "P1"),
    (7, "24-hour server uptime: no connection drops", "Network", "P1"),

    # ── Compatibility (suite 8) ─────────────────────────────────────
    (8, "HDR display: tone mapping correct on supported monitors", "Rendering", "P1"),
    (8, "Ultrawide 21:9: UI scales without clipping", "UI/UX", "P2"),
    (8, "4K resolution: text remains readable", "UI/UX", "P2"),
    (8, "Bluetooth controller: input latency under 20ms", "UI/UX", "P1"),
    (8, "PS5 controller on PC: haptics and adaptive triggers work", "UI/UX", "P2"),
    (8, "Steam Deck: verified input layout and performance", "UI/UX", "P1"),
    (8, "Linux Proton: game launches and completes tutorial", "UI/UX", "P2"),
    (8, "Multiple monitors: game stays on selected display", "UI/UX", "P2"),
    (8, "Alt-tab: game suspends and resumes without artifacts", "Rendering", "P1"),
    (8, "Variable refresh rate: no tearing with VRR enabled", "Rendering", "P2"),
]

# Which hardware configs are tested per run type
# CI: one console + one mid PC = fast feedback
# Nightly: all consoles + PC spread
# Weekly: full matrix
CI_CONFIGS = [1, 12]           # PS5 + PC Mid RTX 3060
NIGHTLY_CONFIGS = [1, 2, 3, 4, 6, 8, 12, 16, 19, 22]  # representative spread
# Weekly: all 23

# Duration ranges by area (ms)
DURATION_RANGES = {
    "Combat":         (100, 3000),
    "UI/UX":          (50, 1500),
    "Audio":          (200, 2000),
    "Rendering":      (300, 5000),
    "Physics":        (100, 2000),
    "AI/Pathfinding": (200, 4000),
    "Network":        (500, 8000),
    "Save/Load":      (200, 5000),
}

# Performance scene baselines by GPU tier
# (avg_fps, p1_fps, p5_fps, frame_time, gpu%, cpu%, memory_mb, load_sec)
PERF_SCENES = ["Main Menu", "Hub World", "Combat Arena", "Boss Fight", "Open World", "Cutscene"]

PERF_BASELINES = {
    # tier: {scene: (avg, p1, p5, frame_time, gpu, cpu, mem, load)}
    "ultra":   {"Main Menu": (144, 120, 130, 6.9, 30, 20, 4200, 1.2), "Hub World": (95, 70, 80, 10.5, 85, 60, 6800, 3.5), "Combat Arena": (85, 55, 65, 11.8, 92, 70, 7200, 2.8), "Boss Fight": (75, 50, 60, 13.3, 95, 75, 7800, 3.0), "Open World": (80, 50, 60, 12.5, 90, 65, 8000, 4.5), "Cutscene": (60, 58, 59, 16.7, 50, 40, 5500, 2.0)},
    "high":    {"Main Menu": (120, 100, 110, 8.3, 35, 25, 3800, 1.5), "Hub World": (75, 55, 62, 13.3, 88, 65, 5800, 4.0), "Combat Arena": (68, 45, 52, 14.7, 93, 72, 6200, 3.2), "Boss Fight": (62, 40, 48, 16.1, 95, 78, 6800, 3.5), "Open World": (65, 42, 50, 15.4, 92, 68, 7000, 5.2), "Cutscene": (60, 57, 58, 16.7, 55, 42, 4800, 2.5)},
    "mid":     {"Main Menu": (90, 75, 80, 11.1, 40, 30, 3200, 2.0), "Hub World": (60, 42, 48, 16.7, 90, 70, 4800, 5.0), "Combat Arena": (52, 35, 40, 19.2, 95, 75, 5200, 4.0), "Boss Fight": (48, 30, 35, 20.8, 97, 80, 5800, 4.5), "Open World": (50, 32, 38, 20.0, 94, 72, 6000, 6.5), "Cutscene": (55, 50, 52, 18.2, 60, 45, 4000, 3.0)},
    "low":     {"Main Menu": (60, 50, 55, 16.7, 55, 40, 2400, 3.0), "Hub World": (40, 25, 30, 25.0, 95, 80, 3600, 7.0), "Combat Arena": (35, 20, 25, 28.6, 98, 85, 4000, 5.5), "Boss Fight": (30, 18, 22, 33.3, 99, 88, 4400, 6.0), "Open World": (32, 18, 23, 31.3, 98, 82, 4600, 8.5), "Cutscene": (40, 35, 38, 25.0, 70, 55, 3000, 4.5)},
    "console": {"Main Menu": (60, 58, 59, 16.7, 45, 35, 3500, 2.0), "Hub World": (60, 50, 55, 16.7, 85, 60, 5200, 3.0), "Combat Arena": (60, 48, 52, 16.7, 90, 68, 5600, 2.5), "Boss Fight": (58, 42, 48, 17.2, 93, 72, 6000, 2.8), "Open World": (55, 40, 48, 18.2, 92, 65, 6200, 3.5), "Cutscene": (60, 58, 59, 16.7, 55, 42, 4500, 2.0)},
    "mobile":  {"Main Menu": (60, 50, 55, 16.7, 40, 30, 1200, 3.5), "Hub World": (30, 22, 25, 33.3, 90, 75, 2000, 6.0), "Combat Arena": (28, 18, 22, 35.7, 95, 80, 2200, 5.0), "Boss Fight": (25, 15, 18, 40.0, 98, 85, 2400, 5.5), "Open World": (26, 16, 20, 38.5, 96, 82, 2600, 7.5), "Cutscene": (30, 28, 29, 33.3, 55, 40, 1800, 4.0)},
}

# Switch gets special treatment (target 30 FPS)
SWITCH_BASELINES = {
    "Main Menu": (30, 28, 29, 33.3, 60, 50, 2800, 4.0),
    "Hub World": (30, 22, 25, 33.3, 90, 75, 3200, 6.0),
    "Combat Arena": (28, 18, 22, 35.7, 95, 82, 3400, 5.0),
    "Boss Fight": (25, 16, 20, 40.0, 98, 88, 3600, 5.5),
    "Open World": (25, 15, 18, 40.0, 97, 85, 3800, 7.0),
    "Cutscene": (30, 28, 29, 33.3, 65, 50, 3000, 4.5),
}

CRASH_TYPES = ["gpu_hang", "out_of_memory", "null_reference", "shader_compile",
               "physics_overflow", "audio_buffer", "network_timeout", "assertion_failure"]

CRASH_MODULES = [
    "RenderCore.dll", "PhysicsEngine.dll", "AudioMixer.dll", "AIBehaviorTree.dll",
    "NetworkStack.dll", "ParticleSystem.dll", "ShaderCompiler.dll", "SceneLoader.dll",
    "AnimationGraph.dll", "InputManager.dll", "SaveSystem.dll", "UIFramework.dll",
]

CRASH_STACKS = [
    "RenderCore::SubmitDrawCall -> GPUCommandBuffer::Flush -> D3D12Device::Present (DXGI_ERROR_DEVICE_HUNG)",
    "PhysicsEngine::StepSimulation -> RigidBody::IntegrateForces -> OVERFLOW at contact solver iteration 128",
    "AIBehaviorTree::Tick -> BlackboardComponent::GetValue -> nullptr dereference (key='TargetPosition')",
    "AudioMixer::ProcessBuffer -> CircularBuffer::Read -> buffer underrun (available=0, requested=4096)",
    "ShaderCompiler::CompileVariant -> HLSL::Parse -> out of memory (variant hash 0x3FA2B1C8)",
    "ParticleSystem::Update -> EmitterPool::Allocate -> pool exhausted (max=4096, active=4096)",
    "NetworkStack::ProcessPacket -> Deserialize -> assertion failed: packetSeq > lastAckedSeq",
    "SceneLoader::StreamChunk -> AssetManager::LoadAsync -> out of memory (heap=7.8GB, limit=8.0GB)",
    "AnimationGraph::Evaluate -> BlendTree::ComputeWeights -> NaN propagation in blend weight",
    "SaveSystem::Serialize -> FileIO::Write -> disk full (available=0 bytes)",
    "UIFramework::RenderBatch -> TextRenderer::DrawGlyph -> null font atlas reference",
    "InputManager::PollDevices -> HID::ReadReport -> timeout (device disconnected mid-frame)",
]

ISSUE_AREAS = ["Combat", "UI/UX", "Audio", "Rendering", "Physics", "AI/Pathfinding", "Network", "Save/Load"]

ISSUE_TITLES = [
    "Player clips through bridge railing during dodge",
    "Audio cuts out during boss phase 2 transition",
    "Inventory duplication exploit via drag-cancel",
    "NPC pathfinding stuck at tavern doorway",
    "Shadow flicker on tree foliage with cascaded shadows",
    "Save file corruption when power loss during autosave",
    "Co-op desync on fast travel between zones",
    "Frame rate drop during waterfall particle cascade",
    "Dodge cancel leaves animation in T-pose for 1 frame",
    "Enemy aggro triggers through solid walls",
    "Subtitle timing drifts 2s late in cutscene 7",
    "GPU hang on shader variant 0x3FA2 (RTX 3060 specific)",
    "Memory leak in particle emitter pool (grows 50MB/hr)",
    "Input lag spike of 200ms after alt-tab on PC",
    "Physics jitter on 15-degree slope with small colliders",
    "Ragdoll limbs stretch to infinity on low-spec PC",
    "Minimap rotation inverted with controller look invert",
    "Boss health bar disappears during enrage transition",
    "3D audio panning reversed in surround 7.1 config",
    "Texture pop-in visible during fast camera rotation",
    "Loot drops fall through floor on destructible objects",
    "Quick Resume on Xbox loses audio mix state",
    "Steam Deck: game crashes after 2h session (OOM)",
    "DualSense adaptive triggers not working on PC via BT",
    "Matchmaking fails with NAT type 3 (strict)",
    "HDR: blown out highlights on Samsung QD-OLED panels",
    "Switch: frame rate drops to 15 FPS in hub with rain",
    "Cloud save conflict overwrites newer save silently",
    "Trophy/achievement does not unlock for 'Defeat all bosses'",
    "Colorblind mode does not remap enemy damage indicators",
    "Text-to-speech skips every other menu item",
    "Water reflection shows terrain through water surface",
    "Rope physics simulation explodes at > 120 FPS",
    "Flying enemy orbits at ground level ignoring height map",
    "Crowd NPCs pile up at market square waypoint node",
    "Load time regression: Hub World went from 3s to 7s in v0.89",
    "Network: 500ms spike on first combat encounter in co-op",
    "Autosave triggers during boss fight causing hitch",
    "Font rendering blurry at 720p on Switch handheld",
    "Button prompts show Xbox icons on PlayStation",
    "AI flanking breaks when third enemy spawns behind wall",
    "Behavior tree deadlock when stun interrupts retreat state",
    "Audio channel leak: ambient sounds accumulate per zone load",
    "Controller vibration stuck on after cutscene skip",
    "Vertical sync causes frame pacing issues on 75Hz monitors",
    "Level 32 checkpoint does not save quest flag correctly",
    "Photo mode camera clips through closed doors",
    "Volume slider at 0 still plays UI click sounds",
    "GPU memory not freed after closing settings menu",
    "Crash on startup with Razer Synapse running (input hook conflict)",
]

COMMIT_MSGS = [
    "fix: resolve wall clip at bridge collision",
    "fix: audio state machine transition for boss phase 2",
    "fix: prevent inventory drag-cancel dupe exploit",
    "fix: NPC navmesh hole at tavern entrance",
    "feat: add cascaded shadow stabilization",
    "fix: save system atomic write with rollback",
    "fix: fast travel sync barrier for co-op",
    "perf: optimize waterfall particle LOD",
    "fix: dodge cancel animation blend graph",
    "fix: aggro LOS check uses physics raycast",
    "fix: subtitle timing recalibration pass",
    "fix: shader variant fallback for 0x3FA2",
    "fix: particle pool free list corruption",
    "fix: input device polling after focus change",
    "fix: slope collision normal smoothing",
    "chore: update GPU driver compatibility list",
    "test: add soak test for 8h idle scenario",
    "perf: reduce open world streaming hitches",
    "feat: add frame time graph to debug HUD",
    "fix: ragdoll max stretch constraint",
    "refactor: navmesh baking pipeline",
    "test: add compliance tests for Switch dock",
    "fix: minimap compass rotation matrix",
    "perf: boss arena draw call batching",
    "fix: loot physics collision layer",
]


def generate():
    lines = []
    lines.append("-- Auto-generated seed data for Game Test Automation Database")
    lines.append("-- Generated by scripts/generate_seed.py")
    lines.append("-- DO NOT EDIT — regenerate with: python scripts/generate_seed.py")
    lines.append("")

    # ── platforms ────────────────────────────────────────────────────
    lines.append("-- Platforms")
    for pid, name, vendor, fps in PLATFORMS:
        lines.append(
            f"INSERT INTO platforms (id, name, vendor, target_fps) VALUES "
            f"({pid}, {sql_str(name)}, {sql_str(vendor)}, {fps});"
        )
    lines.append(f"SELECT setval('platforms_id_seq', {len(PLATFORMS)});")
    lines.append("")

    # ── hardware_configs ─────────────────────────────────────────────
    lines.append("-- Hardware configs")
    for hid, pid, name, gpu, cpu, ram, os_name, tier in HARDWARE_CONFIGS:
        lines.append(
            f"INSERT INTO hardware_configs (id, platform_id, config_name, gpu, cpu, ram_gb, os, gpu_tier) VALUES "
            f"({hid}, {pid}, {sql_str(name)}, {sql_str(gpu)}, {sql_str(cpu)}, {ram}, {sql_str(os_name)}, {sql_str(tier)});"
        )
    lines.append(f"SELECT setval('hardware_configs_id_seq', {len(HARDWARE_CONFIGS)});")
    lines.append("")

    # ── test_suites ──────────────────────────────────────────────────
    lines.append("-- Test suites")
    for sid, name, stype in TEST_SUITES:
        lines.append(
            f"INSERT INTO test_suites (id, name, suite_type) VALUES "
            f"({sid}, {sql_str(name)}, {sql_str(stype)});"
        )
    lines.append(f"SELECT setval('test_suites_id_seq', {len(TEST_SUITES)});")
    lines.append("")

    # ── test_cases ───────────────────────────────────────────────────
    lines.append("-- Test cases")
    tc_count = len(TEST_CASES)
    base_date = datetime(2025, 11, 1)
    for i, (suite_id, title, area, priority) in enumerate(TEST_CASES):
        tc_id = i + 1
        days_offset = int((i / tc_count) * 120)
        created = base_date + timedelta(days=days_offset)
        lines.append(
            f"INSERT INTO test_cases (id, suite_id, title, area, priority, created_at) VALUES "
            f"({tc_id}, {suite_id}, {sql_str(title)}, {sql_str(area)}, {sql_str(priority)}, {sql_ts(created)});"
        )
    lines.append(f"SELECT setval('test_cases_id_seq', {tc_count});")
    lines.append("")

    # ── game_builds ──────────────────────────────────────────────────
    lines.append("-- Game builds")
    num_builds = 120
    build_start = datetime(2025, 12, 1, 6, 0, 0)
    builds = []
    ci_count = 0
    nightly_count = 0
    weekly_count = 0
    for b in range(1, num_builds + 1):
        built = build_start + timedelta(days=(b - 1) * 1.5, hours=random.randint(0, 12))
        progress = b / num_builds

        if b % 14 == 0:
            btype = "release_candidate"
        elif b % 7 == 0:
            btype = "weekly"
            weekly_count += 1
        elif b % 2 == 0:
            btype = "nightly"
            nightly_count += 1
        else:
            btype = "ci"
            ci_count += 1

        major = 0
        minor = 80 + int(progress * 20)
        patch = b % 20
        version = f"v{major}.{minor}.{patch}"

        branch = "main" if random.random() < 0.7 else random.choice([
            "feat/combat-rework", "fix/physics-jitter", "perf/streaming",
            "feat/boss-phase3", "fix/audio-transition", "feat/photo-mode",
            "fix/navmesh-bake", "perf/draw-calls", "fix/save-corruption",
        ])
        cl_size = random.randint(20, 2000)
        builds.append({"id": b, "version": version, "branch": branch,
                        "btype": btype, "cl_size": cl_size, "built": built})
        lines.append(
            f"INSERT INTO game_builds (id, version, branch, build_type, changelist_size, built_at) VALUES "
            f"({b}, {sql_str(version)}, {sql_str(branch)}, {sql_str(btype)}, {cl_size}, {sql_ts(built)});"
        )
    lines.append(f"SELECT setval('game_builds_id_seq', {num_builds});")
    lines.append("")

    # ── test_runs ────────────────────────────────────────────────────
    lines.append("-- Test runs")
    run_id = 0
    runs = []
    for build in builds:
        if build["btype"] == "ci":
            configs = CI_CONFIGS
            rtype = "ci"
        elif build["btype"] == "nightly":
            configs = NIGHTLY_CONFIGS
            rtype = "nightly"
        else:  # weekly or release_candidate
            configs = [c[0] for c in HARDWARE_CONFIGS]
            rtype = "weekly"

        for cid in configs:
            run_id += 1
            started = build["built"] + timedelta(minutes=random.randint(5, 60))
            dur_min = random.randint(10, 90) if rtype != "ci" else random.randint(5, 20)
            finished = started + timedelta(minutes=dur_min)

            # Overall status: ~80% pass, ~18% fail, ~2% crash
            r = random.random()
            if r < 0.80:
                overall = "passed"
            elif r < 0.98:
                overall = "failed"
            else:
                overall = "crashed"

            total = tc_count if rtype == "weekly" else (tc_count // 2 if rtype == "nightly" else 10)

            runs.append({"id": run_id, "build_id": build["id"], "config_id": cid,
                          "rtype": rtype, "started": started, "finished": finished,
                          "overall": overall, "total": total})
            lines.append(
                f"INSERT INTO test_runs (id, build_id, config_id, run_type, started_at, "
                f"finished_at, overall_status, total_tests) VALUES "
                f"({run_id}, {build['id']}, {cid}, {sql_str(rtype)}, {sql_ts(started)}, "
                f"{sql_ts(finished)}, {sql_str(overall)}, {total});"
            )
    lines.append(f"SELECT setval('test_runs_id_seq', {run_id});")
    lines.append("")

    # ── test_results ─────────────────────────────────────────────────
    lines.append("-- Test results")
    result_id = 0
    # Flaky test candidates
    flaky_titles = {
        "Co-op session syncs player positions within 50ms",
        "Parry window is exactly 200ms",
        "Boss Fight: frame time stays under 16.67ms",
        "Host migration completes without dropping players",
        "Behavior tree resets correctly after state interruption",
        "Open World: streaming does not cause hitches > 100ms",
        "Autosave triggers at checkpoint locations",
        "Texture streaming loads assets without pop-in",
    }

    # Platform-specific skip rules
    compliance_platform = {
        "Sony TRC": [1],        # PS5 only
        "Microsoft XR": [2],    # Xbox only
        "Nintendo": [4],        # Switch only
        "Apple": [5],           # iOS only
        "Google": [6],          # Android only
    }

    for run in runs:
        config_id = run["config_id"]
        platform_id = next(h[1] for h in HARDWARE_CONFIGS if h[0] == config_id)
        gpu_tier = next(h[7] for h in HARDWARE_CONFIGS if h[0] == config_id)

        if run["rtype"] == "ci":
            # Smoke tests only
            test_indices = [i for i, tc in enumerate(TEST_CASES) if tc[0] == 1]
        elif run["rtype"] == "nightly":
            # Smoke + functional + regression
            test_indices = [i for i, tc in enumerate(TEST_CASES) if tc[0] in (1, 2, 3)]
        else:
            test_indices = list(range(tc_count))

        for tc_idx in test_indices:
            tc = TEST_CASES[tc_idx]
            tc_id = tc_idx + 1
            suite_id, title, area, priority = tc
            result_id += 1

            # Skip compliance tests for wrong platform
            should_skip = False
            skip_reason = None
            for prefix, plat_ids in compliance_platform.items():
                if title.startswith(prefix) and platform_id not in plat_ids:
                    should_skip = True
                    skip_reason = f"Platform-specific: {prefix} tests only run on {PLATFORMS[plat_ids[0]-1][1]}"
                    break

            # Skip soak tests on CI
            if suite_id == 7 and run["rtype"] == "ci":
                should_skip = True
                skip_reason = "Soak tests only run in nightly/weekly"

            if should_skip:
                lines.append(
                    f"INSERT INTO test_results (id, run_id, test_case_id, status, duration_ms, "
                    f"retry_count, skip_reason, executed_at) VALUES "
                    f"({result_id}, {run['id']}, {tc_id}, 'skipped', 0, 0, "
                    f"{sql_str(skip_reason)}, {sql_ts(run['started'])});"
                )
                continue

            dur_range = DURATION_RANGES.get(area, (100, 2000))
            dur = random.randint(dur_range[0], dur_range[1])

            is_flaky = title in flaky_titles
            if is_flaky and random.random() < 0.07:
                status = "flaky"
                retry = 1
                error = random.choice([
                    "Timeout: exceeded 5000ms waiting for sync",
                    "AssertionError: expected value within tolerance",
                    "Intermittent: frame time spike during measurement",
                    "Network: packet loss caused state mismatch",
                ])
            elif run["overall"] == "crashed" and random.random() < 0.02:
                status = "crashed"
                retry = 0
                error = random.choice(CRASH_STACKS[:4])
            elif run["overall"] == "failed" and random.random() < 0.05:
                status = "failed"
                retry = 1
                error = random.choice([
                    "AssertionError: expected 60 FPS, got 45",
                    "Error: animation state machine in invalid state",
                    "Error: collision detection returned false negative",
                    "TimeoutError: asset streaming exceeded 10s budget",
                    "Error: AI behavior tree reached terminal node unexpectedly",
                    "AssertionError: expected damage value 150, got 0",
                ])
            else:
                status = "passed"
                retry = 0
                error = None

            err_sql = sql_str(error) if error else "NULL"
            lines.append(
                f"INSERT INTO test_results (id, run_id, test_case_id, status, duration_ms, "
                f"retry_count, error_message, executed_at) VALUES "
                f"({result_id}, {run['id']}, {tc_id}, {sql_str(status)}, {dur}, "
                f"{retry}, {err_sql}, {sql_ts(run['started'])});"
            )

    lines.append(f"SELECT setval('test_results_id_seq', {result_id});")
    lines.append("")

    # ── perf_benchmarks ──────────────────────────────────────────────
    lines.append("-- Performance benchmarks")
    bench_id = 0
    for run in runs:
        # Only generate perf data for nightly/weekly runs
        if run["rtype"] == "ci":
            continue

        config_id = run["config_id"]
        cfg = next(h for h in HARDWARE_CONFIGS if h[0] == config_id)
        tier = cfg[7]
        platform_id = cfg[1]

        if platform_id == 4:  # Switch
            baselines = SWITCH_BASELINES
        else:
            baselines = PERF_BASELINES.get(tier, PERF_BASELINES["mid"])

        for scene in PERF_SCENES:
            bench_id += 1
            base = baselines[scene]
            # Add random variance (±10%) and slight regression over builds
            build_progress = run["build_id"] / num_builds
            # Simulate occasional perf regressions mid-development
            regression = 1.0
            if 0.4 < build_progress < 0.6:
                regression = random.uniform(0.85, 1.0)  # slight dip mid-dev

            jitter = lambda v: round(v * random.uniform(0.9, 1.1) * regression, 2)

            avg_fps = jitter(base[0])
            p1_fps = min(avg_fps, jitter(base[1]))
            p5_fps = min(avg_fps, max(p1_fps, jitter(base[2])))
            frame_time = round(1000.0 / max(avg_fps, 1), 2)
            gpu_pct = min(100, jitter(base[4]))
            cpu_pct = min(100, jitter(base[5]))
            mem = int(base[6] * random.uniform(0.95, 1.08))
            load = max(0.5, jitter(base[7]))

            lines.append(
                f"INSERT INTO perf_benchmarks (id, run_id, scene_name, avg_fps, p1_fps, p5_fps, "
                f"frame_time_ms, gpu_usage_pct, cpu_usage_pct, memory_mb, load_time_sec, measured_at) VALUES "
                f"({bench_id}, {run['id']}, {sql_str(scene)}, {avg_fps}, {p1_fps}, {p5_fps}, "
                f"{frame_time}, {gpu_pct}, {cpu_pct}, {mem}, {load}, {sql_ts(run['started'])});"
            )
    lines.append(f"SELECT setval('perf_benchmarks_id_seq', {bench_id});")
    lines.append("")

    # ── crash_reports ────────────────────────────────────────────────
    lines.append("-- Crash reports")
    num_crashes = 300
    for cr in range(1, num_crashes + 1):
        build_id = random.randint(1, num_builds)
        config_id = random.choice([h[0] for h in HARDWARE_CONFIGS])
        crash_type = random.choice(CRASH_TYPES)
        module = random.choice(CRASH_MODULES)
        stack = random.choice(CRASH_STACKS)
        repro = round(random.uniform(0.05, 1.0), 2)
        occurred = builds[build_id - 1]["built"] + timedelta(hours=random.randint(0, 48))
        lines.append(
            f"INSERT INTO crash_reports (id, build_id, config_id, crash_type, module, "
            f"stack_summary, repro_rate, occurred_at) VALUES "
            f"({cr}, {build_id}, {config_id}, {sql_str(crash_type)}, {sql_str(module)}, "
            f"{sql_str(stack)}, {repro}, {sql_ts(occurred)});"
        )
    lines.append(f"SELECT setval('crash_reports_id_seq', {num_crashes});")
    lines.append("")

    # ── known_issues ─────────────────────────────────────────────────
    lines.append("-- Known issues")
    num_issues = 50
    severities = ["blocker", "critical", "major", "minor", "trivial"]
    sev_weights = [0.06, 0.14, 0.40, 0.30, 0.10]
    statuses = ["open", "in_progress", "fixed", "verified", "closed", "wont_fix", "cannot_reproduce"]
    status_weights = [0.14, 0.10, 0.20, 0.15, 0.30, 0.06, 0.05]

    for ki in range(1, num_issues + 1):
        sev = random.choices(severities, weights=sev_weights)[0]
        pri_map = {"blocker": "P0", "critical": "P0", "major": "P1", "minor": "P2", "trivial": "P3"}
        pri = pri_map[sev]
        st = random.choices(statuses, weights=status_weights)[0]
        area = random.choice(ISSUE_AREAS)
        platform = random.choice([None, "PS5", "Xbox Series X", "PC", "Nintendo Switch", "iOS", "Android"])
        title = ISSUE_TITLES[ki - 1] if ki <= len(ISSUE_TITLES) else f"Issue in {area}: regression #{ki}"
        key = f"GAME-{ki:03d}"
        first_build = random.randint(1, num_builds)
        created = builds[first_build - 1]["built"] + timedelta(hours=random.randint(0, 72))
        resolved = None
        if st in ("fixed", "verified", "closed"):
            days = random.randint(1, 21)
            if sev in ("blocker", "critical"):
                days = random.randint(1, 3)
            resolved = created + timedelta(days=days, hours=random.randint(0, 23))

        lines.append(
            f"INSERT INTO known_issues (id, issue_key, title, severity, priority, status, "
            f"area, platform, first_seen_build, created_at, resolved_at) VALUES "
            f"({ki}, {sql_str(key)}, {sql_str(title)}, {sql_str(sev)}, {sql_str(pri)}, "
            f"{sql_str(st)}, {sql_str(area)}, {sql_str(platform)}, {first_build}, "
            f"{sql_ts(created)}, {sql_ts(resolved) if resolved else 'NULL'});"
        )
    lines.append(f"SELECT setval('known_issues_id_seq', {num_issues});")
    lines.append("")

    # ── known_issue_links ────────────────────────────────────────────
    lines.append("-- Known issue links")
    link_id = 0
    for ki in range(1, num_issues + 1):
        # Link to 1-3 crashes
        for _ in range(random.randint(1, 3)):
            link_id += 1
            cr_id = random.randint(1, num_crashes)
            lines.append(
                f"INSERT INTO known_issue_links (id, issue_id, crash_id) VALUES "
                f"({link_id}, {ki}, {cr_id});"
            )
        # Optionally link to 0-2 test results
        if random.random() < 0.5 and result_id > 0:
            link_id += 1
            tr_id = random.randint(1, result_id)
            lines.append(
                f"INSERT INTO known_issue_links (id, issue_id, test_result_id) VALUES "
                f"({link_id}, {ki}, {tr_id});"
            )
    lines.append(f"SELECT setval('known_issue_links_id_seq', {link_id});")
    lines.append("")

    # ── write output ─────────────────────────────────────────────────
    sql = "\n".join(lines)
    OUT.write_text(sql)
    print(f"Generated {OUT} ({len(lines)} lines)")
    print(f"  platforms:        {len(PLATFORMS)}")
    print(f"  hardware_configs: {len(HARDWARE_CONFIGS)}")
    print(f"  test_suites:      {len(TEST_SUITES)}")
    print(f"  test_cases:       {tc_count}")
    print(f"  game_builds:      {num_builds}")
    print(f"  test_runs:        {run_id}")
    print(f"  test_results:     {result_id}")
    print(f"  perf_benchmarks:  {bench_id}")
    print(f"  crash_reports:    {num_crashes}")
    print(f"  known_issues:     {num_issues}")
    print(f"  issue_links:      {link_id}")


if __name__ == "__main__":
    generate()
