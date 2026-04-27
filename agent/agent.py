"""
Daily Reflection Tree — Deterministic Agent
============================================

A tree-walking agent that loads a reflection tree from JSON and walks the user
through an end-of-day reflection conversation.

Design constraints (from the DT brief):
  1. NO LLM calls at runtime. Only stdlib imports.
  2. Fully deterministic. Same answers -> same path -> same reflection.
  3. Fixed options only. No free-text input.
  4. Tie-breaks favor the growth pole (internal / contribution / wide).

Usage:
    python3 agent.py                          # interactive mode
    python3 agent.py --script PATH_TO_FILE    # scripted mode (for transcripts)

The script file is a plain text file with one option-text per line, in the
order the user would pick them. Used to reproduce sample transcripts.
"""

import json
import sys
import textwrap
from pathlib import Path


# ----------------------------------------------------------------------------
# Tree loading
# ----------------------------------------------------------------------------

def load_tree(path):
    """Load and lightly validate the tree JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        tree = json.load(f)

    # Index nodes by id for O(1) lookup
    nodes = {node["id"]: node for node in tree["nodes"]}

    # Sanity check: start node exists
    start_id = tree["metadata"]["start_node"]
    if start_id not in nodes:
        raise ValueError(f"Start node '{start_id}' not found in tree.")

    return tree, nodes


# ----------------------------------------------------------------------------
# State engine
# ----------------------------------------------------------------------------

def new_state():
    """Fresh state for a new session."""
    return {
        "answers": {},                                        # node_id -> chosen option text
        "axis1": {"internal": 0, "external": 0},
        "axis2": {"contribution": 0, "entitlement": 0},
        "axis3": {"wide": 0, "narrow": 0},
        "composite_phrase": "",
    }


# Growth poles — used for deterministic tie-breaking.
GROWTH_POLES = {"internal", "contribution", "wide"}


def dominant(axis_dict):
    """Return the dominant pole. On tie, return the growth pole. Deterministic."""
    items = list(axis_dict.items())
    pole_a, count_a = items[0]
    pole_b, count_b = items[1]

    if count_a > count_b:
        return pole_a
    if count_b > count_a:
        return pole_b

    # Tie — return whichever pole is the growth pole
    return pole_a if pole_a in GROWTH_POLES else pole_b


def apply_signal(state, signal):
    """Apply a signal like 'axis1:internal' to the state."""
    if signal is None:
        return
    axis, pole = signal.split(":")
    state[axis][pole] += 1


# ----------------------------------------------------------------------------
# Routing engine for decision nodes
# ----------------------------------------------------------------------------

def evaluate_condition(condition, state):
    """Evaluate a routing condition. Returns True or False."""
    condition = condition.strip()

    if condition == "default":
        return True

    # state.axisN.dominant == X
    if condition.startswith("state."):
        # e.g. "state.axis1.dominant == internal"
        left, _, right = condition.partition("==")
        left = left.strip()
        right = right.strip()
        # left is "state.axisN.dominant"
        parts = left.split(".")
        axis_key = parts[1]
        prop = parts[2]
        if prop == "dominant":
            return dominant(state[axis_key]) == right
        return False

    # answer_of:NODE_ID in [opt1, opt2, ...]
    if condition.startswith("answer_of:"):
        # e.g. "answer_of:CLOSING_Q in [opt one, opt two]"
        rest = condition[len("answer_of:"):]
        node_id, _, options_part = rest.partition(" in ")
        node_id = node_id.strip()
        # options_part looks like "[opt1, opt2]"
        options_part = options_part.strip().lstrip("[").rstrip("]")
        # Split on commas, preserving option text. Options may contain commas in
        # principle, but in our tree they don't — keep this simple.
        opts = [o.strip() for o in options_part.split(",")]
        return state["answers"].get(node_id, "") in opts

    return False


def resolve_decision(node, state):
    """Walk the routing list and return the first matching target node id."""
    for rule in node["routing"]:
        if evaluate_condition(rule["condition"], state):
            return rule["target"]
    raise ValueError(f"No routing rule matched for decision node {node['id']}")


# ----------------------------------------------------------------------------
# Composite phrase lookup
# ----------------------------------------------------------------------------

def composite_key(state):
    """Build the lookup key from the three dominants."""
    a1 = dominant(state["axis1"])
    a2 = dominant(state["axis2"])
    a3 = dominant(state["axis3"])
    return f"{a1}-{a2}-{a3}"


# ----------------------------------------------------------------------------
# Text interpolation
# ----------------------------------------------------------------------------

def interpolate(text, state):
    """Replace {NODE_ID.answer} and {state.axisN.dominant} and {state.composite_phrase}."""
    if not text:
        return text

    out = text

    # Answers: {NODE_ID.answer}
    for node_id, answer in state["answers"].items():
        out = out.replace("{" + node_id + ".answer}", answer)

    # Axis dominants: {state.axisN.dominant}
    for axis_key in ("axis1", "axis2", "axis3"):
        placeholder = "{state." + axis_key + ".dominant}"
        if placeholder in out:
            out = out.replace(placeholder, dominant(state[axis_key]))

    # Composite phrase
    out = out.replace("{state.composite_phrase}", state["composite_phrase"])

    return out


# ----------------------------------------------------------------------------
# Rendering helpers
# ----------------------------------------------------------------------------

WRAP_WIDTH = 78


def render_text(text):
    """Pretty-print wrapped text."""
    paragraphs = text.split("\n")
    out_lines = []
    for para in paragraphs:
        if para.strip() == "":
            out_lines.append("")
        else:
            out_lines.extend(textwrap.wrap(para, width=WRAP_WIDTH) or [""])
    return "\n".join(out_lines)


def divider():
    return "-" * WRAP_WIDTH


# ----------------------------------------------------------------------------
# Input handlers
# ----------------------------------------------------------------------------

class ScriptedInput:
    """Replays a list of option texts. Used to generate sample transcripts."""

    def __init__(self, lines):
        self.lines = list(lines)
        self.cursor = 0

    def pick(self, options):
        if self.cursor >= len(self.lines):
            raise RuntimeError("Script ran out of lines.")
        chosen = self.lines[self.cursor]
        self.cursor += 1
        if chosen not in options:
            raise RuntimeError(
                f"Script line '{chosen}' is not a valid option. "
                f"Valid options were: {options}"
            )
        return chosen

    def acknowledge(self):
        # Scripted runs just auto-advance through reflections.
        pass


class InteractiveInput:
    """Reads from stdin."""

    def pick(self, options):
        for i, opt in enumerate(options, start=1):
            print(f"  {i}) {opt}")
        print()
        while True:
            raw = input("Your choice (number): ").strip()
            try:
                idx = int(raw) - 1
                if 0 <= idx < len(options):
                    return options[idx]
            except ValueError:
                pass
            print("  ...please enter a number from the list above.")

    def acknowledge(self):
        input("\n[Press Enter to continue]")


# ----------------------------------------------------------------------------
# The walker
# ----------------------------------------------------------------------------

def walk(tree, nodes, input_handler, output=print):
    """Walk the tree from start to end."""
    state = new_state()
    composite_phrases = tree["composite_phrases"]

    current_id = tree["metadata"]["start_node"]

    while current_id is not None:
        node = nodes[current_id]
        node_type = node["type"]

        if node_type == "start":
            output(divider())
            output(render_text(interpolate(node["text"], state)))
            output(divider())
            current_id = node["next"]

        elif node_type == "question":
            output("")
            output(render_text(interpolate(node["text"], state)))
            output("")
            chosen = input_handler.pick(node["options"])
            state["answers"][node["id"]] = chosen
            if node["signals"]:
                signal = node["signals"].get(chosen)
                apply_signal(state, signal)
            output(f"  > {chosen}")
            current_id = node["next"]

        elif node_type == "decision":
            current_id = resolve_decision(node, state)

        elif node_type == "reflection":
            output("")
            output(render_text(interpolate(node["text"], state)))
            input_handler.acknowledge()
            current_id = node["next"]

        elif node_type == "bridge":
            output("")
            output(render_text(interpolate(node["text"], state)))
            output("")
            current_id = node["next"]

        elif node_type == "summary":
            # Resolve composite phrase before interpolating
            key = composite_key(state)
            state["composite_phrase"] = composite_phrases.get(
                key, "(no composite phrase available)"
            )
            output("")
            output(divider())
            output(render_text(interpolate(node["text"], state)))
            output(divider())
            input_handler.acknowledge()
            current_id = node["next"]

        elif node_type == "end":
            output("")
            output(render_text(interpolate(node["text"], state)))
            output("")
            current_id = None

        else:
            raise ValueError(f"Unknown node type: {node_type}")

    return state


# ----------------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------------

def main():
    tree_path = Path(__file__).parent.parent / "tree" / "reflection-tree.json"
    tree, nodes = load_tree(tree_path)

    if "--script" in sys.argv:
        idx = sys.argv.index("--script")
        script_path = sys.argv[idx + 1]
        with open(script_path, "r", encoding="utf-8") as f:
            lines = [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
        handler = ScriptedInput(lines)
    else:
        handler = InteractiveInput()

    walk(tree, nodes, handler)


if __name__ == "__main__":
    main()