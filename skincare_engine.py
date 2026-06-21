from dataclasses import dataclass


SKIN_TYPES = ["Oily", "Dry", "Combination", "Sensitive"]
CONCERNS = ["Acne", "Pigmentation", "Anti-aging", "None"]
BUDGETS = ["Low", "Medium", "High"]


@dataclass
class UserProfile:
    name: str
    age: int
    skin_type: str
    concern: str
    budget: str
    quiz_oily: bool
    quiz_tight: bool
    quiz_irritated: bool
    quiz_cheeks: bool


def yes(value):
    return str(value).lower() == "yes"


def build_profile(form):
    return UserProfile(
        name=form["name"].strip().title(),
        age=int(form["age"]),
        skin_type=form["skin_type"],
        concern=form["concern"],
        budget=form["budget"],
        quiz_oily=yes(form["quiz_oily"]),
        quiz_tight=yes(form["quiz_tight"]),
        quiz_irritated=yes(form["quiz_irritated"]),
        quiz_cheeks=yes(form["quiz_cheeks"]),
    )


def estimate_skin_type(profile):
    scores = {"Oily": 0, "Dry": 0, "Combination": 0, "Sensitive": 0}
    if profile.quiz_oily:
        scores["Oily"] += 2
        scores["Combination"] += 1
    if profile.quiz_tight:
        scores["Dry"] += 2
        scores["Sensitive"] += 1
    if profile.quiz_irritated:
        scores["Sensitive"] += 3
    if profile.quiz_cheeks:
        scores["Combination"] += 2
        scores["Dry"] += 1
    if not profile.quiz_oily and not profile.quiz_tight and not profile.quiz_irritated:
        scores["Combination"] += 1
    return max(scores, key=scores.get)


def age_advice(age):
    if age < 20:
        return {
            "group": "Under 20",
            "recommendation": "Focus on basic skincare: gentle cleansing, moisturizer, and daily sunscreen.",
            "active": "Barrier support",
        }
    if age < 30:
        return {
            "group": "20-30",
            "recommendation": "Add Vitamin C in the morning for glow and antioxidant support.",
            "active": "Vitamin C",
        }
    if age < 40:
        return {
            "group": "30+",
            "recommendation": "Add a beginner-friendly retinol at night, two to three times weekly.",
            "active": "Retinol",
        }
    return {
        "group": "40+",
        "recommendation": "Use peptides for firmness and pair them with gentle retinol if tolerated.",
        "active": "Peptides",
    }


def cleanser_for(skin_type):
    return {
        "Oily": "Gel cleanser with niacinamide or salicylic acid",
        "Dry": "Cream cleanser with glycerin or ceramides",
        "Combination": "Balanced low-pH foaming cleanser",
        "Sensitive": "Fragrance-free soothing cleanser",
    }[skin_type]


def serum_for(concern, age_active, time_of_day):
    if concern == "Acne":
        return "Salicylic acid serum" if time_of_day == "Night" else "Niacinamide serum"
    if concern == "Pigmentation":
        return "Alpha arbutin serum" if time_of_day == "Night" else "Vitamin C serum"
    if concern == "Anti-aging":
        return "Retinol serum" if time_of_day == "Night" else "Peptide or Vitamin C serum"
    if age_active == "Vitamin C" and time_of_day == "Morning":
        return "Vitamin C serum"
    if age_active == "Retinol" and time_of_day == "Night":
        return "Gentle retinol serum"
    if age_active == "Peptides":
        return "Peptide serum"
    return "Hydrating hyaluronic acid serum"


def moisturizer_for(skin_type):
    return {
        "Oily": "Lightweight oil-free gel moisturizer",
        "Dry": "Rich ceramide moisturizer",
        "Combination": "Light lotion for balanced hydration",
        "Sensitive": "Calming fragrance-free moisturizer",
    }[skin_type]


def sunscreen_for(skin_type):
    return {
        "Oily": "Matte gel sunscreen SPF 50",
        "Dry": "Hydrating cream sunscreen SPF 50",
        "Combination": "Lightweight hybrid sunscreen SPF 50",
        "Sensitive": "Mineral sunscreen SPF 50",
    }[skin_type]


def make_routines(profile, advice):
    morning = {
        "Cleanser": cleanser_for(profile.skin_type),
        "Treatment Serum": serum_for(profile.concern, advice["active"], "Morning"),
        "Moisturizer": moisturizer_for(profile.skin_type),
        "Sunscreen SPF 50": sunscreen_for(profile.skin_type),
    }
    night = {
        "Cleanser": cleanser_for(profile.skin_type),
        "Treatment Serum": serum_for(profile.concern, advice["active"], "Night"),
        "Moisturizer": moisturizer_for(profile.skin_type),
    }
    return morning, night


PRODUCT_NAMES = {
    "Low": {
        "Cleanser": "Simple Daily Gentle Cleanser",
        "Serum": "The Ordinary Target Serum",
        "Moisturizer": "Pond's Light Hydration Gel",
        "Sunscreen": "Minimalist SPF 50 Sunscreen",
        "Face Mask": "DIY Oatmeal and Aloe Mask",
    },
    "Medium": {
        "Cleanser": "Cetaphil Skin Friendly Cleanser",
        "Serum": "Minimalist Active Care Serum",
        "Moisturizer": "Neutrogena Hydro Boost Gel",
        "Sunscreen": "Aqualogica SPF 50 Sunscreen",
        "Face Mask": "Plum Green Tea Face Mask",
    },
    "High": {
        "Cleanser": "La Roche-Posay Toleriane Cleanser",
        "Serum": "Clinique Smart Clinical Serum",
        "Moisturizer": "CeraVe Advanced Moisturizing Cream",
        "Sunscreen": "Bioderma Photoderm SPF 50",
        "Face Mask": "Laneige Water Sleeping Mask",
    },
}


ICONS = {
    "Cleanser": "🫧",
    "Serum": "💧",
    "Moisturizer": "🧴",
    "Sunscreen": "☀️",
    "Face Mask": "🌿",
}


def product_recommendations(profile, morning, advice):
    base = PRODUCT_NAMES[profile.budget]
    reasons = {
        "Cleanser": f"Matches {profile.skin_type.lower()} skin with a gentle cleansing step.",
        "Serum": f"Targets {profile.concern.lower()} and supports the {advice['active']} age recommendation.",
        "Moisturizer": f"Keeps the skin barrier comfortable for {profile.skin_type.lower()} skin.",
        "Sunscreen": "Protects against tanning, pigmentation, and early signs of aging.",
    }
    products = []
    for category in ["Cleanser", "Serum", "Moisturizer", "Sunscreen"]:
        products.append(
            {
                "category": category,
                "name": base[category],
                "icon": ICONS[category],
                "reason": f"{reasons[category]} Routine match: {morning.get(category, morning.get('Sunscreen SPF 50', 'Daily care'))}.",
            }
        )
    return products


def face_mask_recommendation(profile):
    if profile.concern == "None" and profile.skin_type not in ["Dry", "Sensitive"]:
        return None
    mask_goal = {
        "Acne": "helps calm breakouts and excess oil",
        "Pigmentation": "supports glow and uneven tone care",
        "Anti-aging": "adds repair-focused weekly care",
        "None": "adds hydration and barrier comfort",
    }[profile.concern]
    return {
        "category": "Face Mask",
        "name": PRODUCT_NAMES[profile.budget]["Face Mask"],
        "icon": ICONS["Face Mask"],
        "reason": f"Use once weekly because it {mask_goal}.",
    }


def weekly_planner():
    return {
        "Monday": "Basic Care",
        "Tuesday": "Hydration",
        "Wednesday": "Exfoliation",
        "Thursday": "Repair",
        "Friday": "Face Mask",
        "Saturday": "Recovery",
        "Sunday": "Hydration Day",
    }


def personalized_tips(profile):
    dos = [
        "Drink enough water.",
        "Apply sunscreen daily.",
        "Maintain a skincare routine.",
    ]
    donts = [
        "Sleep with makeup.",
        "Skip moisturizer.",
        "Over-exfoliate.",
    ]
    if profile.skin_type == "Sensitive":
        dos.append("Patch test new products before full use.")
        donts.append("Use strongly fragranced products.")
    if profile.concern == "Acne":
        dos.append("Keep pillow covers and phone screens clean.")
        donts.append("Pick or squeeze pimples.")
    if profile.concern == "Pigmentation":
        dos.append("Reapply sunscreen when outdoors.")
        donts.append("Ignore dark spots without sun protection.")
    if profile.concern == "Anti-aging":
        dos.append("Introduce retinol slowly at night.")
        donts.append("Use retinol without daytime sunscreen.")
    return dos, donts


def skin_health_score(profile):
    score = 70
    suggestions = []
    if profile.skin_type == "Sensitive":
        score -= 5
        suggestions.append("Use fragrance-free formulas and introduce only one new product at a time.")
    if profile.concern == "Acne":
        score -= 8
        suggestions.append("Use salicylic acid or niacinamide consistently, but avoid harsh scrubbing.")
    elif profile.concern == "Pigmentation":
        score -= 6
        suggestions.append("Make sunscreen the most consistent step to prevent spots from deepening.")
    elif profile.concern == "Anti-aging":
        score -= 4
        suggestions.append("Add retinol, peptides, or Vitamin C based on tolerance.")
    else:
        score += 8
        suggestions.append("Keep your routine simple and consistent to maintain your current skin health.")
    if profile.age < 20:
        score += 8
    elif profile.age < 30:
        score += 5
    elif profile.age < 40:
        score += 1
    else:
        score -= 2
        suggestions.append("Prioritize barrier repair and daily SPF to support mature skin.")
    if profile.budget == "High":
        score += 5
    elif profile.budget == "Medium":
        score += 3
    else:
        suggestions.append("Choose affordable essentials first: cleanser, moisturizer, and SPF.")
    score = max(35, min(100, score))
    if score >= 85:
        message = "Excellent foundation. Consistency will keep your glow steady."
    elif score >= 70:
        message = "Good skin health. A few focused upgrades can improve results."
    elif score >= 55:
        message = "Moderate skin health. Follow the routine for visible improvement."
    else:
        message = "Needs attention. Keep the routine gentle, simple, and consistent."
    return {"value": score, "message": message, "suggestions": suggestions}


def generate_recommendations(profile):
    estimated = estimate_skin_type(profile)
    advice = age_advice(profile.age)
    morning, night = make_routines(profile, advice)
    products = product_recommendations(profile, morning, advice)
    mask = face_mask_recommendation(profile)
    dos, donts = personalized_tips(profile)
    return {
        "profile": profile.__dict__,
        "estimated_skin_type": estimated,
        "age_advice": advice,
        "morning_routine": morning,
        "night_routine": night,
        "products": products,
        "face_mask": mask,
        "weekly_planner": weekly_planner(),
        "dos": dos,
        "donts": donts,
        "score": skin_health_score(profile),
    }


def create_report_text(result):
    lines = [
        "Glow Diary Report",
        "Your Personal Skincare Companion",
        "",
        f"Name: {result['profile']['name']}",
        f"Age: {result['profile']['age']}",
        f"Manual Skin Type: {result['profile']['skin_type']}",
        f"Quiz Estimated Skin Type: {result['estimated_skin_type']}",
        f"Concern: {result['profile']['concern']}",
        f"Budget: {result['profile']['budget']}",
        "",
        f"Age Recommendation: {result['age_advice']['recommendation']}",
        "",
        "Morning Routine:",
    ]
    lines.extend(f"- {step}: {detail}" for step, detail in result["morning_routine"].items())
    lines.append("")
    lines.append("Night Routine:")
    lines.extend(f"- {step}: {detail}" for step, detail in result["night_routine"].items())
    lines.append("")
    lines.append("Product Recommendations:")
    for product in result["products"]:
        lines.append(f"- {product['category']}: {product['name']} ({product['reason']})")
    if result["face_mask"]:
        mask = result["face_mask"]
        lines.append(f"- {mask['category']}: {mask['name']} ({mask['reason']})")
    lines.append("")
    lines.append("Weekly Planner:")
    lines.extend(f"- {day}: {task}" for day, task in result["weekly_planner"].items())
    lines.append("")
    lines.append("Do's:")
    lines.extend(f"- {tip}" for tip in result["dos"])
    lines.append("")
    lines.append("Don'ts:")
    lines.extend(f"- {tip}" for tip in result["donts"])
    lines.append("")
    lines.append(f"Skin Health Score: {result['score']['value']}/100")
    lines.append(result["score"]["message"])
    lines.append("Suggestions:")
    lines.extend(f"- {tip}" for tip in result["score"]["suggestions"])
    return "\n".join(lines)

