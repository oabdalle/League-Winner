from backend.services.rag_service import answer_strategy_question


TEST_CASES = [
    {
        "category": "Punting",
        "question": "How can punting two categories create advantages over punting just one?",
        "expected": True,
    },
    {
        "category": "Punting",
        "question": "What should I consider before abandoning a punt build that is underperforming?",
        "expected": True,
    },
    {
        "category": "Drafting",
        "question": "How should I account for a player's injury history when evaluating draft risk?",
        "expected": True,
    },
    {
        "category": "Drafting",
        "question": "Why is playing time important when evaluating a late-round sleeper?",
        "expected": True,
    },
    {
        "category": "Trades",
        "question": "How can trading two roster spots for one player affect my team's depth?",
        "expected": True,
    },
    {
        "category": "Trades",
        "question": "Why should I evaluate a trade based on the players I give up as well as the players I receive?",
        "expected": True,
    },
    {
        "category": "Percentages and Volume",
        "question": "Why can a player with excellent shooting percentages still provide limited category value?",
        "expected": True,
    },
    {
        "category": "Category Balance",
        "question": "How can specializing in certain categories make weekly matchup decisions easier?",
        "expected": True,
    },
    {
        "category": "Current NBA Information",
        "question": "Which NBA team currently has the best defensive rating?",
        "expected": False,
    },
    {
        "category": "Unrelated",
        "question": "How does compound interest work in a savings account?",
        "expected": False,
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
