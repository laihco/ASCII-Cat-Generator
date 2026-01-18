import json
import sys
from pathlib import Path

import tracery
from tracery.modifiers import base_english


def load_grammar(path: Path) -> dict:
    """Load a Tracery-style JSON grammar from a file."""
    text = path.read_text(encoding="utf-8")
    return json.loads(text)

def pad_output(text, width=120):
    lines = text.splitlines()
    return "\n".join(line.ljust(width) for line in lines)

def write_output(text, filename="output.txt"):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(text)


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    if len(sys.argv) < 3:
        print("Usage: python generate.py <tone|random> <accessory|random> [n]")
        raise SystemExit(2)

    tone_arg = sys.argv[1]
    acc_arg = sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) >= 4 else 1

    base_path = Path("cat_grammar.json")
    acc_path = Path("accessories.json")

    rules_base = load_json(base_path)
    acc_data = load_json(acc_path)["accessories"]

    valid_tones = ["silly", "sad", "happy", "dead"]

    import random
    import copy

    all_outputs = []

    for _ in range(n):
        # choose tone
        tone = random.choice(valid_tones) if tone_arg == "random" else tone_arg
        if tone not in valid_tones:
            print(f"Invalid tone '{tone}'. Choose from {valid_tones} or 'random'")
            raise SystemExit(2)

        # choose accessory
        accessory = random.choice(list(acc_data.keys())) if acc_arg == "random" else acc_arg
        if accessory not in acc_data:
            print("Invalid accessory. Choose from:", ", ".join(acc_data.keys()))
            raise SystemExit(2)

        rules = copy.deepcopy(rules_base)
        lines = acc_data[accessory]

        # inject right-side accessory lines
        for i in range(11):
            rules[f"right{i}"] = [lines[i]]

        g = tracery.Grammar(rules)
        g.add_modifiers(base_english)

        cat = g.flatten(f"#cat_{tone}#")
        cat = pad_output(cat, 120)

        all_outputs.append(cat)
        print(cat)
        print("-" * 120)

    final_text = ("\n" + ("-" * 120) + "\n").join(all_outputs)
    write_output(final_text, "cats.txt")

    print(f"\nWrote {n} cats to cats.txt")







if __name__ == "__main__":
    main()
