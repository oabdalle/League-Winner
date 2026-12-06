from backend.services import roster_service, ai_service

player_ids = [
    1642259,
    1630578,
    1641708,
    1630162,
    1642422,
    1631248,
    1641752,
    1629626,
    1630314,
    1628971,
    1629629,
    1631096,
]

def main():
    result = roster_service.get_roster_analysis(player_ids)

    print("ROSTER STATISTICS:")
    print(result["roster_stats"])

    print("\nCATEGORY Z-SCORES:")
    print(result["roster_scores"])

    print("\nCATEGORY CLASSIFICATIONS:")
    print(result["category_classifications"])

    response = ai_service.analyze_roster(player_ids)

    print("\nAI ROSTER OVERVIEW:")
    print(response)


if __name__ == "__main__":
    main()
