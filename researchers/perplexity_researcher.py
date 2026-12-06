import os
from dotenv import load_dotenv

load_dotenv()


def research_with_perplexity(problem_statement):
    """
    Perplexity Researcher

    This is the Perplexity provider for our Research Agent.
    It will be connected when a valid Perplexity API key
    and API credits are available.
    """

    api_key = os.getenv("PERPLEXITY_API_KEY")

    if not api_key:
        return {
            "status": "unavailable",
            "provider": "perplexity",
            "message": (
                "Perplexity API key is not configured. "
                "Perplexity API requires API billing/credits."
            )
        }

    # Perplexity connection will be added here later.
    # We intentionally do not make an API request yet.

    return {
        "status": "ready",
        "provider": "perplexity",
        "message": "Perplexity API key detected."
    }


if __name__ == "__main__":

    print("=" * 70)
    print("PERPLEXITY RESEARCHER")
    print("=" * 70)

    problem = input("\nEnter problem statement:\n> ")

    result = research_with_perplexity(problem)

    print("\nResult:")
    print(result)