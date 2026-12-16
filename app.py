import random
import time
import streamlit as st

st.set_page_config(
    page_title="Memory & Matching Game",
    page_icon="🧠",
    layout="centered",
)

# Custom CSS for a cleaner, modern card-game look
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 760px;
    }
    .game-header {
        text-align: center;
        margin-bottom: 1.25rem;
    }
    .game-header h1 {
        margin-bottom: 0.2rem;
        font-size: 2.2rem;
    }
    .game-header p {
        color: #6b7280;
        margin-top: 0;
        font-size: 0.95rem;
    }
    /* Style all grid card buttons */
    div[data-testid="stHorizontalBlock"] button[kind="secondary"] {
        height: 82px;
        font-size: 2rem;
        border-radius: 12px;
        border: 2px solid #e5e7eb;
        transition: transform 0.12s ease, box-shadow 0.12s ease;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.06);
    }
    div[data-testid="stHorizontalBlock"] button[kind="secondary"]:hover:not(:disabled) {
        transform: translateY(-2px);
        box-shadow: 0 6px 14px rgba(0, 0, 0, 0.1);
        border-color: #6366f1;
    }
    /* Matched (disabled) cards */
    div[data-testid="stHorizontalBlock"] button[kind="secondary"]:disabled {
        background-color: #ecfdf5;
        border-color: #10b981;
        color: #065f46;
        opacity: 0.92;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

LEVELS = {
    "Easy (2x4 - 4 pairs)": (2, 4, ["🐶", "🐱", "🐼", "🦊"]),
    "Medium (4x4 - 8 pairs)": (4, 4, ["🐶", "🐱", "🐼", "🦊", "🦁", "🐸", "🐵", "🐧"]),
    "Hard (4x6 - 12 pairs)": (4, 6, ["🐶", "🐱", "🐼", "🦊", "🦁", "🐸", "🐵", "🐧", "🐯", "🐨", "🐘", "🦄"]),
}

st.markdown(
    """
    <div class="game-header">
        <h1>🧠 Memory & Matching</h1>
        <p>Flip two cards at a time to find every matching pair.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "scoreboard" not in st.session_state:
    st.session_state.scoreboard = []

# Top controls
ctrl_col1, ctrl_col2 = st.columns([3, 1], vertical_alignment="bottom")
level_name = ctrl_col1.selectbox("Difficulty", list(LEVELS.keys()), index=1)
rows, cols, symbols = LEVELS[level_name]


def init_game():
    deck = (symbols * 2)[: rows * cols]
    random.shuffle(deck)
    st.session_state.deck = deck
    st.session_state.revealed = [False] * len(deck)
    st.session_state.matched = [False] * len(deck)
    st.session_state.selected = []
    st.session_state.moves = 0
    st.session_state.hits = 0
    st.session_state.start_time = None
    st.session_state.end_time = None
    st.session_state.score_recorded = False
    st.session_state.current_level = level_name


if "deck" not in st.session_state or st.session_state.get("current_level") != level_name:
    init_game()

if ctrl_col2.button("🔄 New Game", use_container_width=True):
    init_game()
    st.rerun()

# Live stats bar
total_pairs = len(st.session_state.deck) // 2
matched_pairs = sum(st.session_state.matched) // 2
accuracy = (
    round((st.session_state.hits / st.session_state.moves) * 100)
    if st.session_state.moves > 0
    else 0
)

best_for_level = [
    entry["moves"]
    for entry in st.session_state.scoreboard
    if entry["Level"] == level_name
]
best_moves_str = f"{min(best_for_level)} moves" if best_for_level else "—"

m1, m2, m3, m4 = st.columns(4)
m1.metric("Moves", st.session_state.moves)
m2.metric("Pairs", f"{matched_pairs} / {total_pairs}")
m3.metric("Accuracy", f"{accuracy}%")
m4.metric("Best", best_moves_str)

st.divider()


def handle_click(idx):
    if st.session_state.matched[idx] or st.session_state.revealed[idx]:
        return
    if len(st.session_state.selected) >= 2:
        return

    if st.session_state.start_time is None:
        st.session_state.start_time = time.time()

    st.session_state.revealed[idx] = True
    st.session_state.selected.append(idx)

    if len(st.session_state.selected) == 2:
        st.session_state.moves += 1
        a, b = st.session_state.selected
        if st.session_state.deck[a] == st.session_state.deck[b]:
            st.session_state.matched[a] = True
            st.session_state.matched[b] = True
            st.session_state.hits += 1
            st.session_state.selected = []
            if all(st.session_state.matched):
                st.session_state.end_time = time.time()


# Render card grid
for r in range(rows):
    grid_cols = st.columns(cols)
    for c in range(cols):
        idx = r * cols + c
        show_face = st.session_state.revealed[idx] or st.session_state.matched[idx]
        label = st.session_state.deck[idx] if show_face else "❔"
        disabled = st.session_state.matched[idx]
        grid_cols[c].button(
            label,
            key=f"card_{level_name}_{idx}",
            disabled=disabled,
            use_container_width=True,
            on_click=handle_click,
            args=(idx,),
        )

# If two mismatched cards are currently open, keep them visible briefly, then flip back
if len(st.session_state.selected) == 2:
    a, b = st.session_state.selected
    if st.session_state.deck[a] != st.session_state.deck[b]:
        time.sleep(0.85)
        st.session_state.revealed[a] = False
        st.session_state.revealed[b] = False
        st.session_state.selected = []
        st.rerun()

# Win state + record score
if all(st.session_state.matched):
    elapsed = (
        round(st.session_state.end_time - st.session_state.start_time, 1)
        if st.session_state.start_time and st.session_state.end_time
        else 0.0
    )
    if not st.session_state.score_recorded:
        st.session_state.scoreboard.append(
            {
                "Game": len(st.session_state.scoreboard) + 1,
                "Level": level_name,
                "moves": st.session_state.moves,
                "Accuracy": f"{accuracy}%",
                "Time (s)": elapsed,
            }
        )
        st.session_state.score_recorded = True
        st.balloons()

    st.success(
        f"You matched all {total_pairs} pairs in **{st.session_state.moves} moves** "
        f"({accuracy}% accuracy, {elapsed}s)!"
    )

# Scoreboard section
st.divider()
st.subheader("🏆 Scoreboard")
if st.session_state.scoreboard:
    display_rows = [
        {
            "Game #": row["Game"],
            "Difficulty": row["Level"],
            "Moves": row["moves"],
            "Accuracy": row["Accuracy"],
            "Time (s)": row["Time (s)"],
        }
        for row in reversed(st.session_state.scoreboard)
    ]
    st.dataframe(display_rows, use_container_width=True, hide_index=True)
else:
    st.info("Complete a game to record your score on the scoreboard!")
