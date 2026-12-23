import streamlit as st

from ibm_config import ConfigurationError, WatsonxRequestError
from nutrition_agent import NutritionAgent


st.set_page_config(
    page_title="NutriWise AI",
    page_icon="🥗",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #f6fbf6; }
    [data-testid="stSidebar"] { background-color: #e8f3e8; }
    h1, h2, h3 { color: #176b45; }
    div.stButton > button {
        background-color: #218c5b;
        color: white;
        border: 0;
        border-radius: 8px;
    }
    div.stButton > button:hover {
        background-color: #176b45;
        color: white;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_agent() -> NutritionAgent:
    """Create one reusable Nutrition Agent for this Streamlit process."""
    return NutritionAgent()


def show_agent_result(prompt: str, result_key: str) -> None:
    """Request an answer from IBM Granite and show actionable setup errors."""
    st.session_state.pop(result_key, None)
    try:
        with st.spinner("Asking IBM Granite..."):
            answer = get_agent().answer(prompt)
    except ConfigurationError as error:
        st.error(str(error))
    except WatsonxRequestError as error:
        st.error(f"IBM watsonx.ai could not complete the request: {error}")
    else:
        st.session_state[result_key] = answer

    if st.session_state.get(result_key):
        st.markdown(st.session_state[result_key])


def profile_summary(profile: dict[str, object]) -> str:
    return (
        f"Age: {profile['age']} years; height: {profile['height_cm']} cm; "
        f"weight: {profile['weight_kg']} kg; activity: {profile['activity']}; "
        f"food preferences or restrictions: {profile['preferences'] or 'none provided'}."
    )


def bmi_value(height_cm: float, weight_kg: float) -> float:
    height_m = height_cm / 100
    return weight_kg / (height_m * height_m)


def show_home() -> None:
    st.title("🥗 NutriWise AI")
    st.subheader("Intelligent Nutrition & Personalized Diet Agent")
    st.write(
        "A beginner-friendly nutrition companion. Your profile calculations "
        "are performed in Python; nutrition guidance and meal ideas come from "
        "your configured IBM Granite model."
    )

    profile = st.session_state.get("profile")
    if profile:
        bmi = bmi_value(profile["height_cm"], profile["weight_kg"])
        first, second, third = st.columns(3)
        first.metric("Your age", f"{profile['age']} years")
        second.metric("Your BMI", f"{bmi:.1f}")
        third.metric("Activity level", str(profile["activity"]))
        st.info(
            "BMI is a screening measure, not a diagnosis. Its interpretation "
            "depends on factors such as age, pregnancy, and body composition."
        )
    else:
        st.info("Start with **Nutrition Profile** in the sidebar to enter your details.")

    st.markdown(
        """
        ### Explore NutriWise
        - **Nutrition Analysis** — understand your BMI and request general guidance.
        - **Diet Planner** — create a daily or weekly meal plan.
        - **Food Recommendations** — explore protein-, iron-, calcium- and fibre-rich foods.
        - **Calorie Estimator** — request approximate nutrition estimates for a meal.
        - **Chat with Nutrition Agent** — ask general food, hydration and nutrition questions.
        """
    )


def show_profile() -> None:
    st.title("Nutrition Profile")
    st.write("Your details stay in this Streamlit session and are sent to IBM Granite only when you request AI guidance.")
    previous = st.session_state.get("profile", {})

    with st.form("nutrition_profile"):
        age = st.number_input("Age (years)", min_value=1, max_value=120, value=int(previous.get("age", 30)))
        height_cm = st.number_input(
            "Height (cm)", min_value=50.0, max_value=250.0,
            value=float(previous.get("height_cm", 165.0)), step=0.5,
        )
        weight_kg = st.number_input(
            "Weight (kg)", min_value=10.0, max_value=400.0,
            value=float(previous.get("weight_kg", 65.0)), step=0.5,
        )
        activity = st.selectbox(
            "Usual activity level",
            ["Mostly sedentary", "Lightly active", "Moderately active", "Very active"],
            index=[
                "Mostly sedentary", "Lightly active", "Moderately active", "Very active"
            ].index(previous.get("activity", "Lightly active")),
        )
        preferences = st.text_input(
            "Food preferences, allergies or dietary restrictions",
            value=str(previous.get("preferences", "")),
            placeholder="For example: vegetarian, lactose-free, peanut allergy",
        )
        submitted = st.form_submit_button("Save nutrition profile")

    if submitted:
        st.session_state.profile = {
            "age": int(age),
            "height_cm": float(height_cm),
            "weight_kg": float(weight_kg),
            "activity": activity,
            "preferences": preferences.strip(),
        }
        st.success("Profile saved for this session.")


def show_analysis() -> None:
    st.title("Nutrition Analysis")
    profile = st.session_state.get("profile")
    if not profile:
        st.info("Save a profile first in **Nutrition Profile**.")
        return

    bmi = bmi_value(profile["height_cm"], profile["weight_kg"])
    st.metric("Body mass index (BMI)", f"{bmi:.1f}")
    if profile["age"] < 20:
        st.info("BMI is calculated, but adult BMI categories are not suitable for people under 20.")
    else:
        category = (
            "underweight" if bmi < 18.5
            else "healthy-weight range" if bmi < 25
            else "overweight range" if bmi < 30
            else "obesity range"
        )
        st.write(f"Adult BMI screening category: **{category}**.")
    st.caption("BMI is only a screening measure and cannot assess health on its own.")

    if st.button("Get general nutrition analysis"):
        prompt = (
            "Give a concise, general nutrition overview for this profile. Discuss "
            "reasonable meal balance, hydration, and practical habits. Do not "
            "diagnose, prescribe treatment, infer a calorie target, or make claims "
            "about a person's health from BMI alone. Clearly recommend a registered "
            "dietitian or clinician for individual medical needs.\n\n"
            f"Profile: {profile_summary(profile)}\n"
            f"Python-calculated BMI: {bmi:.1f}"
        )
        show_agent_result(prompt, "analysis_result")


def show_diet_planner() -> None:
    st.title("Personalized Diet Planner")
    profile = st.session_state.get("profile")
    if not profile:
        st.info("Save a profile first in **Nutrition Profile**.")
        return

    period = st.radio("Plan length", ["One day", "One week"], horizontal=True)
    extra_request = st.text_area(
        "Anything else to consider?",
        placeholder="For example: quick recipes, seasonal produce, a food budget",
    )
    if st.button("Create my meal plan"):
        prompt = (
            f"Create a practical {period.lower()} meal plan. Include breakfast, "
            "lunch, dinner, and snacks for every day. Respect the stated food "
            "preferences and restrictions, treating listed allergies as strict "
            "exclusions. Offer balanced, varied food ideas and simple preparation "
            "notes. Do not prescribe a calorie target or claim that this plan "
            "treats a condition. Mention substitutions where useful.\n\n"
            f"Profile: {profile_summary(profile)}\n"
            f"Additional request: {extra_request.strip() or 'none'}"
        )
        show_agent_result(prompt, "diet_plan_result")


def show_food_recommendations() -> None:
    st.title("Food Recommendations")
    profile = st.session_state.get("profile")
    if not profile:
        st.info("Save a profile first in **Nutrition Profile**.")
        return

    focus = st.multiselect(
        "Choose food groups to explore",
        ["Protein-rich", "Iron-rich", "Calcium-rich", "Fibre-rich"],
        default=["Protein-rich", "Iron-rich", "Calcium-rich", "Fibre-rich"],
    )
    if st.button("Recommend foods"):
        if not focus:
            st.warning("Choose at least one food group.")
        else:
            prompt = (
                "Suggest accessible foods in each requested nutrient group. Include "
                "plant-based options, practical meal ideas, and a brief note that "
                "food sources are not a substitute for medical advice or supplements "
                "recommended by a clinician. Do not assume a deficiency.\n\n"
                f"Requested groups: {', '.join(focus)}\n"
                f"Profile: {profile_summary(profile)}"
            )
            show_agent_result(prompt, "food_recommendations_result")


def show_calorie_estimator() -> None:
    st.title("Calorie & Macronutrient Estimator")
    st.write("Enter foods and approximate portions. Results are estimates, not laboratory measurements.")
    meal = st.text_area(
        "Foods and quantities",
        placeholder="Example: 1 cup cooked rice, 120 g grilled chicken, 1 teaspoon olive oil",
        height=120,
    )
    if st.button("Estimate nutrition"):
        if not meal.strip():
            st.warning("Enter at least one food and portion.")
        else:
            prompt = (
                "Estimate total energy (kcal), protein (g), carbohydrates (g), and "
                "fat (g) for the foods and quantities below. Present a compact table "
                "with an item-by-item estimate and a total. State assumptions about "
                "portion sizes, preparation, and recipe variation; use a range when "
                "precision is not possible. Do not present estimates as exact or "
                "medical advice.\n\n"
                f"Foods and quantities: {meal.strip()}"
            )
            show_agent_result(prompt, "calorie_result")


def show_chat() -> None:
    st.title("Chat with Your Nutrition Agent")
    st.write(
        "Ask about balanced meals, food groups, vitamins, minerals, hydration or healthy eating habits."
    )
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Ask a general nutrition question")
    if question:
        st.session_state.chat_history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        recent_messages = st.session_state.chat_history[-10:]
        conversation = "\n".join(
            f"{'User' if message['role'] == 'user' else 'Nutrition Agent'}: "
            f"{message['content']}"
            for message in recent_messages
        )
        try:
            with st.spinner("Asking IBM Granite..."):
                answer = get_agent().answer(
                    "Answer the user's general nutrition question in clear, "
                    "beginner-friendly language. Give balanced, practical guidance "
                    "about food, hydration, vitamins or minerals where relevant. "
                    "Do not diagnose or prescribe. For personal medical concerns, "
                    "recommend a registered dietitian or clinician. Use the recent "
                    "conversation only as context for the current question.\n\n"
                    f"Recent conversation:\n{conversation}"
                )
        except ConfigurationError as error:
            st.error(str(error))
        except WatsonxRequestError as error:
            st.error(f"IBM watsonx.ai could not complete the request: {error}")
        else:
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
            with st.chat_message("assistant"):
                st.markdown(answer)


PAGES = {
    "Home Dashboard": show_home,
    "Nutrition Profile": show_profile,
    "Nutrition Analysis": show_analysis,
    "Personalized Diet Planner": show_diet_planner,
    "Food Recommendations": show_food_recommendations,
    "Calorie Estimator": show_calorie_estimator,
    "Chat with Nutrition Agent": show_chat,
}

with st.sidebar:
    st.title("🥬 NutriWise AI")
    selected_page = st.radio("Navigate", list(PAGES))
    st.divider()
    st.caption("AI responses are generated only by your configured IBM Granite model.")
    st.caption("For general education only; not a substitute for professional care.")

PAGES[selected_page]()
