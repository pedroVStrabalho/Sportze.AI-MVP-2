import math
import random
import re
from typing import Dict, List, Optional, Tuple

import streamlit as st


# =========================================================
# PAGE SETUP
# =========================================================

st.set_page_config(
    page_title="Sportze.AI",
    page_icon="🎾",
    layout="centered",
)

# =========================================================
# GLOBAL CONSTANTS / VOCABULARY
# =========================================================

BLAND_WORDS = {
    "anything",
    "any",
    "whatever",
    "idk",
    "i dont know",
    "i don't know",
    "not sure",
    "normal",
    "just train",
    "just workout",
    "surprise me",
    "doesnt matter",
    "doesn't matter",
    "both",
    "either",
    "ok",
    "fine",
    "random",
    "general",
}

YES_WORDS = {"yes", "y", "yeah", "yep", "sure", "ok", "okay", "affirmative"}
NO_WORDS = {"no", "n", "nope", "nah"}

BODY_AREAS = [
    "shoulder", "elbow", "wrist", "back", "lower back", "hip",
    "knee", "ankle", "hamstring", "calf", "neck"
]

GYM_ADVANCED_KEYWORDS = {
    "sport-specific", "sport specific", "athletic", "explosive",
    "performance", "power", "tennis gym", "gym for tennis",
    "gym for running", "gym for sport", "strength and conditioning"
}

RUNNING_ADVANCED_KEYWORDS = {
    "5k", "10k", "half marathon", "marathon", "tempo", "interval",
    "intervals", "track", "threshold", "pace", "race", "splits",
    "long run", "progression", "speed work"
}

TENNIS_ADVANCED_KEYWORDS = {
    "serve", "return", "point play", "match prep", "patterns",
    "footwork", "volleys", "backhand", "forehand", "super tiebreak",
    "ball machine", "coach feeding", "serve session"
}

SPORT_ALIASES = {
    "gym": ["gym", "workout", "lifting", "lift", "weights", "general gym", "strength"],
    "running": ["running", "run", "cardio", "5k", "10k", "half marathon", "marathon", "jog"],
    "tennis": ["tennis", "tennis practice", "hit", "hitting", "rally", "serve"],
}

LEVEL_SYNONYMS = {
    "beginner": ["beginner", "new", "novice", "starter", "just starting"],
    "intermediate": ["intermediate", "medium", "moderate", "some experience", "somewhat active"],
    "advanced": ["advanced", "experienced", "high level", "competitive", "trained"],
}

RUNNING_GOALS = [
    "start running",
    "improve fitness",
    "run 5k",
    "run 10k",
    "run longer",
    "get faster",
    "half marathon",
    "marathon",
]

TENNIS_GOALS = [
    "consistency",
    "technique",
    "serve",
    "footwork",
    "match practice",
    "all-around",
    "backhand",
    "forehand",
    "return",
]

GYM_GOALS = [
    "get stronger",
    "build muscle",
    "lose fat",
    "improve fitness",
    "just train today",
    "athletic performance",
]

# =========================================================
# EXERCISE / DRILL POOLS
# =========================================================

GYM_POOLS = {
    "warmup": [
        "5 min brisk walk or bike",
        "5 min easy row",
        "4 min treadmill walk + joint mobility",
        "5 min dynamic cardio warm-up",
    ],
    "mobility": [
        "world's greatest stretch x 4/side",
        "hip openers x 8/side",
        "thoracic rotations x 8/side",
        "bodyweight squat to reach x 8",
        "band pull-aparts x 15",
        "glute bridges x 12",
    ],
    "strength_lower": [
        "Goblet Squat",
        "Back Squat",
        "Leg Press",
        "Bulgarian Split Squat",
        "Romanian Deadlift",
        "Trap Bar Deadlift",
        "Walking Lunge",
        "Step-Up",
    ],
    "strength_upper_push": [
        "Dumbbell Bench Press",
        "Push-Up",
        "Incline Dumbbell Press",
        "Machine Chest Press",
        "Overhead Press",
        "Landmine Press",
    ],
    "strength_upper_pull": [
        "Lat Pulldown",
        "Seated Cable Row",
        "Chest-Supported Row",
        "Single-Arm Dumbbell Row",
        "Pull-Up Assisted",
        "Face Pull",
    ],
    "accessories": [
        "Lateral Raise",
        "Hamstring Curl",
        "Leg Extension",
        "Cable Fly",
        "Biceps Curl",
        "Triceps Pushdown",
        "Calf Raise",
        "Rear Delt Fly",
        "Pallof Press",
        "Plank",
    ],
    "athletic": [
        "Med Ball Rotational Throw",
        "Box Jump",
        "Lateral Bound",
        "Single-Leg RDL",
        "Split Squat",
        "Push Press",
        "Sled Push",
        "Band Rotational Press",
        "Copenhagen Plank",
        "Lateral Lunge",
    ],
    "conditioning": [
        "Bike 6 min moderate",
        "Treadmill incline walk 8 min",
        "Rower 5 min strong steady pace",
        "Ski erg 5 x 30 sec hard / 30 sec easy",
        "Farmer Carry 4 rounds",
    ],
    "cooldown": [
        "easy walk + deep breathing 3-5 min",
        "light stretch for hips, chest, and back 4 min",
        "easy cycle + breathing reset 3 min",
    ],
}

RUNNING_WARMUPS = [
    "5 min brisk walk to easy jog",
    "6 min easy jog",
    "4 min brisk walk + 2 min easy jog",
]

RUNNING_DYNAMIC = [
    "leg swings x 10/side",
    "ankle circles x 10/side",
    "high knees x 20 m",
    "butt kicks x 20 m",
    "walking lunges x 8/side",
    "A-skips x 20 m",
]

TENNIS_WARMUPS = [
    "Dynamic warm-up and footwork prep",
    "Movement prep + shadow swings",
    "Light jog, mobility, and split-step warm-up",
]

TENNIS_DRILLS = {
    "forehand": [
        "Crosscourt forehand rally",
        "Forehand target control",
        "Inside-out forehand pattern",
        "Forehand down-the-line change-up",
    ],
    "backhand": [
        "Crosscourt backhand rally",
        "Backhand target control",
        "Backhand line change",
        "Two-ball backhand pattern",
    ],
    "volley": [
        "Volley exchanges",
        "Approach + first volley",
        "Reflex volley drill",
        "Forehand/backhand volley control",
    ],
    "serve": [
        "First serve target practice",
        "Second serve spin practice",
        "Wide-body-T serve sequence",
        "Serve under pressure score game",
    ],
    "return": [
        "Blocked return repetitions",
        "Crosscourt return targets",
        "Deep return to middle drill",
        "Aggressive first-ball return drill",
    ],
    "rally": [
        "Neutral rally",
        "Crosscourt live ball",
        "2-ball pattern then live rally",
        "Consistency rally to targets",
    ],
    "pointplay": [
        "Baseline points",
        "Serve + first ball live points",
        "Attack vs defend points",
        "Super tiebreak",
    ],
    "footwork": [
        "Split-step reaction drill",
        "Cone movement with shadow swings",
        "Lateral recovery footwork patterns",
        "Open-stance recovery drill",
    ],
    "wall": [
        "Forehand rhythm vs wall",
        "Backhand rhythm vs wall",
        "Alternating forehand/backhand control vs wall",
        "Volley control vs wall",
        "Movement + hit against wall",
    ],
}

# =========================================================
# HELPERS
# =========================================================


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def contains_any(text: str, keywords: set) -> bool:
    text = normalize_text(text)
    return any(k in text for k in keywords)


def pick(seq: List[str], used: Optional[set] = None) -> str:
    if not seq:
        return ""
    if used is None:
        return random.choice(seq)
    available = [x for x in seq if x not in used]
    if not available:
        available = seq
    choice = random.choice(available)
    used.add(choice)
    return choice


def parse_yes_no(text: str) -> Optional[bool]:
    t = normalize_text(text)
    if t in YES_WORDS:
        return True
    if t in NO_WORDS:
        return False
    return None


def parse_minutes(text: str) -> Optional[int]:
    t = normalize_text(text)

    # examples: "60", "60 min", "1 hour", "1h", "90 minutes"
    match = re.search(r"(\d+)\s*(min|mins|minute|minutes)?", t)
    if match:
        value = int(match.group(1))
        if "hour" in t or re.search(r"\b\d+\s*h\b", t):
            return value * 60 if value <= 8 else value
        if value <= 180:
            return value

    match_hours = re.search(r"(\d+(?:\.\d+)?)\s*(hour|hours|hr|hrs)", t)
    if match_hours:
        hours = float(match_hours.group(1))
        return int(hours * 60)

    if "half hour" in t:
        return 30
    if "one hour" in t:
        return 60

    return None


def parse_frequency(text: str) -> Optional[int]:
    t = normalize_text(text)

    digit = re.search(r"(\d+)\s*(times|x)?\s*(per week|a week|week)?", t)
    if digit:
        val = int(digit.group(1))
        if 1 <= val <= 14:
            return val

    word_map = {
        "once": 1,
        "twice": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
    }
    for word, val in word_map.items():
        if word in t:
            return val

    if "every day" in t:
        return 7
    return None


def parse_level(text: str) -> Optional[str]:
    t = normalize_text(text)
    for level, words in LEVEL_SYNONYMS.items():
        if any(w in t for w in words):
            return level
    return None


def parse_pain_level(text: str) -> Optional[int]:
    t = normalize_text(text)
    m = re.search(r"\b([0-9]|10)\b", t)
    if m:
        val = int(m.group(1))
        if 0 <= val <= 10:
            return val
    return None


def parse_body_area(text: str) -> Optional[str]:
    t = normalize_text(text)
    for area in BODY_AREAS:
        if area in t:
            return area
    return None


def is_bland_answer(text: str) -> bool:
    return normalize_text(text) in BLAND_WORDS


def infer_mode_from_text(text: str) -> Optional[str]:
    t = normalize_text(text)
    for mode, aliases in SPORT_ALIASES.items():
        if any(alias in t for alias in aliases):
            return mode
    return None


def infer_complexity(mode: str, text: str) -> str:
    t = normalize_text(text)
    if mode == "gym" and contains_any(t, GYM_ADVANCED_KEYWORDS):
        return "advanced"
    if mode == "running" and contains_any(t, RUNNING_ADVANCED_KEYWORDS):
        return "advanced"
    if mode == "tennis" and contains_any(t, TENNIS_ADVANCED_KEYWORDS):
        return "advanced"
    return "basic"


def safe_int_default(value: Optional[int], default: int) -> int:
    return value if isinstance(value, int) else default


def level_rank(level: str) -> int:
    return {"beginner": 1, "intermediate": 2, "advanced": 3}.get(level, 1)


def injury_risk_tag(answers: Dict) -> str:
    pain = answers.get("pain_level", 0) or 0
    injury = normalize_text(str(answers.get("injury_status", "")))
    if pain >= 7 or "recent" in injury or "serious" in injury or "acute" in injury:
        return "high"
    if pain >= 4 or any(x in injury for x in ["pain", "tight", "sore", "limitation"]):
        return "medium"
    return "low"


def add_chat(role: str, content: str) -> None:
    st.session_state.chat_history.append({"role": role, "content": content})


def render_chat() -> None:
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])


# =========================================================
# SESSION STATE INITIALIZATION
# =========================================================

def init_state():
    if "initialized" not in st.session_state:
        st.session_state.initialized = True
        st.session_state.chat_history = []
        st.session_state.answers = {}
        st.session_state.current_step = "mode"
        st.session_state.question_queue = []
        st.session_state.session_generated = False
        st.session_state.generated_session = None
        st.session_state.user_complexity_level = "basic"
        st.session_state.mode = None
        st.session_state.intake_done = False
        st.session_state.last_prompt = None

        welcome = """
# Sportze.AI

I’m your training planner.

Type what you want to train today:
- **gym**
- **running**
- **tennis**

You can also type naturally, like:
- **general gym**
- **5k running**
- **tennis practice for 60 min**
        """.strip()
        add_chat("assistant", welcome)


init_state()

# =========================================================
# QUESTION LOGIC
# =========================================================

def build_question_queue(mode: str, complexity: str, first_input: str) -> List[Dict]:
    questions = []

    if mode == "gym":
        if complexity == "basic":
            questions = [
                {
                    "key": "gym_goal",
                    "question": "What is your main goal today? You can say things like: get stronger, build muscle, lose fat, improve fitness, or just train today.",
                    "parser": "gym_goal",
                },
                {
                    "key": "available_minutes",
                    "question": "How many minutes do you have today?",
                    "parser": "minutes",
                },
                {
                    "key": "experience_level",
                    "question": "What is your level? Beginner, intermediate, or advanced?",
                    "parser": "level",
                },
                {
                    "key": "injury_status",
                    "question": "Do you have any pain, injury, or limitation right now?",
                    "parser": "injury",
                },
                {
                    "key": "gym_focus",
                    "question": "What do you want today: full body, upper body, lower body, or a balanced surprise workout?",
                    "parser": "gym_focus",
                },
                {
                    "key": "frequency_per_week",
                    "question": "How many times per week do you usually train? You can also say 'not sure'.",
                    "parser": "frequency",
                },
            ]
        else:
            questions = [
                {
                    "key": "target_sport",
                    "question": "What sport are you training for?",
                    "parser": "target_sport",
                },
                {
                    "key": "gym_goal",
                    "question": "What is the main goal of this gym session? Strength, power, athletic support, injury prevention, conditioning, or build muscle?",
                    "parser": "gym_goal",
                },
                {
                    "key": "available_minutes",
                    "question": "How many minutes do you have today?",
                    "parser": "minutes",
                },
                {
                    "key": "experience_level",
                    "question": "What is your level? Beginner, intermediate, or advanced?",
                    "parser": "level",
                },
                {
                    "key": "frequency_per_week",
                    "question": "How many gym sessions per week do you do?",
                    "parser": "frequency",
                },
                {
                    "key": "injury_status",
                    "question": "Any pain, injury, or body-area limitation?",
                    "parser": "injury",
                },
                {
                    "key": "athletic_style",
                    "question": "Do you want today to be more strength-focused or more athletic/explosive?",
                    "parser": "athletic_style",
                },
            ]

    elif mode == "running":
        if complexity == "basic":
            questions = [
                {
                    "key": "running_goal",
                    "question": "What is your running goal? You can say: start running, improve fitness, run 5k, run 10k, run longer, or get faster.",
                    "parser": "running_goal",
                },
                {
                    "key": "frequency_per_week",
                    "question": "How many times per week can you run?",
                    "parser": "frequency",
                },
                {
                    "key": "available_minutes",
                    "question": "How many minutes do you have for this session?",
                    "parser": "minutes",
                },
                {
                    "key": "experience_level",
                    "question": "What is your level? Beginner, somewhat active/intermediate, or experienced/advanced?",
                    "parser": "level",
                },
                {
                    "key": "injury_status",
                    "question": "Any pain or injury right now?",
                    "parser": "injury",
                },
                {
                    "key": "running_surface",
                    "question": "Will you run on road, treadmill, track, or anywhere?",
                    "parser": "running_surface",
                },
            ]
        else:
            questions = [
                {
                    "key": "target_distance",
                    "question": "What distance are you training for? 5k, 10k, half marathon, marathon, or no race / general fitness?",
                    "parser": "target_distance",
                },
                {
                    "key": "run_type_preference",
                    "question": "What kind of run do you want today? Easy run, intervals, tempo, long run, progression, or recovery?",
                    "parser": "run_type",
                },
                {
                    "key": "frequency_per_week",
                    "question": "How many times per week do you run?",
                    "parser": "frequency",
                },
                {
                    "key": "available_minutes",
                    "question": "How many minutes do you have today?",
                    "parser": "minutes",
                },
                {
                    "key": "experience_level",
                    "question": "What is your level? Beginner, intermediate, or advanced?",
                    "parser": "level",
                },
                {
                    "key": "pace_info",
                    "question": "Do you know your current pace, recent race time, or effort level? If not, just say 'not sure'.",
                    "parser": "pace_info",
                },
                {
                    "key": "running_surface",
                    "question": "Road, treadmill, or track?",
                    "parser": "running_surface",
                },
                {
                    "key": "injury_status",
                    "question": "Any pain or injury history relevant to running?",
                    "parser": "injury",
                },
            ]

    elif mode == "tennis":
        if complexity == "basic":
            questions = [
                {
                    "key": "tennis_goal",
                    "question": "What is your goal today? Consistency, technique, serve, footwork, match practice, all-around, forehand, backhand, or return?",
                    "parser": "tennis_goal",
                },
                {
                    "key": "available_minutes",
                    "question": "How many minutes do you have to practice today?",
                    "parser": "minutes",
                },
                {
                    "key": "experience_level",
                    "question": "What is your level? Beginner, intermediate, or advanced?",
                    "parser": "level",
                },
                {
                    "key": "frequency_per_week",
                    "question": "How often do you currently play tennis? For example: once a week, 2 times, 4 times.",
                    "parser": "frequency",
                },
                {
                    "key": "tennis_setup",
                    "question": "What do you have available today: partner, coach, ball machine, wall, or just serves?",
                    "parser": "tennis_setup",
                },
                {
                    "key": "injury_status",
                    "question": "Any pain or limitation right now?",
                    "parser": "injury",
                },
            ]
        else:
            questions = [
                {
                    "key": "tennis_focus_area",
                    "question": "What is your main tennis focus today? Forehand, backhand, serve, return, volleys, movement, match play, or all-around?",
                    "parser": "tennis_focus",
                },
                {
                    "key": "available_minutes",
                    "question": "How many minutes do you have?",
                    "parser": "minutes",
                },
                {
                    "key": "experience_level",
                    "question": "What is your level? Beginner, intermediate, or advanced?",
                    "parser": "level",
                },
                {
                    "key": "frequency_per_week",
                    "question": "How often do you currently play?",
                    "parser": "frequency",
                },
                {
                    "key": "tennis_setup",
                    "question": "What practice setup do you have? Partner, coach, ball machine, wall, or serves only?",
                    "parser": "tennis_setup",
                },
                {
                    "key": "tennis_session_style",
                    "question": "Do you want more technical work, rally work, point-play, or mixed?",
                    "parser": "tennis_session_style",
                },
                {
                    "key": "injury_status",
                    "question": "Any pain or limitation?",
                    "parser": "injury",
                },
            ]

    return questions


# =========================================================
# INPUT PARSERS
# =========================================================

def parse_generic_goal(text: str, valid_goals: List[str], default_value: str) -> str:
    t = normalize_text(text)
    if is_bland_answer(t):
        return default_value
    for goal in valid_goals:
        if goal in t:
            return goal
    # partial matching
    for goal in valid_goals:
        if any(word in t for word in goal.split()):
            return goal
    return default_value


def parse_gym_goal(text: str) -> str:
    t = normalize_text(text)
    if is_bland_answer(t):
        return "improve fitness"
    if "strong" in t or "strength" in t:
        return "get stronger"
    if "muscle" in t or "hypertrophy" in t or "size" in t:
        return "build muscle"
    if "fat" in t or "lose weight" in t or "slim" in t:
        return "lose fat"
    if "fitness" in t or "general" in t:
        return "improve fitness"
    if "athletic" in t or "explosive" in t or "performance" in t or "power" in t:
        return "athletic performance"
    return "just train today"


def parse_gym_focus(text: str) -> str:
    t = normalize_text(text)
    if is_bland_answer(t):
        return "balanced"
    if "full" in t:
        return "full_body"
    if "upper" in t:
        return "upper_body"
    if "lower" in t or "legs" in t:
        return "lower_body"
    if "balanced" in t or "surprise" in t or "whole" in t:
        return "balanced"
    return "balanced"


def parse_target_sport(text: str) -> str:
    t = normalize_text(text)
    if "tennis" in t:
        return "tennis"
    if "running" in t or "run" in t:
        return "running"
    if "soccer" in t or "football" in t:
        return "football"
    if "basketball" in t:
        return "basketball"
    if "general" in t or is_bland_answer(t):
        return "general sport"
    return text.strip()


def parse_athletic_style(text: str) -> str:
    t = normalize_text(text)
    if "explosive" in t or "athletic" in t or "power" in t:
        return "athletic_explosive"
    if "strength" in t:
        return "strength_focused"
    if is_bland_answer(t):
        return "balanced"
    return "balanced"


def parse_running_goal(text: str) -> str:
    t = normalize_text(text)
    if is_bland_answer(t):
        return "improve fitness"
    if "5k" in t:
        return "run 5k"
    if "10k" in t:
        return "run 10k"
    if "half" in t:
        return "half marathon"
    if "marathon" in t and "half" not in t:
        return "marathon"
    if "faster" in t or "speed" in t:
        return "get faster"
    if "long" in t or "longer" in t:
        return "run longer"
    if "start" in t or "begin" in t:
        return "start running"
    return "improve fitness"


def parse_target_distance(text: str) -> str:
    t = normalize_text(text)
    if "5k" in t:
        return "5k"
    if "10k" in t:
        return "10k"
    if "half" in t:
        return "half marathon"
    if "marathon" in t and "half" not in t:
        return "marathon"
    if "fitness" in t or is_bland_answer(t):
        return "general fitness"
    return "general fitness"


def parse_run_type(text: str) -> str:
    t = normalize_text(text)
    if is_bland_answer(t):
        return "easy run"
    mapping = {
        "easy": "easy run",
        "interval": "intervals",
        "intervals": "intervals",
        "tempo": "tempo",
        "long": "long run",
        "progression": "progression",
        "recovery": "recovery",
    }
    for k, v in mapping.items():
        if k in t:
            return v
    return "easy run"


def parse_running_surface(text: str) -> str:
    t = normalize_text(text)
    if "treadmill" in t:
        return "treadmill"
    if "track" in t:
        return "track"
    if "road" in t or "street" in t or "outside" in t:
        return "road"
    if is_bland_answer(t) or "anywhere" in t:
        return "any"
    return "any"


def parse_pace_info(text: str) -> str:
    t = normalize_text(text)
    if is_bland_answer(t):
        return "not sure"
    return text.strip()


def parse_tennis_goal(text: str) -> str:
    t = normalize_text(text)
    if is_bland_answer(t):
        return "all-around"
    for goal in TENNIS_GOALS:
        if goal in t:
            return goal
    if "match" in t:
        return "match practice"
    return "all-around"


def parse_tennis_setup(text: str) -> str:
    t = normalize_text(text)
    if "partner" in t:
        return "partner"
    if "coach" in t:
        return "coach"
    if "machine" in t:
        return "ball_machine"
    if "wall" in t:
        return "wall"
    if "serve" in t:
        return "serves_only"
    if is_bland_answer(t):
        return "partner"
    return "partner"


def parse_tennis_focus(text: str) -> str:
    t = normalize_text(text)
    if is_bland_answer(t):
        return "all-around"
    for item in ["forehand", "backhand", "serve", "return", "volleys", "movement", "match play", "all-around"]:
        if item in t:
            return item
    if "footwork" in t:
        return "movement"
    return "all-around"


def parse_tennis_session_style(text: str) -> str:
    t = normalize_text(text)
    if is_bland_answer(t):
        return "mixed"
    if "technical" in t or "technique" in t:
        return "technical"
    if "rally" in t:
        return "rally"
    if "point" in t or "match" in t:
        return "point-play"
    if "mixed" in t or "all" in t:
        return "mixed"
    return "mixed"


def parse_injury(text: str) -> Tuple[str, int, Optional[str]]:
    t = normalize_text(text)
    if is_bland_answer(t):
        return "none", 0, None

    yn = parse_yes_no(t)
    if yn is False:
        return "none", 0, None

    if "no pain" in t or "no injury" in t or "none" in t:
        return "none", 0, None

    pain = parse_pain_level(t)
    area = parse_body_area(t)

    if yn is True and pain is None:
        pain = 3

    if "recent injury" in t:
        return "recent injury", pain or 5, area

    if "pain" in t or "injury" in t or "tight" in t or "sore" in t or "limitation" in t:
        return text.strip(), pain or 4, area

    return text.strip(), pain or 2, area


def parse_answer(parser_name: str, text: str):
    if parser_name == "minutes":
        return parse_minutes(text)
    if parser_name == "frequency":
        return parse_frequency(text) if not is_bland_answer(text) else None
    if parser_name == "level":
        return parse_level(text) or ("beginner" if is_bland_answer(text) else None)
    if parser_name == "gym_goal":
        return parse_gym_goal(text)
    if parser_name == "gym_focus":
        return parse_gym_focus(text)
    if parser_name == "injury":
        return parse_injury(text)
    if parser_name == "target_sport":
        return parse_target_sport(text)
    if parser_name == "athletic_style":
        return parse_athletic_style(text)
    if parser_name == "running_goal":
        return parse_running_goal(text)
    if parser_name == "target_distance":
        return parse_target_distance(text)
    if parser_name == "run_type":
        return parse_run_type(text)
    if parser_name == "running_surface":
        return parse_running_surface(text)
    if parser_name == "pace_info":
        return parse_pace_info(text)
    if parser_name == "tennis_goal":
        return parse_tennis_goal(text)
    if parser_name == "tennis_setup":
        return parse_tennis_setup(text)
    if parser_name == "tennis_focus":
        return parse_tennis_focus(text)
    if parser_name == "tennis_session_style":
        return parse_tennis_session_style(text)
    return text.strip()


# =========================================================
# PROFILE DEFAULTING / CLEANUP
# =========================================================

def apply_defaults(answers: Dict) -> Dict:
    mode = answers.get("mode")

    answers.setdefault("experience_level", "beginner")
    answers.setdefault("available_minutes", 45)
    answers.setdefault("frequency_per_week", None)
    answers.setdefault("injury_status", "none")
    answers.setdefault("pain_level", 0)
    answers.setdefault("injury_area", None)

    if mode == "gym":
        answers.setdefault("gym_goal", "improve fitness")
        answers.setdefault("gym_focus", "balanced")
        answers.setdefault("target_sport", "general")
        answers.setdefault("athletic_style", "balanced")
        if answers.get("frequency_per_week") is None:
            answers["frequency_per_week"] = 3

    elif mode == "running":
        answers.setdefault("running_goal", "improve fitness")
        answers.setdefault("target_distance", "general fitness")
        answers.setdefault("run_type_preference", "easy run")
        answers.setdefault("running_surface", "any")
        answers.setdefault("pace_info", "not sure")
        if answers.get("frequency_per_week") is None:
            answers["frequency_per_week"] = 3

        # smart defaulting based on goal
        if answers["target_distance"] == "general fitness" and answers.get("running_goal") == "run 5k":
            answers["target_distance"] = "5k"
        if answers["target_distance"] == "general fitness" and answers.get("running_goal") == "run 10k":
            answers["target_distance"] = "10k"

    elif mode == "tennis":
        answers.setdefault("tennis_goal", "all-around")
        answers.setdefault("tennis_focus_area", answers.get("tennis_goal", "all-around"))
        answers.setdefault("tennis_setup", "partner")
        answers.setdefault("tennis_session_style", "mixed")
        if answers.get("frequency_per_week") is None:
            answers["frequency_per_week"] = 2

    # injury normalization
    if isinstance(answers.get("injury_status"), tuple):
        injury_text, pain_level, area = answers["injury_status"]
        answers["injury_status"] = injury_text
        answers["pain_level"] = pain_level
        answers["injury_area"] = area

    return answers


# =========================================================
# GYM SESSION GENERATOR
# =========================================================

def gym_sets_reps(goal: str, level: str) -> Tuple[str, str]:
    if goal == "get stronger":
        return "4 sets", "5-6 reps"
    if goal == "build muscle":
        return "3 sets", "8-12 reps"
    if goal == "lose fat":
        return "3 rounds", "10-15 reps"
    if goal == "athletic performance":
        return "3-4 sets", "4-8 reps"
    if level == "beginner":
        return "2-3 sets", "8-10 reps"
    return "3 sets", "8-10 reps"


def choose_gym_main_structure(answers: Dict) -> str:
    goal = answers["gym_goal"]
    focus = answers.get("gym_focus", "balanced")
    complexity = answers.get("complexity", "basic")

    if complexity == "advanced":
        if goal in {"athletic performance"} or answers.get("athletic_style") == "athletic_explosive":
            return "athletic"
        if "strength" in goal.lower():
            return "advanced_strength"
        return "sport_specific"

    if focus == "upper_body":
        return "upper"
    if focus == "lower_body":
        return "lower"
    if goal == "lose fat":
        return "circuit"
    return "full_body"


def generate_gym_session(answers: Dict) -> Dict:
    minutes = safe_int_default(answers.get("available_minutes"), 45)
    level = answers.get("experience_level", "beginner")
    goal = answers.get("gym_goal", "improve fitness")
    structure = choose_gym_main_structure(answers)
    risk = injury_risk_tag(answers)
    used = set()

    set_text, rep_text = gym_sets_reps(goal, level)

    session_title = "Gym Training Session"
    if answers.get("complexity") == "advanced" and answers.get("target_sport"):
        session_title = f"Gym Session for {answers['target_sport'].title()}"

    blocks = []
    notes = []
    alternatives = []

    # Warm-up
    blocks.append({"name": "Warm-up", "details": pick(GYM_POOLS["warmup"], used), "time": "5 min"})
    blocks.append({"name": "Activation / Mobility", "details": f"{pick(GYM_POOLS['mobility'], used)} + {pick(GYM_POOLS['mobility'], used)}", "time": "4-6 min"})

    if structure == "full_body":
        lower = pick(GYM_POOLS["strength_lower"], used)
        push = pick(GYM_POOLS["strength_upper_push"], used)
        pull = pick(GYM_POOLS["strength_upper_pull"], used)
        acc1 = pick(GYM_POOLS["accessories"], used)
        acc2 = pick(GYM_POOLS["accessories"], used)

        blocks.extend([
            {"name": "Main Lift 1", "details": f"{lower} — {set_text} x {rep_text}", "time": "10-12 min"},
            {"name": "Main Lift 2", "details": f"{push} — {set_text} x {rep_text}", "time": "8-10 min"},
            {"name": "Main Lift 3", "details": f"{pull} — {set_text} x {rep_text}", "time": "8-10 min"},
            {"name": "Accessory Work", "details": f"{acc1} + {acc2} — 2-3 sets each", "time": "8-10 min"},
        ])

    elif structure == "upper":
        push1 = pick(GYM_POOLS["strength_upper_push"], used)
        push2 = pick(GYM_POOLS["strength_upper_push"], used)
        pull1 = pick(GYM_POOLS["strength_upper_pull"], used)
        pull2 = pick(GYM_POOLS["strength_upper_pull"], used)
        acc = pick(GYM_POOLS["accessories"], used)
        blocks.extend([
            {"name": "Upper Strength 1", "details": f"{push1} — {set_text} x {rep_text}", "time": "8-10 min"},
            {"name": "Upper Strength 2", "details": f"{pull1} — {set_text} x {rep_text}", "time": "8-10 min"},
            {"name": "Upper Strength 3", "details": f"{push2} — 3 sets x 8-10 reps", "time": "8 min"},
            {"name": "Upper Strength 4", "details": f"{pull2} — 3 sets x 8-10 reps", "time": "8 min"},
            {"name": "Finisher", "details": f"{acc} — 2-3 sets", "time": "5-7 min"},
        ])

    elif structure == "lower":
        low1 = pick(GYM_POOLS["strength_lower"], used)
        low2 = pick(GYM_POOLS["strength_lower"], used)
        low3 = pick(GYM_POOLS["strength_lower"], used)
        core = "Plank" if "Plank" not in used else pick(GYM_POOLS["accessories"], used)
        blocks.extend([
            {"name": "Lower Strength 1", "details": f"{low1} — {set_text} x {rep_text}", "time": "10-12 min"},
            {"name": "Lower Strength 2", "details": f"{low2} — 3 sets x 8-10 reps", "time": "8-10 min"},
            {"name": "Lower Strength 3", "details": f"{low3} — 3 sets x 8-12 reps", "time": "8 min"},
            {"name": "Core / Stability", "details": f"{core} — 2-3 sets", "time": "5 min"},
        ])

    elif structure == "circuit":
        ex1 = pick(GYM_POOLS["strength_lower"], used)
        ex2 = pick(GYM_POOLS["strength_upper_push"], used)
        ex3 = pick(GYM_POOLS["strength_upper_pull"], used)
        ex4 = pick(GYM_POOLS["accessories"], used)
        ex5 = "Plank"
        blocks.extend([
            {
                "name": "Main Circuit",
                "details": (
                    f"3-4 rounds: {ex1} x 10, {ex2} x 10, {ex3} x 10, "
                    f"{ex4} x 12, {ex5} x 30-40 sec"
                ),
                "time": "18-24 min",
            }
        ])

    elif structure == "athletic":
        ex1 = pick(GYM_POOLS["athletic"], used)
        ex2 = pick(GYM_POOLS["athletic"], used)
        ex3 = pick(GYM_POOLS["strength_lower"], used)
        ex4 = pick(GYM_POOLS["strength_upper_pull"], used)
        ex5 = pick(GYM_POOLS["athletic"], used)
        blocks.extend([
            {"name": "Power Prep", "details": f"{ex1} — 3 sets x 4-6 reps", "time": "6-8 min"},
            {"name": "Explosive Block", "details": f"{ex2} — 3 sets x 4-6 reps", "time": "6-8 min"},
            {"name": "Strength Block 1", "details": f"{ex3} — 3-4 sets x 5-8 reps", "time": "8-10 min"},
            {"name": "Strength Block 2", "details": f"{ex4} — 3 sets x 8 reps", "time": "8 min"},
            {"name": "Athletic Stability", "details": f"{ex5} — 2-3 sets", "time": "5-6 min"},
        ])

    elif structure == "sport_specific":
        sport = answers.get("target_sport", "sport")
        ex1 = "Med Ball Rotational Throw" if sport == "tennis" else pick(GYM_POOLS["athletic"], used)
        ex2 = "Split Squat" if sport == "tennis" else pick(GYM_POOLS["strength_lower"], used)
        ex3 = "Single-Arm Cable Row" if sport == "tennis" else pick(GYM_POOLS["strength_upper_pull"], used)
        ex4 = "Push Press" if sport == "running" else "Landmine Press"
        ex5 = "Pallof Press"
        blocks.extend([
            {"name": "Sport Prep", "details": f"{ex1} — 3 sets x 5/side", "time": "6-8 min"},
            {"name": "Strength Block 1", "details": f"{ex2} — 3 sets x 6-8/side", "time": "8-10 min"},
            {"name": "Strength Block 2", "details": f"{ex3} — 3 sets x 8-10 reps", "time": "8 min"},
            {"name": "Athletic Transfer", "details": f"{ex4} — 3 sets x 5-6 reps", "time": "7-8 min"},
            {"name": "Core / Injury Prevention", "details": f"{ex5} — 3 sets x 10/side", "time": "5 min"},
        ])

    # Time scaling
    if minutes <= 30:
        blocks = blocks[:4]
        notes.append("Short-session version selected: fewer blocks, higher efficiency.")
    elif minutes <= 45:
        notes.append("Moderate session length: enough for main work and one accessory block.")
    elif minutes >= 70:
        cond = pick(GYM_POOLS["conditioning"], used)
        blocks.append({"name": "Conditioning Finisher", "details": cond, "time": "6-10 min"})
        notes.append("Longer session detected, so an extra finisher was included.")

    # Injury adjustments
    if risk == "high":
        notes.append("High caution: keep effort controlled and avoid painful movements.")
        notes.append("Because you mentioned stronger pain/recent injury, this session should stay conservative.")
    elif risk == "medium":
        notes.append("Use controlled loads and reduce range of motion if needed.")

    blocks.append({"name": "Cooldown", "details": pick(GYM_POOLS["cooldown"], used), "time": "3-5 min"})

    alternatives = [
        "If equipment is busy, swap barbells for dumbbells or machines.",
        "If energy feels low, reduce one set from each main exercise.",
        "If form breaks down, lower the load and keep the same movement pattern.",
    ]

    coaching = [
        "Use a weight that challenges you while keeping good form.",
        "Rest around 60-90 sec for most sets, and 90-150 sec for heavier lifts.",
        "Move with control on the way down and intent on the way up.",
    ]

    return {
        "title": session_title,
        "summary": f"Goal: {goal} | Level: {level} | Time: {minutes} min",
        "blocks": blocks,
        "notes": notes,
        "coaching": coaching,
        "alternatives": alternatives,
    }


# =========================================================
# RUNNING SESSION GENERATOR
# =========================================================

def choose_run_family(answers: Dict) -> str:
    goal = answers.get("running_goal", "improve fitness")
    pref = answers.get("run_type_preference", "easy run")
    level = answers.get("experience_level", "beginner")
    minutes = safe_int_default(answers.get("available_minutes"), 30)

    if pref != "easy run":
        return pref
    if level == "beginner" and minutes <= 30:
        return "run_walk"
    if goal in {"run 5k", "run 10k", "get faster"} and minutes >= 35:
        return "intervals"
    if goal in {"half marathon", "marathon", "run longer"} and minutes >= 55:
        return "long run"
    return "easy run"


def generate_run_blocks(family: str, answers: Dict) -> List[Dict]:
    minutes = safe_int_default(answers.get("available_minutes"), 30)
    level = answers.get("experience_level", "beginner")

    blocks = []
    blocks.append({"name": "Warm-up", "details": pick(RUNNING_WARMUPS), "time": "5-8 min"})
    blocks.append({"name": "Dynamic Prep", "details": ", ".join(random.sample(RUNNING_DYNAMIC, 3)), "time": "2-4 min"})

    if family == "run_walk":
        blocks.append({
            "name": "Main Run Block",
            "details": "8 rounds: 90 sec easy jog + 60 sec walk",
            "time": "18-20 min",
        })
        blocks.append({"name": "Cooldown", "details": "Walk 3-5 min", "time": "3-5 min"})

    elif family == "easy run":
        main_time = max(15, minutes - 12)
        blocks.append({
            "name": "Main Run Block",
            "details": f"{main_time} min easy conversational run",
            "time": f"{main_time} min",
        })
        if level_rank(level) >= 2 and minutes >= 35:
            blocks.append({
                "name": "Strides",
                "details": "4 x 20 sec relaxed fast strides with easy walk/jog back",
                "time": "4-6 min",
            })
        blocks.append({"name": "Cooldown", "details": "Easy jog or walk", "time": "3-5 min"})

    elif family == "intervals":
        if minutes <= 30:
            main = "6 x 1 min strong effort / 90 sec easy jog"
        elif minutes <= 45:
            main = "5 x 3 min strong controlled effort / 2 min easy jog"
        else:
            main = "6 x 3 min strong effort / 90 sec easy jog"
        blocks.append({"name": "Main Run Block", "details": main, "time": "16-28 min"})
        blocks.append({"name": "Cooldown", "details": "Easy jog then walk", "time": "6-8 min"})

    elif family == "tempo":
        tempo_time = 12 if minutes <= 35 else 20 if minutes <= 50 else 25
        blocks.append({
            "name": "Main Run Block",
            "details": f"{tempo_time} min tempo run at controlled hard effort",
            "time": f"{tempo_time} min",
        })
        if minutes >= 45:
            blocks.append({"name": "Strides", "details": "4 x 20 sec strides", "time": "3-4 min"})
        blocks.append({"name": "Cooldown", "details": "Easy jog then walk", "time": "6-8 min"})

    elif family == "long run":
        long_time = max(35, minutes - 12)
        blocks.append({
            "name": "Main Run Block",
            "details": f"{long_time} min steady easy long run",
            "time": f"{long_time} min",
        })
        blocks.append({"name": "Cooldown", "details": "Walk 3-5 min", "time": "3-5 min"})

    elif family == "progression":
        main_time = max(20, minutes - 12)
        blocks.append({
            "name": "Main Run Block",
            "details": f"{main_time} min progression run: start easy and finish moderately strong",
            "time": f"{main_time} min",
        })
        blocks.append({"name": "Cooldown", "details": "Easy jog then walk", "time": "4-6 min"})

    elif family == "recovery":
        rec_time = max(15, minutes - 12)
        blocks.append({
            "name": "Main Run Block",
            "details": f"{rec_time} min very easy recovery run",
            "time": f"{rec_time} min",
        })
        blocks.append({"name": "Cooldown", "details": "Walk 3-4 min", "time": "3-4 min"})

    else:
        blocks.append({
            "name": "Main Run Block",
            "details": f"{max(15, minutes - 12)} min easy run",
            "time": f"{max(15, minutes - 12)} min",
        })
        blocks.append({"name": "Cooldown", "details": "Walk 3-5 min", "time": "3-5 min"})

    return blocks


def generate_running_session(answers: Dict) -> Dict:
    minutes = safe_int_default(answers.get("available_minutes"), 30)
    level = answers.get("experience_level", "beginner")
    family = choose_run_family(answers)
    goal = answers.get("running_goal", answers.get("target_distance", "improve fitness"))
    risk = injury_risk_tag(answers)

    blocks = generate_run_blocks(family, answers)
    notes = []
    coaching = []
    alternatives = []

    if answers.get("running_surface") == "treadmill":
        notes.append("Treadmill version: use incline 0.5-1.0% if you want a more outdoor-like feel.")
    elif answers.get("running_surface") == "track":
        notes.append("Track surface can help pacing, but stay relaxed early in the session.")

    if risk == "high":
        notes.append("High caution: avoid hard pace work if pain is active.")
        notes.append("Switch to easy jog/walk if symptoms increase during the session.")
        # downgrade session
        if family in {"intervals", "tempo", "progression"}:
            blocks = [
                {"name": "Warm-up", "details": "5 min brisk walk + mobility", "time": "5 min"},
                {"name": "Main Run Block", "details": f"{max(12, minutes - 10)} min easy run/walk by feel", "time": f"{max(12, minutes - 10)} min"},
                {"name": "Cooldown", "details": "Walk 3-5 min", "time": "3-5 min"},
            ]
            notes.append("Because you mentioned stronger pain/recent injury, intensity was reduced.")
    elif risk == "medium":
        notes.append("Keep effort controlled and stop if pain sharpens.")

    coaching = [
        "Run by effort if pace is uncertain: easy means you can still talk.",
        "Stay relaxed in the shoulders and keep your stride smooth.",
        "For harder sessions, start controlled rather than too fast.",
    ]

    alternatives = [
        "If legs feel heavy, convert this into an easy run.",
        "If you are on treadmill, you can use time instead of distance exactly as written.",
        "If breathing gets too hard too early, slow down and keep the structure.",
    ]

    return {
        "title": "Running Training Session",
        "summary": f"Goal: {goal} | Level: {level} | Time: {minutes} min | Session: {family}",
        "blocks": blocks,
        "notes": notes,
        "coaching": coaching,
        "alternatives": alternatives,
    }


# =========================================================
# TENNIS SESSION GENERATOR
# =========================================================

def split_tennis_time(minutes: int, setup: str, style: str) -> List[int]:
    if minutes <= 35:
        return [5, 8, 8, 6, 8]
    if minutes <= 50:
        return [5, 10, 10, 10, 10]
    if minutes <= 65:
        return [5, 10, 10, 5, 10, 10, 10]
    if minutes <= 85:
        return [8, 12, 12, 8, 12, 12, 12]
    return [10, 15, 15, 10, 15, 15, 15]


def tennis_drill_from_goal(goal: str, setup: str) -> List[str]:
    if setup == "wall":
        return TENNIS_DRILLS["wall"]

    mapping = {
        "consistency": TENNIS_DRILLS["rally"] + TENNIS_DRILLS["forehand"] + TENNIS_DRILLS["backhand"],
        "technique": TENNIS_DRILLS["forehand"] + TENNIS_DRILLS["backhand"] + TENNIS_DRILLS["footwork"],
        "serve": TENNIS_DRILLS["serve"] + TENNIS_DRILLS["pointplay"],
        "footwork": TENNIS_DRILLS["footwork"] + TENNIS_DRILLS["rally"],
        "match practice": TENNIS_DRILLS["pointplay"] + TENNIS_DRILLS["rally"],
        "all-around": (
            TENNIS_DRILLS["forehand"] + TENNIS_DRILLS["backhand"] + TENNIS_DRILLS["volley"] +
            TENNIS_DRILLS["serve"] + TENNIS_DRILLS["rally"] + TENNIS_DRILLS["pointplay"]
        ),
        "forehand": TENNIS_DRILLS["forehand"] + TENNIS_DRILLS["rally"],
        "backhand": TENNIS_DRILLS["backhand"] + TENNIS_DRILLS["rally"],
        "return": TENNIS_DRILLS["return"] + TENNIS_DRILLS["serve"],
    }
    return mapping.get(goal, TENNIS_DRILLS["rally"] + TENNIS_DRILLS["serve"])


def generate_tennis_blocks(answers: Dict) -> List[Dict]:
    minutes = safe_int_default(answers.get("available_minutes"), 60)
    setup = answers.get("tennis_setup", "partner")
    goal = answers.get("tennis_goal", answers.get("tennis_focus_area", "all-around"))
    style = answers.get("tennis_session_style", "mixed")
    focus = answers.get("tennis_focus_area", goal)

    times = split_tennis_time(minutes, setup, style)
    blocks = []
    used = set()

    warm = pick(TENNIS_WARMUPS, used)
    blocks.append({"name": "Warm-up", "details": warm, "time": f"{times[0]} min"})

    if setup == "wall":
        wall_drills = TENNIS_DRILLS["wall"][:]
        random.shuffle(wall_drills)
        for i, t in enumerate(times[1:], start=1):
            drill = wall_drills[(i - 1) % len(wall_drills)]
            block_name = f"Wall Drill {i}"
            blocks.append({"name": block_name, "details": drill, "time": f"{t} min"})
        return blocks

    if setup == "serves_only":
        serve_pool = TENNIS_DRILLS["serve"] + ["Shadow service motion", "Serve + shadow first ball pattern"]
        for i, t in enumerate(times[1:], start=1):
            drill = random.choice(serve_pool)
            block_name = "Serve Block" if i < len(times) - 1 else "Pressure Serving"
            blocks.append({"name": block_name, "details": drill, "time": f"{t} min"})
        return blocks

    # Partner / coach / machine sessions
    drill_pool = tennis_drill_from_goal(goal, setup)

    # smart sequence if all-around around 60 minutes
    if goal == "all-around" and 55 <= minutes <= 65 and setup in {"partner", "coach", "ball_machine"}:
        return [
            {"name": "Warm-up", "details": "Dynamic warm-up and footwork prep", "time": "5 min"},
            {"name": "Forehand Block", "details": "Crosscourt forehand rally", "time": "10 min"},
            {"name": "Backhand Block", "details": "Crosscourt backhand rally", "time": "10 min"},
            {"name": "Net Play", "details": "Volley exchanges", "time": "5 min"},
            {"name": "Rally Block", "details": "Neutral rally", "time": "10 min"},
            {"name": "Serve Block", "details": "First serve target practice", "time": "10 min"},
            {"name": "Point Play", "details": "Super tiebreak", "time": "10 min"},
        ]

    # focus-led session
    if focus == "serve":
        main_order = ["serve", "serve", "return", "pointplay", "serve", "pointplay"]
    elif focus == "forehand":
        main_order = ["forehand", "forehand", "rally", "serve", "pointplay", "footwork"]
    elif focus == "backhand":
        main_order = ["backhand", "backhand", "rally", "serve", "pointplay", "footwork"]
    elif focus == "return":
        main_order = ["return", "return", "rally", "serve", "pointplay", "footwork"]
    elif focus == "movement":
        main_order = ["footwork", "rally", "forehand", "backhand", "pointplay", "serve"]
    elif focus == "match play":
        main_order = ["rally", "serve", "pointplay", "pointplay", "return", "pointplay"]
    else:
        main_order = ["forehand", "backhand", "volley", "rally", "serve", "pointplay"]

    block_times = times[1:]
    for idx, t in enumerate(block_times):
        category = main_order[idx % len(main_order)]
        detail = random.choice(TENNIS_DRILLS.get(category, drill_pool))
        name_map = {
            "forehand": "Forehand Block",
            "backhand": "Backhand Block",
            "volley": "Net Play",
            "rally": "Rally Block",
            "serve": "Serve Block",
            "return": "Return Block",
            "pointplay": "Point Play",
            "footwork": "Footwork Block",
        }
        blocks.append({"name": name_map.get(category, "Practice Block"), "details": detail, "time": f"{t} min"})

    return blocks


def generate_tennis_session(answers: Dict) -> Dict:
    minutes = safe_int_default(answers.get("available_minutes"), 60)
    level = answers.get("experience_level", "beginner")
    goal = answers.get("tennis_goal", answers.get("tennis_focus_area", "all-around"))
    setup = answers.get("tennis_setup", "partner")
    risk = injury_risk_tag(answers)

    blocks = generate_tennis_blocks(answers)
    notes = []
    coaching = []
    alternatives = []

    if setup == "wall":
        notes.append("Wall session selected, so drills were adapted to solo practice.")
    elif setup == "serves_only":
        notes.append("Serve-only setup selected, so the session focuses on serving rhythm and targets.")
    elif setup == "ball_machine":
        notes.append("Ball machine setup can help high repetition, so prioritize quality over speed.")

    if risk == "high":
        notes.append("High caution: reduce intensity, especially on wide movement and serving volume.")
    elif risk == "medium":
        notes.append("Keep movement smooth and shorten points if discomfort grows.")

    coaching = [
        "Prioritize quality over speed, especially early in the session.",
        "Recover to balance after each shot instead of rushing.",
        "For serves, focus on rhythm and target discipline rather than maximum power every ball.",
    ]

    alternatives = [
        "If your partner level is inconsistent, switch to target-based rally goals.",
        "If you lose rhythm, shorten the rally drill and repeat the same pattern.",
        "If time runs short, finish with a shorter live-points block instead of skipping serves.",
    ]

    return {
        "title": "Tennis Practice Session",
        "summary": f"Goal: {goal} | Level: {level} | Time: {minutes} min | Setup: {setup}",
        "blocks": blocks,
        "notes": notes,
        "coaching": coaching,
        "alternatives": alternatives,
    }


# =========================================================
# MASTER SESSION GENERATOR
# =========================================================

def generate_session(answers: Dict) -> Dict:
    answers = apply_defaults(answers)
    mode = answers.get("mode")

    if mode == "gym":
        return generate_gym_session(answers)
    if mode == "running":
        return generate_running_session(answers)
    if mode == "tennis":
        return generate_tennis_session(answers)

    return {
        "title": "Training Session",
        "summary": "Mode not recognized.",
        "blocks": [],
        "notes": ["Please restart and choose gym, running, or tennis."],
        "coaching": [],
        "alternatives": [],
    }


# =========================================================
# OUTPUT FORMATTER
# =========================================================

def format_session(session: Dict) -> str:
    lines = []
    lines.append(f"## {session['title']}")
    lines.append("")
    lines.append(session["summary"])
    lines.append("")
    lines.append("### Training sequence")
    lines.append("")

    for i, block in enumerate(session["blocks"], start=1):
        lines.append(f"**{i}. {block['name']}** — {block['time']}")
        lines.append(f"- {block['details']}")
        lines.append("")

    if session.get("coaching"):
        lines.append("### Coaching notes")
        lines.append("")
        for note in session["coaching"]:
            lines.append(f"- {note}")
        lines.append("")

    if session.get("notes"):
        lines.append("### Safety / adjustments")
        lines.append("")
        for note in session["notes"]:
            lines.append(f"- {note}")
        lines.append("")

    if session.get("alternatives"):
        lines.append("### Flex options")
        lines.append("")
        for alt in session["alternatives"]:
            lines.append(f"- {alt}")
        lines.append("")

    lines.append("Type **restart** anytime to build a new session.")
    return "\n".join(lines)


# =========================================================
# CONVERSATION ENGINE
# =========================================================

def ask_next_question():
    if st.session_state.question_queue:
        next_q = st.session_state.question_queue[0]["question"]
        st.session_state.last_prompt = next_q
        add_chat("assistant", next_q)
    else:
        st.session_state.intake_done = True
        st.session_state.answers["mode"] = st.session_state.mode
        st.session_state.answers["complexity"] = st.session_state.user_complexity_level
        st.session_state.answers = apply_defaults(st.session_state.answers)
        session = generate_session(st.session_state.answers)
        st.session_state.generated_session = session
        st.session_state.session_generated = True
        add_chat("assistant", format_session(session))


def restart_planner():
    st.session_state.chat_history = []
    st.session_state.answers = {}
    st.session_state.current_step = "mode"
    st.session_state.question_queue = []
    st.session_state.session_generated = False
    st.session_state.generated_session = None
    st.session_state.user_complexity_level = "basic"
    st.session_state.mode = None
    st.session_state.intake_done = False
    st.session_state.last_prompt = None
    add_chat(
        "assistant",
        """
# Sportze.AI

Let’s build a new session.

Type what you want to train today:
- **gym**
- **running**
- **tennis**
        """.strip(),
    )


def handle_mode_input(user_text: str):
    mode = infer_mode_from_text(user_text)

    if not mode:
        add_chat(
            "assistant",
            "I didn’t fully catch that. Please type **gym**, **running**, or **tennis**."
        )
        return

    st.session_state.mode = mode
    st.session_state.user_complexity_level = infer_complexity(mode, user_text)
    st.session_state.answers["initial_request"] = user_text
    st.session_state.answers["mode"] = mode
    st.session_state.answers["complexity"] = st.session_state.user_complexity_level

    # Smart early extraction from first input
    early_minutes = parse_minutes(user_text)
    if early_minutes:
        st.session_state.answers["available_minutes"] = early_minutes

    early_level = parse_level(user_text)
    if early_level:
        st.session_state.answers["experience_level"] = early_level

    if mode == "running":
        if "5k" in normalize_text(user_text):
            st.session_state.answers["running_goal"] = "run 5k"
            st.session_state.answers["target_distance"] = "5k"
        elif "10k" in normalize_text(user_text):
            st.session_state.answers["running_goal"] = "run 10k"
            st.session_state.answers["target_distance"] = "10k"
        elif "half marathon" in normalize_text(user_text):
            st.session_state.answers["target_distance"] = "half marathon"
        elif "marathon" in normalize_text(user_text):
            st.session_state.answers["target_distance"] = "marathon"

    if mode == "tennis":
        if "serve" in normalize_text(user_text):
            st.session_state.answers["tennis_goal"] = "serve"
            st.session_state.answers["tennis_focus_area"] = "serve"
        elif "backhand" in normalize_text(user_text):
            st.session_state.answers["tennis_goal"] = "backhand"
            st.session_state.answers["tennis_focus_area"] = "backhand"
        elif "forehand" in normalize_text(user_text):
            st.session_state.answers["tennis_goal"] = "forehand"
            st.session_state.answers["tennis_focus_area"] = "forehand"

    if mode == "gym":
        t = normalize_text(user_text)
        if "general gym" in t or t == "gym" or "workout" in t:
            st.session_state.user_complexity_level = "basic"
            st.session_state.answers["complexity"] = "basic"
        if "sport-specific" in t or "sport specific" in t:
            st.session_state.user_complexity_level = "advanced"
            st.session_state.answers["complexity"] = "advanced"

    add_chat(
        "assistant",
        f"Got it — you want **{mode}** training. I’ll ask a few smart questions and then build your session."
    )

    st.session_state.question_queue = build_question_queue(
        mode,
        st.session_state.user_complexity_level,
        user_text
    )

    # remove already-answered keys from queue
    filtered = []
    for q in st.session_state.question_queue:
        key = q["key"]
        if key in st.session_state.answers and st.session_state.answers[key] not in [None, "", "not sure"]:
            continue
        filtered.append(q)
    st.session_state.question_queue = filtered

    st.session_state.current_step = "intake"
    ask_next_question()


def handle_intake_input(user_text: str):
    if not st.session_state.question_queue:
        return

    current = st.session_state.question_queue.pop(0)
    key = current["key"]
    parser = current["parser"]
    parsed = parse_answer(parser, user_text)

    # store parsed answer
    if key == "injury_status":
        injury_text, pain_level, area = parsed
        st.session_state.answers["injury_status"] = injury_text
        st.session_state.answers["pain_level"] = pain_level
        st.session_state.answers["injury_area"] = area
    else:
        st.session_state.answers[key] = parsed

    # normalize aliases
    if key == "run_type_preference":
        st.session_state.answers["run_type_preference"] = parsed
    if key == "tennis_focus_area" and "tennis_goal" not in st.session_state.answers:
        st.session_state.answers["tennis_goal"] = parsed
    if key == "tennis_goal" and "tennis_focus_area" not in st.session_state.answers:
        st.session_state.answers["tennis_focus_area"] = parsed

    # smart skip logic
    smart_skip_followups()

    # continue
    if st.session_state.question_queue:
        ask_next_question()
    else:
        st.session_state.answers["mode"] = st.session_state.mode
        st.session_state.answers["complexity"] = st.session_state.user_complexity_level
        st.session_state.answers = apply_defaults(st.session_state.answers)
        session = generate_session(st.session_state.answers)
        st.session_state.generated_session = session
        st.session_state.session_generated = True
        add_chat("assistant", format_session(session))


def smart_skip_followups():
    mode = st.session_state.mode
    answers = st.session_state.answers
    queue = st.session_state.question_queue

    filtered = []

    for q in queue:
        # if minutes already captured
        if q["key"] == "available_minutes" and answers.get("available_minutes"):
            continue
        if q["key"] == "experience_level" and answers.get("experience_level"):
            continue
        if q["key"] == "frequency_per_week" and answers.get("frequency_per_week"):
            continue

        # running basic person shouldn't get advanced pace dependence
        if mode == "running" and answers.get("experience_level") == "beginner" and q["key"] == "pace_info":
            continue

        # tennis wall skips partner-style assumptions? keep style still okay
        if mode == "tennis" and answers.get("tennis_setup") == "wall" and q["key"] == "tennis_session_style":
            continue

        filtered.append(q)

    st.session_state.question_queue = filtered


# =========================================================
# REGENERATION / FOLLOW-UP ADJUSTMENTS
# =========================================================

def detect_followup_modification(text: str) -> bool:
    t = normalize_text(text)
    triggers = [
        "change", "make it", "adjust", "instead", "more", "less",
        "harder", "easier", "shorter", "longer", "focus", "add",
        "remove", "serve", "backhand", "forehand", "explosive",
        "beginner", "advanced", "minutes", "30", "45", "60", "90"
    ]
    return any(word in t for word in triggers)


def apply_followup_modification(text: str):
    t = normalize_text(text)
    answers = st.session_state.answers.copy()

    m = parse_minutes(t)
    if m:
        answers["available_minutes"] = m

    lvl = parse_level(t)
    if lvl:
        answers["experience_level"] = lvl

    freq = parse_frequency(t)
    if freq:
        answers["frequency_per_week"] = freq

    if st.session_state.mode == "gym":
        if "upper" in t:
            answers["gym_focus"] = "upper_body"
        elif "lower" in t or "legs" in t:
            answers["gym_focus"] = "lower_body"
        elif "full" in t:
            answers["gym_focus"] = "full_body"
        elif "balanced" in t:
            answers["gym_focus"] = "balanced"

        if "muscle" in t:
            answers["gym_goal"] = "build muscle"
        elif "strong" in t or "strength" in t:
            answers["gym_goal"] = "get stronger"
        elif "fat" in t:
            answers["gym_goal"] = "lose fat"
        elif "athletic" in t or "explosive" in t:
            answers["gym_goal"] = "athletic performance"
            answers["complexity"] = "advanced"

    elif st.session_state.mode == "running":
        if "easy" in t:
            answers["run_type_preference"] = "easy run"
        elif "interval" in t:
            answers["run_type_preference"] = "intervals"
        elif "tempo" in t:
            answers["run_type_preference"] = "tempo"
        elif "long run" in t or ("long" in t and "run" in t):
            answers["run_type_preference"] = "long run"
        elif "progression" in t:
            answers["run_type_preference"] = "progression"
        elif "recovery" in t:
            answers["run_type_preference"] = "recovery"

        if "5k" in t:
            answers["target_distance"] = "5k"
            answers["running_goal"] = "run 5k"
        elif "10k" in t:
            answers["target_distance"] = "10k"
            answers["running_goal"] = "run 10k"
        elif "half" in t:
            answers["target_distance"] = "half marathon"
        elif "marathon" in t:
            answers["target_distance"] = "marathon"

    elif st.session_state.mode == "tennis":
        if "serve" in t:
            answers["tennis_goal"] = "serve"
            answers["tennis_focus_area"] = "serve"
        elif "forehand" in t:
            answers["tennis_goal"] = "forehand"
            answers["tennis_focus_area"] = "forehand"
        elif "backhand" in t:
            answers["tennis_goal"] = "backhand"
            answers["tennis_focus_area"] = "backhand"
        elif "return" in t:
            answers["tennis_goal"] = "return"
            answers["tennis_focus_area"] = "return"
        elif "footwork" in t or "movement" in t:
            answers["tennis_goal"] = "footwork"
            answers["tennis_focus_area"] = "movement"
        elif "match" in t:
            answers["tennis_goal"] = "match practice"
            answers["tennis_focus_area"] = "match play"

        if "wall" in t:
            answers["tennis_setup"] = "wall"
        elif "partner" in t:
            answers["tennis_setup"] = "partner"
        elif "coach" in t:
            answers["tennis_setup"] = "coach"
        elif "machine" in t:
            answers["tennis_setup"] = "ball_machine"

    st.session_state.answers = apply_defaults(answers)
    session = generate_session(st.session_state.answers)
    st.session_state.generated_session = session
    add_chat("assistant", "Updated — I adjusted your session based on your last message.")
    add_chat("assistant", format_session(session))


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown("## Controls")
    if st.button("Restart planner"):
        restart_planner()
        st.rerun()

    st.markdown("---")
    st.markdown("### Current mode")
    st.write(st.session_state.mode or "Not chosen yet")

    st.markdown("### Complexity")
    st.write(st.session_state.user_complexity_level)

    if st.session_state.answers:
        st.markdown("### Saved answers")
        st.json(st.session_state.answers)

# =========================================================
# MAIN UI
# =========================================================

render_chat()

user_prompt = st.chat_input("Type your answer here...")

if user_prompt:
    add_chat("user", user_prompt)

    if normalize_text(user_prompt) == "restart":
        restart_planner()
        st.rerun()

    if st.session_state.current_step == "mode":
        handle_mode_input(user_prompt)

    elif st.session_state.current_step == "intake":
        handle_intake_input(user_prompt)

    elif st.session_state.session_generated:
        if detect_followup_modification(user_prompt):
            apply_followup_modification(user_prompt)
        else:
            add_chat(
                "assistant",
                "Your session is already built. You can type something like **make it 45 minutes**, **focus more on serve**, **make it easier**, or type **restart** for a new one."
            )

    st.rerun()
