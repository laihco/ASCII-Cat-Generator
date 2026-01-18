import copy
import json
import random
from pathlib import Path

from flask import Flask, render_template, request
import tracery
from tracery.modifiers import base_english

APP_DIR = Path(__file__).parent
GRAMMAR_PATH = APP_DIR / "cat_grammar.json"
ACCESSORIES_PATH = APP_DIR / "accessories.json"

VALID_TONES = ["silly", "sad", "happy", "dead"]

app = Flask(__name__)

# Load once at startup
BASE_RULES = json.loads(GRAMMAR_PATH.read_text(encoding="utf-8"))
ACC_DATA = json.loads(ACCESSORIES_PATH.read_text(encoding="utf-8"))["accessories"]
ACC_NAMES = list(ACC_DATA.keys())


def inject_accessory_lines(rules: dict, accessory: str) -> None:
    lines = ACC_DATA.get(accessory, ACC_DATA["none"])
    # expects 11 lines to match top0..top10
    for i in range(11):
        rules[f"right{i}"] = [lines[i]]


def generate_cat(tone: str, accessory: str) -> str:
    rules = copy.deepcopy(BASE_RULES)

    inject_accessory_lines(rules, accessory)

    g = tracery.Grammar(rules)
    g.add_modifiers(base_english)

    # IMPORTANT: avoid dynamic rule names inside JSON; choose here in python
    # This assumes your grammar has cat_silly/cat_sad/cat_happy/cat_dead rules
    return g.flatten(f"[tone:{tone}]#cat_{tone}#")


@app.route("/", methods=["GET", "POST"])
def index():
    # defaults
    tone = request.form.get("tone", "silly")
    accessory = request.form.get("accessory", "none")

    # handle "random" choices from dropdown, if you include them
    if tone == "random":
        tone = random.choice(VALID_TONES)
    if accessory == "random":
        accessory = random.choice(ACC_NAMES)

    # validate
    if tone not in VALID_TONES:
        tone = "silly"
    if accessory not in ACC_DATA:
        accessory = "none"

    cat = generate_cat(tone, accessory) if request.method == "POST" else ""

    return render_template(
        "index.html",
        cat=cat,
        tone=tone,
        accessory=accessory,
        tones=["random"] + VALID_TONES,
        accessories=["random"] + ACC_NAMES,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
