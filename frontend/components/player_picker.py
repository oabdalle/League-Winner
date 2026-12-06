from collections import Counter


def build_player_labels(players: list[dict]) -> dict[int, str]:
    labels = {
        player["id"]: f"{player['name']} ({player['team']})" for player in players
    }
    counts = Counter(labels.values())

    return {
        player_id: f"{label} — ID {player_id}" if counts[label] > 1 else label
        for player_id, label in labels.items()
    }
