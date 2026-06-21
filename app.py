from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs
import html
import random
import sys

from skincare_engine import (
    BUDGETS,
    CONCERNS,
    SKIN_TYPES,
    build_profile,
    create_report_text,
    generate_recommendations,
)


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


def read_template(name):
    return (BASE_DIR / "templates" / name).read_text(encoding="utf-8")


def render_page(title, content, fact):
    layout = read_template("base.html")
    return layout.replace("{{ title }}", html.escape(title)).replace("{{ content }}", content).replace(
        "{{ random_fact }}", html.escape(fact)
    )


def option_tags(values, selected=""):
    tags = []
    for value in values:
        choice = html.escape(value)
        is_selected = " selected" if value == selected else ""
        tags.append(f'<option value="{choice}"{is_selected}>{choice}</option>')
    return "\n".join(tags)


def checked(form, key, value):
    return " checked" if form.get(key, "") == value else ""


def value(form, key):
    return html.escape(form.get(key, ""))


def form_template(form=None, errors=None):
    form = form or {}
    errors = errors or []
    error_html = ""
    if errors:
        items = "".join(f"<li>{html.escape(error)}</li>" for error in errors)
        error_html = f'<div class="notice error"><strong>Please fix:</strong><ul>{items}</ul></div>'

    return read_template("form.html").format(
        error_html=error_html,
        name=value(form, "name"),
        age=value(form, "age"),
        skin_type_options=option_tags(SKIN_TYPES, form.get("skin_type", "")),
        concern_options=option_tags(CONCERNS, form.get("concern", "")),
        budget_options=option_tags(BUDGETS, form.get("budget", "")),
        oily_yes=checked(form, "quiz_oily", "yes"),
        oily_no=checked(form, "quiz_oily", "no"),
        tight_yes=checked(form, "quiz_tight", "yes"),
        tight_no=checked(form, "quiz_tight", "no"),
        irritated_yes=checked(form, "quiz_irritated", "yes"),
        irritated_no=checked(form, "quiz_irritated", "no"),
        cheeks_yes=checked(form, "quiz_cheeks", "yes"),
        cheeks_no=checked(form, "quiz_cheeks", "no"),
    )


def parse_post(body):
    parsed = parse_qs(body, keep_blank_values=True)
    return {key: values[0].strip() for key, values in parsed.items()}


def validate_form(form):
    errors = []
    if not form.get("name"):
        errors.append("Name is required.")
    try:
        age = int(form.get("age", ""))
        if age < 8 or age > 100:
            errors.append("Age must be between 8 and 100.")
    except ValueError:
        errors.append("Age must be a number.")
    if form.get("skin_type") not in SKIN_TYPES:
        errors.append("Choose a valid skin type.")
    if form.get("concern") not in CONCERNS:
        errors.append("Choose a valid main concern.")
    if form.get("budget") not in BUDGETS:
        errors.append("Choose a valid budget.")
    for key in ["quiz_oily", "quiz_tight", "quiz_irritated", "quiz_cheeks"]:
        if form.get(key) not in ["yes", "no"]:
            errors.append("Answer every quiz question.")
            break
    return errors


def product_card(product):
    return f"""
    <article class="product-card">
        <div class="product-icon" aria-hidden="true">{html.escape(product["icon"])}</div>
        <div>
            <p class="eyebrow">{html.escape(product["category"])}</p>
            <h3>{html.escape(product["name"])}</h3>
            <p>{html.escape(product["reason"])}</p>
        </div>
    </article>
    """


def routine_items(routine):
    return "".join(
        f"<li><span>{html.escape(step)}</span><strong>{html.escape(detail)}</strong></li>"
        for step, detail in routine.items()
    )


def planner_items(planner):
    return "".join(
        f"<li><span>{html.escape(day)}</span><strong>{html.escape(task)}</strong></li>"
        for day, task in planner.items()
    )


def tips_items(tips):
    return "".join(f"<li>{html.escape(tip)}</li>" for tip in tips)


def result_template(result):
    report = html.escape(create_report_text(result))
    products = "".join(product_card(product) for product in result["products"])
    mask_block = ""
    if result["face_mask"]:
        mask_block = product_card(result["face_mask"])
    profile = result["profile"]

    return read_template("result.html").format(
        name=html.escape(profile["name"]),
        age=profile["age"],
        skin_type=html.escape(profile["skin_type"]),
        concern=html.escape(profile["concern"]),
        budget=html.escape(profile["budget"]),
        quiz_oily="yes" if profile["quiz_oily"] else "no",
        quiz_tight="yes" if profile["quiz_tight"] else "no",
        quiz_irritated="yes" if profile["quiz_irritated"] else "no",
        quiz_cheeks="yes" if profile["quiz_cheeks"] else "no",
        estimated_skin_type=html.escape(result["estimated_skin_type"]),
        chosen_skin_type=html.escape(profile["skin_type"]),
        age_group=html.escape(result["age_advice"]["group"]),
        age_advice=html.escape(result["age_advice"]["recommendation"]),
        score=result["score"]["value"],
        score_message=html.escape(result["score"]["message"]),
        score_suggestions=tips_items(result["score"]["suggestions"]),
        morning_routine=routine_items(result["morning_routine"]),
        night_routine=routine_items(result["night_routine"]),
        products=products,
        face_mask=mask_block,
        weekly_planner=planner_items(result["weekly_planner"]),
        dos=tips_items(result["dos"]),
        donts=tips_items(result["donts"]),
        report_text=report,
    )


class GlowDiaryHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            self.respond_html(render_page("Glow Diary", form_template(), random.choice(FACTS)))
            return
        if self.path == "/static/styles.css":
            self.respond_static("styles.css", "text/css; charset=utf-8")
            return
        self.send_error(404, "Page not found")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        form = parse_post(body)

        if self.path == "/recommend":
            errors = validate_form(form)
            if errors:
                self.respond_html(render_page("Glow Diary", form_template(form, errors), random.choice(FACTS)), status=400)
                return
            profile = build_profile(form)
            result = generate_recommendations(profile)
            self.respond_html(render_page("Your Glow Diary", result_template(result), random.choice(FACTS)))
            return

        if self.path == "/download":
            errors = validate_form(form)
            if errors:
                self.respond_html(render_page("Glow Diary", form_template(form, errors), random.choice(FACTS)), status=400)
                return
            profile = build_profile(form)
            result = generate_recommendations(profile)
            report = create_report_text(result)
            encoded = report.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Disposition", 'attachment; filename="GlowDiary_Report.txt"')
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)
            return

        self.send_error(404, "Page not found")

    def respond_html(self, content, status=200):
        encoded = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def respond_static(self, filename, content_type):
        path = STATIC_DIR / filename
        if not path.exists():
            self.send_error(404, "Static file not found")
            return
        encoded = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format_string, *args):
        print(f"[GlowDiary] {self.address_string()} - {format_string % args}")


FACTS = [
    "Sunscreen is useful even on cloudy days because UVA rays can pass through clouds.",
    "A simple routine done consistently is usually better than a complicated routine done rarely.",
    "Moisturizer helps support the skin barrier, even for oily skin.",
    "Patch testing a new product can reduce the chance of irritation.",
    "Hydration and sleep can noticeably affect how fresh the skin looks.",
    "Exfoliation works best when it is gentle and not too frequent.",
]


def run_server():
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("Port must be a number. Using 8000.")
    server = ThreadingHTTPServer(("0.0.0.0", port), GlowDiaryHandler)
    print("Glow Diary is running.")
    print(f"Open http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
