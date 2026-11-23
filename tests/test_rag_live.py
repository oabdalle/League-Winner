
from backend.services.rag_service import answer_strategy_question


TEST_CASES = [
    {
        "question": "What categories should I prioritize if I decide to punt rebounds?",
        "expected": True,
        "category": "Punting",
    },
    {
        "question": "Why might punting free throws make certain big men more valuable?",
        "expected": True,
        "category": "Punting",
    },
    {
        "question": "How do I know whether my early draft picks justify committing to a punt strategy?",
        "expected": True,
        "category": "Punting",
    },
    {
        "question": "Can I change my punt strategy during the season if my roster changes?",
        "expected": True,
        "category": "Punting",
    },
    {
        "question": "How should I balance safe picks against high-upside players during a draft?",
        "expected": True,
        "category": "Drafting",
    },
    {
        "question": "Why should I avoid reaching for a player just because their position is scarce?",
        "expected": True,
        "category": "Drafting",
    },
    {
        "question": "What should I look for when selecting players in the final rounds?",
        "expected": True,
        "category": "Drafting",
    },
    {
        "question": "How can I avoid building a roster with too many weaknesses?",
        "expected": True,
        "category": "Drafting",
    },
    {
        "question": "What makes a player a good buy-low trade target?",
        "expected": True,
        "category": "Trades",
    },
    {
        "question": "Why is it dangerous to judge a player's value based only on recent performances?",
        "expected": True,
        "category": "Trades",
    },
    {
        "question": "How should my team's category needs influence trade decisions?",
        "expected": True,
        "category": "Trades",
    },
    {
        "question": "When should I consider selling a player whose recent production is unusually high?",
        "expected": True,
        "category": "Trades",
    },
    {
        "question": "Can a low-volume shooter have less impact on my team's FG percentage?",
        "expected": True,
        "category": "Percentages and Volume",
    },
    {
        "question": "Why should I consider both free throw accuracy and attempts when evaluating players?",
        "expected": True,
        "category": "Percentages and Volume",
    },
    {
        "question": "How can adding more games played actually hurt my team's percentage categories?",
        "expected": True,
        "category": "Percentages and Volume",
    },
    {
        "question": "Why can one bad shooting night have a bigger impact early in a weekly matchup?",
        "expected": True,
        "category": "Percentages and Volume",
    },
    {
        "question": "What makes a player valuable even if they don't score many points?",
        "expected": True,
        "category": "Category Balance",
    },
    {
        "question": "How can versatile wings help balance a fantasy basketball roster?",
        "expected": True,
        "category": "Category Balance",
    },
    {
        "question": "Why shouldn't I assume that every center is a strong source of blocks?",
        "expected": True,
        "category": "Category Balance",
    },
    {
        "question": "Which NBA players have the most steals this season?",
        "expected": False,
        "category": "Current NBA Statistics",
    },
    {
        "question": "Is Jayson Tatum expected to play in tomorrow's game?",
        "expected": False,
        "category": "Current NBA Information",
    },
    {
        "question": "What were the NBA scores from last night's games?",
        "expected": False,
        "category": "Recent NBA Results",
    },
    {
        "question": "How do I build a REST API using FastAPI and Python?",
        "expected": False,
        "category": "Programming",
    },
    {
        "question": "What is the difference between a Roth IRA and a traditional IRA?",
        "expected": False,
        "category": "Personal Finance",
    },
    {
        "question": "How do I improve my car's fuel efficiency?",
        "expected": False,
        "category": "Automotive",
    },
]


def run_live_tests():
    passed = 0
    failed = 0
    failed_tests = []

    for index, test_case in enumerate(TEST_CASES, start=1):
        question = test_case["question"]
        expected = test_case["expected"]

        print("\n" + "=" * 70)
        print(f"TEST {index}/{len(TEST_CASES)}")
        print(f"CATEGORY: {test_case['category']}")
        print(f"QUESTION: {question}")
        print("=" * 70)

        try:
            result = answer_strategy_question(question)

            actual = result["has_context"]
            status = "PASS" if actual == expected else "FAIL"

            print(f"EXPECTED HAS_CONTEXT: {expected}")
            print(f"ACTUAL HAS_CONTEXT:   {actual}")
            print(f"RESULT: {status}")

            print("\nGENERATED ANSWER:")
            print(result["answer"])

            print("\nRETRIEVED SOURCES:")
            if result["sources"]:
                for source in result["sources"]:
                    print(
                        f"- {source.get('title', 'Unknown title')} "
                        f"({source.get('source', 'Unknown source')})"
                    )
            else:
                print("No sources returned.")

            if actual == expected:
                passed += 1
            else:
                failed += 1
                failed_tests.append({
                    "question": question,
                    "category": test_case["category"],
                    "expected": expected,
                    "actual": actual,
                })

        except Exception as error:
            failed += 1
            failed_tests.append({
                "question": question,
                "category": test_case["category"],
                "expected": expected,
                "actual": "ERROR",
                "error": str(error),
            })

            print("RESULT: ERROR")
            print(f"ERROR: {error}")

    print("\n" + "=" * 70)
    print("LIVE TEST SUMMARY")
    print("=" * 70)
    print(f"TOTAL:  {len(TEST_CASES)}")
    print(f"PASSED: {passed}")
    print(f"FAILED: {failed}")

    if failed == 0:
        print("\nAll live tests passed!")
    else:
        print(f"\n{failed} test(s) need investigation.")

        print("\n" + "=" * 70)
        print("FAILED TEST DETAILS")
        print("=" * 70)

        for test in failed_tests:
            print(f"\nCATEGORY: {test['category']}")
            print(f"QUESTION: {test['question']}")
            print(f"EXPECTED: {test['expected']}")
            print(f"ACTUAL:   {test['actual']}")

            if "error" in test:
                print(f"ERROR: {test['error']}")

    return failed == 0


if __name__ == "__main__":
    success = run_live_tests()

    if not success:
        raise SystemExit(1)
