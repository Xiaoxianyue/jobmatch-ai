"""Manual smoke test for the OpenAI LLM connection."""

from llm_service import generate_test_response


def main() -> None:
    response = generate_test_response(
        "Reply with exactly: LLM connection successful"
    )
    print(response)


if __name__ == "__main__":
    main()
