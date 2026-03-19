from flask import Flask, render_template, request
from google import genai

# 🔑 Replace with your real API key
client = genai.Client(api_key="Your API Key Here")

app = Flask(__name__)


def generate_recommendation(dietary_preferences, fitness_goals, lifestyle_factors,
                            dietary_restrictions, health_conditions, user_query):

    prompt = f"""
Give a diet and workout plan.

User:
diet: {dietary_preferences}
goal: {fitness_goals}
lifestyle: {lifestyle_factors}
restrictions: {dietary_restrictions}
health: {health_conditions}
query: {user_query}

Format EXACTLY like this:

Diet:
- item
- item
- item
- item
- item

Workout:
- item
- item
- item
- item
- item

Breakfast:
- item
- item
- item
- item
- item

Dinner:
- item
- item
- item
- item
- item

Tips:
- item
- item
- item
- item
- item
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )

        text = response.text
        print("\n==== RAW RESPONSE ====\n", text)

        # ✅ Manual parsing (robust)
        data = {
            "diet_types": [],
            "workouts": [],
            "breakfasts": [],
            "dinners": [],
            "additional_tips": []
        }

        section = None

        for line in text.split("\n"):
            line = line.strip()

            if "Diet:" in line:
                section = "diet_types"
            elif "Workout:" in line:
                section = "workouts"
            elif "Breakfast:" in line:
                section = "breakfasts"
            elif "Dinner:" in line:
                section = "dinners"
            elif "Tips:" in line:
                section = "additional_tips"
            elif line.startswith("-") and section:
                data[section].append(line.replace("-", "").strip())

        print("\n==== PARSED DATA ====\n", data)

        return data

    except Exception as e:
        print("ERROR:", e)

        # ✅ fallback (so UI NEVER empty)
        return {
            "diet_types": ["High Protein Diet", "Balanced Diet"],
            "workouts": ["Pushups", "Running"],
            "breakfasts": ["Oats", "Eggs"],
            "dinners": ["Rice & Dal", "Chicken"],
            "additional_tips": ["Drink water", "Sleep well"]
        }


@app.route('/')
def index():
    return render_template('index.html', recommendations=None)


@app.route('/recommendations', methods=['POST'])
def recommendations():
    data = generate_recommendation(
        request.form['dietary_preferences'],
        request.form['fitness_goals'],
        request.form['lifestyle_factors'],
        request.form['dietary_restrictions'],
        request.form['health_conditions'],
        request.form['user_query']
    )

    return render_template('index.html', recommendations=data)


if __name__ == "__main__":
    app.run(debug=True)
   