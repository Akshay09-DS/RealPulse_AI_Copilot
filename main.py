from src.copilot import ask_copilot


while True:
    question = input("Ask a question (or type 'exit' to quit): ").strip()

    if not question:
        continue

    if question.lower() in ("exit", "quit"):
        break

    sql, df, result = ask_copilot(question)

    print("\nSQL:")
    print(sql or "(No SQL generated)")

    print("\nResult:")
    if df is None:
        print(result)
    else:
        print(df.to_string())

    print("\nSummary:")
    if df is not None:
        print(result)
    print()






