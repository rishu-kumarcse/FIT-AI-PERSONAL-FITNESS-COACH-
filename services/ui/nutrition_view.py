import html
import os
import streamlit as st
from services.coaching.nutrition_coach import (
    ACTIVITY_MULTIPLIERS,
    calculate_targets,
    get_nutrition_reply,
)


QUICK_PROMPTS = [
    ("Full-Day Meal Plan", "Give me a full day meal plan tailored to my profile."),
    ("Pre-Workout Fuel", "What should I eat before my workout and when?"),
    ("Post-Workout Recovery", "What should I eat after my workout for best recovery?"),
    ("Supplement Stack", "Which supplements are actually worth taking for my goal?"),
    ("Creatine Guide", "How should I take creatine monohydrate safely and effectively?"),
    ("Top Protein Foods", "List the best high-protein foods and snacks for my diet."),
]


def _resolve_groq_key() -> str:
    session_key = (st.session_state.get("custom_groq_api_key") or "").strip()
    if session_key:
        return session_key
    env_key = (os.environ.get("GROQ_API_KEY") or "").strip()
    if env_key:
        return env_key
    try:
        if hasattr(st, "secrets") and "GROQ_API_KEY" in st.secrets:
            return str(st.secrets["GROQ_API_KEY"]).strip()
    except Exception:
        pass
    return ""


def render_nutrition_chatbot():
    api_key = _resolve_groq_key()
    engine_cls = "live" if api_key else ""
    engine_label = "GROQ AI LIVE" if api_key else "SMART LOCAL ENGINE"

    st.markdown(
        f'<div class="sec-header" style="margin-top:0.2rem;">'
        f'<div class="sec-title">Nutrition &amp; Supplement Coach</div>'
        f'<div class="status-pill {engine_cls}"><span class="pulse-dot"></span>{engine_label}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Profile Controls Card
    c1, c2, c3, c4 = st.columns([0.85, 1.15, 1.0, 1.3], gap="small")
    with c1:
        weight_kg = st.number_input("Weight (kg)", min_value=35, max_value=220, value=70, step=1, key="nut_weight")
    with c2:
        goal = st.selectbox(
            "Goal",
            ["Muscle Gain", "Fat Loss", "Strength & Performance", "Maintenance / Recomp"],
            key="nut_goal",
        )
    with c3:
        diet = st.selectbox(
            "Diet Type",
            ["Non-Vegetarian", "Vegetarian", "Eggetarian", "Vegan"],
            key="nut_diet",
        )
    with c4:
        activity = st.selectbox(
            "Activity Level",
            list(ACTIVITY_MULTIPLIERS.keys()),
            index=2,
            key="nut_activity",
        )

    allergies = st.text_input(
        "Allergies / Food Preferences (Optional)",
        placeholder="e.g. lactose-free, no peanuts, Indian meals preferred",
        key="nut_allergies",
    )

    targets = calculate_targets(weight_kg, goal, activity)
    profile = {
        "weight_kg": weight_kg,
        "goal": goal,
        "diet": diet,
        "activity": activity,
        "allergies": allergies,
        "targets": targets,
    }

    # Live Calculated Macro HUD Strip
    st.markdown(
        f'<div class="macro-grid">'
        f'<div class="kpi-card accent"><div class="kpi-lbl">Daily Calories</div><div class="kpi-val">{targets["calories"]:,} <span class="macro-unit">kcal</span></div></div>'
        f'<div class="kpi-card cyan"><div class="kpi-lbl">Protein Target</div><div class="kpi-val">{targets["protein_g"]} <span class="macro-unit">g</span></div></div>'
        f'<div class="kpi-card"><div class="kpi-lbl">Carbohydrates</div><div class="kpi-val">{targets["carbs_g"]} <span class="macro-unit">g</span></div></div>'
        f'<div class="kpi-card"><div class="kpi-lbl">Healthy Fats</div><div class="kpi-val">{targets["fat_g"]} <span class="macro-unit">g</span></div></div>'
        f'<div class="kpi-card"><div class="kpi-lbl">Hydration</div><div class="kpi-val">{targets["water_l"]} <span class="macro-unit">L</span></div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Optional Groq API key configuration (session-only)
    with st.expander("Optional: Connect Groq API Key for live LLM chat", expanded=False):
        st.text_input(
            "Groq API Key (stored only in this browser session)",
            type="password",
            key="custom_groq_api_key",
            placeholder="gsk_...",
        )
        st.caption(
            "Works immediately without a key using the built-in personalized nutrition & supplement engine. "
            "Adding a Groq API key upgrades replies to live conversational LLM answers."
        )

    # Quick Prompt Chips
    st.markdown('<div class="sb-section-label" style="margin-top:0.6rem;">Quick Questions</div>', unsafe_allow_html=True)
    queued_prompt = None
    qp_cols = st.columns(3, gap="small")
    for idx, (label, prompt_text) in enumerate(QUICK_PROMPTS):
        with qp_cols[idx % 3]:
            if st.button(label, key=f"nut_qp_{idx}", width="stretch"):
                queued_prompt = prompt_text

    # Initialize chat state
    if "nutrition_messages" not in st.session_state:
        st.session_state.nutrition_messages = [
            {
                "role": "assistant",
                "content": (
                    f"Welcome to the **FIT-AI-PERSONAL-FITNESS-COACH** Nutrition & Supplement Desk! "
                    f"Based on your current profile (**{weight_kg} kg · {goal} · {diet}**), your starting target is "
                    f"**{targets['calories']} kcal** and **{targets['protein_g']} g protein/day**.\n\n"
                    f"Ask me anything about meal plans, pre/post-workout nutrition, protein foods, creatine, whey, vitamins, or recovery — or click a quick question above."
                ),
                "mode": engine_label,
            }
        ]

    # Chat Header + Clear Button
    hdr_col, clr_col = st.columns([4, 1])
    with hdr_col:
        st.markdown('<div class="sb-section-label" style="margin-top:0.9rem;">Coach Conversation</div>', unsafe_allow_html=True)
    with clr_col:
        if st.button("Clear Chat", key="nut_clear_btn", width="stretch"):
            st.session_state.pop("nutrition_messages", None)
            st.rerun()

    # Render Messages
    chat_box = st.container()
    with chat_box:
        for msg in st.session_state.nutrition_messages:
            avatar = "⚡" if msg["role"] == "assistant" else "🧑"
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])
                if msg["role"] == "assistant" and msg.get("mode"):
                    st.caption(f"Answered via {html.escape(msg['mode'])}")

    # Accept chat input or quick prompt
    user_prompt = st.chat_input("Ask about meals, protein, creatine, whey, fat loss, or supplements...")
    active_prompt = queued_prompt or user_prompt

    if active_prompt:
        st.session_state.nutrition_messages.append({"role": "user", "content": active_prompt})
        with chat_box:
            with st.chat_message("user", avatar="🧑"):
                st.markdown(active_prompt)
            with st.chat_message("assistant", avatar="⚡"):
                with st.spinner("Building your nutrition & supplement recommendation..."):
                    reply_text, mode_used = get_nutrition_reply(
                        active_prompt,
                        st.session_state.nutrition_messages[:-1],
                        profile,
                        api_key=api_key,
                    )
                st.markdown(reply_text)
                st.caption(f"Answered via {mode_used}")

        st.session_state.nutrition_messages.append({
            "role": "assistant",
            "content": reply_text,
            "mode": mode_used,
        })
        if queued_prompt:
            st.rerun()

    st.markdown(
        '<div class="nut-disclaimer">Note: Guidance is for general fitness education, not medical advice. '
        'Consult a qualified doctor or registered dietitian before starting supplements if you are under 18, pregnant, or managing a health condition.</div>',
        unsafe_allow_html=True,
    )
