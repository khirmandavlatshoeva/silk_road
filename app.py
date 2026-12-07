import random
import os
from flask import Flask, render_template, request, jsonify

from silk_road import (
    TOWNS, BASE_PRICES, MAX_DAYS, CARGO_LIMIT,
    new_player, make_prices, final_score, save_score,
)

app = Flask(__name__)

# Single-player global game state (fine for a local showcase)
state = {
    "player": None,
    "prices": None,
    "messages": [],
    "game_over": False,
    "score": None,
}


# ── helpers ──────────────────────────────────────────────

def _road_event(player):
    """Return an event message string (or None) and mutate player in place."""
    chance = random.random()
    if chance < 0.15:
        lost = max(1, player["coins"] // 5)
        player["coins"] -= lost
        return ("danger", f"Bandits on the mountain pass! They take {lost} TJS.")
    elif chance < 0.25:
        player["day"] += 1
        return ("warning", "A mountain storm blocks the road! You lose one extra day.")
    elif chance < 0.32:
        gift = random.randint(20, 60)
        player["coins"] += gift
        return ("success", f"You help a stranded traveller. They give you {gift} TJS in gratitude.")
    elif chance < 0.40:
        item = random.choice(list(player["cargo"].keys()))
        found = random.randint(1, 3)
        space_left = CARGO_LIMIT - sum(player["cargo"].values())
        found = min(found, space_left)
        if found > 0:
            player["cargo"][item] += found
            return ("success", f"You find {found} kg of {item} abandoned by the roadside — lucky!")
    elif chance < 0.47:
        if player["day"] > 1:
            player["day"] -= 1
            return ("info", "Clear Pamir skies and a tailwind! You travel faster and save a day.")
    return None


def _load_high_scores():
    scores = []
    try:
        with open(os.path.join(os.path.dirname(__file__), "high_scores.txt")) as f:
            for line in f:
                parts = line.strip().split(",")
                if len(parts) == 2:
                    scores.append({"name": parts[0], "score": int(parts[1])})
    except FileNotFoundError:
        pass
    scores.sort(key=lambda x: x["score"], reverse=True)
    return scores[:10]


def _snapshot():
    """Serialisable game state sent to the client."""
    p = state["player"]
    if not p:
        return {"started": False}
    used = sum(p["cargo"].values())
    return {
        "started": True,
        "player": {
            "name": p["name"],
            "coins": p["coins"],
            "day": p["day"],
            "town": p["town"],
            "cargo": p["cargo"],
            "cargo_used": used,
        },
        "prices": state["prices"],
        "towns": TOWNS,
        "base_prices": BASE_PRICES,
        "max_days": MAX_DAYS,
        "cargo_limit": CARGO_LIMIT,
        "messages": state["messages"][-20:],
        "game_over": state["game_over"],
        "score": state["score"],
    }


def _add(kind, text):
    state["messages"].append({"kind": kind, "text": text})


# ── routes ───────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/start", methods=["POST"])
def api_start():
    name = (request.json or {}).get("name", "Merchant").strip() or "Merchant"
    state["player"] = new_player(name)
    state["prices"] = make_prices(state["player"]["town"])
    state["messages"] = [{"kind": "info", "text": f"Welcome, {name}! You start in Dushanbe with 500 TJS."}]
    state["game_over"] = False
    state["score"] = None
    return jsonify(_snapshot())


@app.route("/api/state")
def api_state():
    return jsonify(_snapshot())


@app.route("/api/market")
def api_market():
    return jsonify({"prices": state["prices"]})


@app.route("/api/buy", methods=["POST"])
def api_buy():
    data = request.json or {}
    item = data.get("item", "").strip().lower()
    amount = data.get("amount", 0)
    p = state["player"]
    prices = state["prices"]

    if item not in prices:
        return jsonify({"error": "This market does not sell that."})
    if not isinstance(amount, int) or amount <= 0:
        return jsonify({"error": "Please enter a valid amount."})

    cost = amount * prices[item]
    space_left = CARGO_LIMIT - sum(p["cargo"].values())

    if cost > p["coins"]:
        return jsonify({"error": "You do not have enough coins."})
    if amount > space_left:
        return jsonify({"error": f"Your horse can only carry {space_left} more items."})

    p["coins"] -= cost
    p["cargo"][item] += amount
    _add("success", f"You bought {amount} kg of {item} for {cost} TJS.")
    return jsonify(_snapshot())


@app.route("/api/sell", methods=["POST"])
def api_sell():
    data = request.json or {}
    item = data.get("item", "").strip().lower()
    amount = data.get("amount", 0)
    p = state["player"]
    prices = state["prices"]

    if item not in p["cargo"]:
        return jsonify({"error": "You do not have that item."})
    if not isinstance(amount, int) or amount <= 0:
        return jsonify({"error": "Please enter a valid amount."})
    if amount > p["cargo"][item]:
        return jsonify({"error": f"You only have {p['cargo'][item]} kg of {item}."})

    earnings = amount * prices[item]
    p["coins"] += earnings
    p["cargo"][item] -= amount
    _add("success", f"You sold {amount} kg of {item} for {earnings} TJS.")
    return jsonify(_snapshot())


@app.route("/api/travel", methods=["POST"])
def api_travel():
    data = request.json or {}
    destination = data.get("town", "")
    p = state["player"]

    if destination not in TOWNS:
        return jsonify({"error": "Invalid destination."})
    if destination == p["town"]:
        return jsonify({"error": "You are already in this town."})

    days = abs(TOWNS.index(destination) - TOWNS.index(p["town"]))
    p["day"] += days
    p["town"] = destination
    _add("info", f"You travelled to {destination}. The journey took {days} day(s).")

    event = _road_event(p)
    if event:
        _add(event[0], event[1])

    state["prices"] = make_prices(p["town"])

    if p["day"] > MAX_DAYS:
        return _end_game()

    return jsonify(_snapshot())


@app.route("/api/quit", methods=["POST"])
def api_quit():
    return _end_game()


@app.route("/api/high_scores")
def api_high_scores():
    return jsonify(_load_high_scores())


def _end_game():
    p = state["player"]
    score = final_score(p, state["prices"])
    save_score(p["name"], score)
    state["game_over"] = True
    state["score"] = score
    _add("gold", f"The journey is over! Your final fortune: {score} TJS.")
    snap = _snapshot()
    snap["high_scores"] = _load_high_scores()
    return jsonify(snap)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
