from groq import Groq


ACTIVITY_MULTIPLIERS = {
    "Sedentary (Desk job)": 1.25,
    "Light (1–3 workouts/wk)": 1.4,
    "Moderate (3–5 workouts/wk)": 1.55,
    "Very Active (6–7 workouts/wk)": 1.72,
}


def calculate_targets(weight_kg: float, goal: str, activity: str) -> dict:
    """Compute evidence-based daily nutrition targets from user stats."""
    w = max(35.0, float(weight_kg or 70.0))
    mult = ACTIVITY_MULTIPLIERS.get(activity, 1.55)
    # Approximate maintenance baseline (22 * weight * activity)
    maintenance = w * 22.0 * mult

    if goal == "Fat Loss":
        calories = max(1300, round(maintenance - 400, -1))
        protein_g = round(w * 2.0)
        fat_g = round((calories * 0.25) / 9)
    elif goal == "Muscle Gain":
        calories = round(maintenance + 300, -1)
        protein_g = round(w * 1.8)
        fat_g = round((calories * 0.25) / 9)
    elif goal == "Strength & Performance":
        calories = round(maintenance + 200, -1)
        protein_g = round(w * 1.9)
        fat_g = round((calories * 0.27) / 9)
    else:  # Maintenance / Recomp
        calories = round(maintenance, -1)
        protein_g = round(w * 1.8)
        fat_g = round((calories * 0.26) / 9)

    remaining_kcal = max(200, calories - (protein_g * 4) - (fat_g * 9))
    carbs_g = round(remaining_kcal / 4)
    water_l = round(max(2.2, w * 0.035 + 0.5), 1)

    return {
        "calories": int(calories),
        "protein_g": int(protein_g),
        "carbs_g": int(carbs_g),
        "fat_g": int(fat_g),
        "water_l": water_l,
    }


def _diet_foods(diet: str) -> dict:
    if diet == "Vegan":
        return {
            "protein_list": [
                "**Tofu (200 g)** — ~22–28 g protein",
                "**Soya chunks (50 g dry)** — ~26 g protein",
                "**Tempeh (100 g)** — ~19 g protein",
                "**Cooked lentils / dal (1 cup)** — ~18 g protein",
                "**Chickpeas / chana (1 cup)** — ~15 g protein",
                "**Pea + rice plant protein (1 scoop)** — ~24 g protein",
            ],
            "breakfast": "Tofu bhurji + 2 whole-grain toasts + berries, or overnight oats with soy milk, chia seeds, and plant protein.",
            "lunch": "Quinoa or brown rice bowl + rajma/chana + grilled tofu + mixed greens & olive oil.",
            "dinner": "Soya chunk stir-fry with broccoli, bell peppers, and light soy-garlic sauce + 2 rotis or sweet potato.",
            "pre": "1 banana + 1 tbsp peanut butter (45–60 min before), or 2 dates + black coffee (20–30 min before).",
            "post": "1 scoop pea-rice protein with soy milk + banana, or roasted chana + tofu wrap within 2 hours.",
            "snacks": "Roasted makhana, edamame, roasted chana, peanut butter on rice cakes, or soy yogurt with seeds.",
            "diet_supp": "**Vitamin B12** (essential on vegan diets) and algae-based **Omega-3 (EPA/DHA)**.",
        }
    if diet == "Vegetarian":
        return {
            "protein_list": [
                "**Paneer / low-fat cottage cheese (100 g)** — ~18–20 g protein",
                "**Greek yogurt / hung curd (200 g)** — ~18–20 g protein",
                "**Soya chunks (50 g dry)** — ~26 g protein",
                "**Whey protein (1 scoop)** — ~24 g protein",
                "**Tofu (150 g)** — ~18 g protein",
                "**Moong dal / chana / rajma (1 cup cooked)** — ~15–18 g protein",
            ],
            "breakfast": "Greek yogurt bowl with oats, berries, almonds & scoop of whey — or paneer paratha (light oil) with curd.",
            "lunch": "2 multigrain rotis or rice + dal + 100 g grilled paneer/soya + cucumber-tomato salad.",
            "dinner": "Soya bhurji or tofu tikka + sautéed veggies + light soup or small bowl of khichdi.",
            "pre": "1 banana + black coffee, or slice of whole-grain toast with honey/peanut butter 45 min before training.",
            "post": "1 scoop whey in water/milk + fruit, or paneer/sprouts salad bowl within 2 hours post-workout.",
            "snacks": "Greek yogurt, roasted chana, low-fat paneer cubes with chaat masala, or mixed nuts.",
            "diet_supp": "Consider **Vitamin B12**, **Vitamin D3**, and **Omega-3** if fish isn't in your diet.",
        }
    if diet == "Eggetarian":
        return {
            "protein_list": [
                "**Whole eggs (3 large)** — ~18 g protein",
                "**Egg whites (5 large)** — ~18 g protein",
                "**Paneer (100 g)** — ~18–20 g protein",
                "**Greek yogurt (200 g)** — ~18–20 g protein",
                "**Soya chunks (50 g dry)** — ~26 g protein",
                "**Whey protein (1 scoop)** — ~24 g protein",
            ],
            "breakfast": "3 whole eggs + 2 egg whites veggie omelette with 2 whole-grain toasts and fruit.",
            "lunch": "Rice or rotis + egg curry (or paneer/dal) + big crunchy salad with curd.",
            "dinner": "Egg-white bhurji + sautéed spinach/peppers + light dal or boiled potatoes.",
            "pre": "1 banana + 1 toast with honey 45 min before training (skip heavy fat right before lifting).",
            "post": "3–4 eggs (or 1 scoop whey) + oats/toast within 2 hours after training.",
            "snacks": "Hard-boiled eggs, Greek yogurt, roasted chana, or cottage cheese.",
            "diet_supp": "**Vitamin D3** and **Omega-3** are worth checking if you don't eat fatty fish.",
        }
    # Non-Vegetarian
    return {
        "protein_list": [
            "**Chicken breast (150 g cooked)** — ~46 g protein",
            "**Fish / salmon / tuna (150 g)** — ~32–36 g protein",
            "**Whole eggs (3 large)** — ~18 g protein",
            "**Greek yogurt (200 g)** — ~18–20 g protein",
            "**Lean beef / mutton (150 g)** — ~35–38 g protein",
            "**Whey protein (1 scoop)** — ~24 g protein",
        ],
        "breakfast": "3 whole eggs + 2 egg whites omelette with oats/toast, or Greek yogurt + whey + berries.",
        "lunch": "150 g grilled chicken or fish + rice or 2 rotis + mixed roasted vegetables.",
        "dinner": "Lean chicken/fish stir-fry or tandoori tikka + salad + small sweet potato or light dal.",
        "pre": "1 banana + black coffee (30 min prior) or chicken wrap / toast + honey (60–90 min prior).",
        "post": "1 scoop whey + banana right after training, OR chicken & rice bowl within 2 hours.",
        "snacks": "Boiled eggs, Greek yogurt, tuna/chicken salad cup, or roasted almonds.",
        "diet_supp": "Solid whole-food coverage — add **Creatine** + **Vitamin D3** (and **Omega-3** if eating fish <2×/week).",
    }


def _local_reply(question: str, profile: dict) -> str:
    q = (question or "").lower()
    t = profile["targets"]
    goal = profile["goal"]
    diet = profile["diet"]
    weight = profile["weight_kg"]
    allergies = (profile.get("allergies") or "").strip()
    foods = _diet_foods(diet)

    allergy_note = f"\n\n> **Allergy filter noted:** {allergies} — swap out any listed item containing those triggers." if allergies else ""

    # 1. Full daily meal plan
    if any(k in q for k in ["meal plan", "full day", "diet plan", "daily diet", "what should i eat", "full diet", "schedule"]):
        return (
            f"### Personalized {diet} Meal Plan — **{goal}** ({weight:.0f} kg)\n"
            f"Target: **{t['calories']} kcal · {t['protein_g']}g P · {t['carbs_g']}g C · {t['fat_g']}g F · {t['water_l']}L water**\n\n"
            f"- **Breakfast:** {foods['breakfast']}\n"
            f"- **Lunch:** {foods['lunch']}\n"
            f"- **Pre-Workout:** {foods['pre']}\n"
            f"- **Post-Workout:** {foods['post']}\n"
            f"- **Dinner:** {foods['dinner']}\n"
            f"- **Smart Snacks:** {foods['snacks']}\n\n"
            f"Adjust portion sizes up or down to stay close to **{t['calories']} kcal** while consistently hitting **{t['protein_g']}g protein**."
            f"{allergy_note}"
        )

    # 2. Pre-workout nutrition
    if any(k in q for k in ["pre-workout", "pre workout", "before workout", "before gym", "prior to"]):
        return (
            f"### Pre-Workout Fuel ({goal} · {diet})\n"
            f"Aim for **fast-digesting carbs + moderate protein + low fat/fiber** so digestion stays light:\n\n"
            f"- **60–90 min before:** Oats or 2 whole-grain toasts + light protein source (yogurt, whey, or egg whites) + banana.\n"
            f"- **20–40 min before:** {foods['pre']}\n"
            f"- **Hydration:** Drink **400–500 ml water** in the hour before lifting (add a pinch of salt if training intensely or sweating heavily).\n"
            f"- **Optional boost:** 100–200 mg **caffeine** (1–2 cups black coffee) 30–45 min pre-session if you train before late afternoon."
            f"{allergy_note}"
        )

    # 3. Post-workout / recovery
    if any(k in q for k in ["post-workout", "post workout", "after workout", "after gym", "recovery"]):
        return (
            f"### Post-Workout Recovery ({diet})\n"
            f"The total daily protein (**{t['protein_g']}g/day**) matters most, but getting **25–40g protein + 40–60g carbs** within 2 hours speeds muscle repair and glycogen refill.\n\n"
            f"- **Best pick:** {foods['post']}\n"
            f"- **Rehydrate:** Drink **500–750 ml water** post-session.\n"
            f"- **Daily bonus:** Add **5 g Creatine Monohydrate** to this meal or shake — pairing with carbs & protein slightly helps uptake.\n"
            f"- **Sleep:** Aim for **7–9 hours** — muscle protein synthesis and hormonal recovery peak overnight."
            f"{allergy_note}"
        )

    # 4. Creatine
    if "creatine" in q:
        return (
            "### Creatine Monohydrate — Gold-Standard Guide\n"
            "Creatine is the **most researched, effective, and affordable** performance supplement available.\n\n"
            "- **Dose:** **3–5 g daily** (skip the loading phase — saturation reaches the same level in ~3–4 weeks with fewer stomach issues).\n"
            "- **Form:** Plain **Creatine Monohydrate** (micropulverized/Creapure optional). Skip expensive HCl/buffered blends.\n"
            "- **Timing:** Any time daily — consistency beats timing. Many take it post-workout with food.\n"
            "- **Hydration:** Drink **3–4L water/day** (your target: **" + str(t["water_l"]) + "L**).\n"
            "- **Expectations:** +1–2 kg harmless intracellular water weight in muscles, better strength endurance, and sharper final reps.\n"
            "- **Safety:** Safe for healthy adults long-term; check with a doctor if you have pre-existing kidney disease."
        )

    # 5. Protein powder / Whey / Casein / Plant protein
    if any(k in q for k in ["whey", "protein powder", "isolate", "concentrate", "plant protein", "casein"]):
        kind = "Pea + Rice blend (complete amino profile)" if diet == "Vegan" else "Whey Concentrate (best value) or Whey Isolate (lower lactose/fat)"
        return (
            f"### Protein Powder Guide ({diet})\n"
            f"Think of protein powder as **convenient food**, not a magic pill — use it to bridge the gap toward **{t['protein_g']}g/day**.\n\n"
            f"- **Best pick for you:** **{kind}**.\n"
            f"- **Per scoop:** Look for **22–26 g protein**, low added sugar (<3 g), and third-party testing (Informed Choice / Labdoor / USP).\n"
            f"- **Timing:** 1 scoop post-workout or blended into breakfast oats/smoothie.\n"
            f"- **Tip:** Whole foods should still supply most of your protein for micronutrients and satiety."
        )

    # 6. BCAA / EAA / Pre-workout / Fat burners
    if any(k in q for k in ["bcaa", "eaa", "fat burner", "mass gainer", "testosterone booster"]):
        return (
            "### Supplements You Can Usually Skip (Save Your Money)\n\n"
            "- **BCAAs:** Mostly unnecessary if you already hit your protein target (**" + str(t["protein_g"]) + "g/day**) from whole food or whey — they already contain full EAAs/BCAAs.\n"
            "- **Fat Burners:** Tiny metabolic effect at best; often just overpriced caffeine. A **300–500 kcal deficit + high protein + steps** drives real fat loss.\n"
            "- **Mass Gainers:** Usually cheap maltodextrin sugar. Blend **oats + banana + milk/soy milk + peanut butter + protein scoop** for a cleaner, cheaper calorie shake.\n"
            "- **Testosterone Boosters:** Over-the-counter herbal blends rarely meaningfully raise testosterone in healthy individuals — sleep, resistance training, zinc/vitamin D sufficiency do far more."
        )

    # 7. Essential Supplements / Stack
    if any(k in q for k in ["supplement", "stack", "vitamin", "omega", "fish oil", "magnesium", "electrolyte", "caffeine"]):
        return (
            f"### Evidence-Backed Supplement Stack — **{goal}** ({diet})\n\n"
            f"**Tier 1 — Proven & High ROI**\n"
            f"1. **Creatine Monohydrate:** 3–5 g daily for strength, power & lean mass.\n"
            f"2. **Protein Powder:** 1–2 scoops/day *only* as needed to reach **{t['protein_g']}g protein**.\n"
            f"3. **Caffeine (coffee/pills):** 100–200 mg 30–45 min pre-workout (avoid within 8 hours of bedtime).\n\n"
            f"**Tier 2 — Health & Deficit Support**\n"
            f"4. **Vitamin D3:** 1,000–2,000 IU daily (especially if limited sunlight — confirm via blood test).\n"
            f"5. **Omega-3 (EPA/DHA):** 1–2 g combined daily if you don't eat fatty fish 2×/week.\n"
            f"6. **Magnesium Glycinate:** 200–400 mg at night for sleep quality & muscle relaxation.\n"
            f"7. {foods['diet_supp']}\n\n"
            f"*Skip BCAAs, proprietary fat burners, and expensive mass gainers — food + Tier 1 covers 95% of results.*"
        )

    # 8. High protein foods / macro help
    if any(k in q for k in ["protein", "macro", "calorie", "bulk", "cut", "fat loss", "weight loss", "muscle gain", "snack"]):
        list_md = "\n".join(f"- {item}" for item in foods["protein_list"])
        return (
            f"### Top High-Protein {diet} Foods & Daily Targets\n"
            f"Your calculated target for **{goal}**: **{t['calories']} kcal · {t['protein_g']}g Protein · {t['carbs_g']}g Carbs · {t['fat_g']}g Fats**\n\n"
            f"{list_md}\n\n"
            f"**Smart snack ideas:** {foods['snacks']}\n\n"
            f"Aim to split protein across **3–4 meals** (~{round(t['protein_g']/4)}–{round(t['protein_g']/3)} g per meal) for optimal muscle synthesis and fullness."
            f"{allergy_note}"
        )

    # 9. Hydration / water
    if any(k in q for k in ["water", "hydrat", "electrolyte", "drink"]):
        return (
            f"### Hydration Plan ({weight:.0f} kg)\n"
            f"- **Daily target:** **~{t['water_l']} L** of water (increase by 0.5–1L on hot or heavy sweat days).\n"
            f"- **Pre-workout:** 400–500 ml in the hour before training.\n"
            f"- **Intra-workout:** Sip 150–250 ml every 15–20 minutes.\n"
            f"- **Electrolytes:** Plain pinch of salt + squeeze of lemon (or sugar-free electrolyte tab) if sweating heavily or training >60 min."
        )

    # 10. Sleep / Recovery
    if any(k in q for k in ["sleep", "sore", "doms", "rest"]):
        return (
            "### Recovery & Soreness Checklist\n"
            "- **Sleep:** 7–9 hours/night — the #1 performance enhancer.\n"
            "- **Protein & Hydration:** Hit **" + str(t["protein_g"]) + "g protein** and **" + str(t["water_l"]) + "L water** even on rest days.\n"
            "- **Active Recovery:** 20–30 min brisk walk + gentle mobility work reduces DOMS faster than lying still.\n"
            "- **Optional Support:** 200–400 mg **Magnesium Glycinate** 60 min before bed."
        )

    # General tailored fallback
    list_md = "\n".join(f"- {item}" for item in foods["protein_list"][:4])
    return (
        f"Here's your quick snapshot for **{goal}** on a **{diet}** diet (**{weight:.0f} kg**):\n\n"
        f"- **Daily Targets:** **{t['calories']} kcal** · **{t['protein_g']}g P** · **{t['carbs_g']}g C** · **{t['fat_g']}g F** · **{t['water_l']}L water**\n"
        f"- **Core Protein Sources:**\n"
        f"{list_md}\n"
        f"- **Core Supplements:** **Creatine Monohydrate** (3–5 g/day), **Protein Powder** (to hit target), **Vitamin D3** & **Omega-3** if low in diet.\n\n"
        f"Try asking something specific like:\n"
        f"- *\"Give me a full day {diet.lower()} meal plan\"*\n"
        f"- *\"What should I eat pre-workout and post-workout?\"*\n"
        f"- *\"Should I take creatine and whey?\"*\n"
        f"- *\"High-protein snack ideas for {goal.lower()}\"*"
        f"{allergy_note}"
    )


def get_nutrition_reply(question: str, history: list, profile: dict, api_key: str = "") -> tuple[str, str]:
    """
    Returns (reply_text, mode_label) where mode_label is 'GROQ AI' or 'LOCAL ENGINE'.
    """
    clean_key = (api_key or "").strip()
    if clean_key:
        t = profile["targets"]
        system_prompt = (
            "You are FIT-AI-PERSONAL-FITNESS-COACH Nutrition & Supplement Specialist.\n"
            "Give practical, evidence-based, concise, structured advice using clean markdown bullet points.\n"
            "Never diagnose or prescribe medication. Add a brief medical caution if the user mentions a medical condition, pregnancy, or being under 18.\n\n"
            f"User Profile:\n"
            f"- Weight: {profile['weight_kg']} kg\n"
            f"- Goal: {profile['goal']}\n"
            f"- Diet: {profile['diet']}\n"
            f"- Activity: {profile['activity']}\n"
            f"- Allergies/Restrictions: {profile.get('allergies') or 'None'}\n"
            f"- Calculated Daily Targets: {t['calories']} kcal, {t['protein_g']}g protein, {t['carbs_g']}g carbs, {t['fat_g']}g fat, {t['water_l']}L water."
        )
        msgs = [{"role": "system", "content": system_prompt}]
        for m in history[-8:]:
            msgs.append({"role": m["role"], "content": m["content"]})
        msgs.append({"role": "user", "content": question})

        client = Groq(api_key=clean_key)
        for model_name in ("openai/gpt-oss-120b", "llama-3.3-70b-versatile"):
            try:
                resp = client.chat.completions.create(
                    model=model_name,
                    messages=msgs,
                    temperature=0.5,
                    max_tokens=700,
                )
                content = (resp.choices[0].message.content or "").strip()
                if content:
                    return content, "GROQ AI"
            except Exception:
                continue

    return _local_reply(question, profile), "LOCAL ENGINE"
