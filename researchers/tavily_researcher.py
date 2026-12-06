import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()


def research_with_tavily(problem_statement):

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        return {
            "status": "unavailable",
            "provider": "tavily",
            "message": "Tavily API key is not configured."
        }

    try:
        client = TavilyClient(api_key=api_key)

        response = client.search(
            query=problem_statement,
            search_depth="basic",
            max_results=5
        )

        return {
            "status": "success",
            "provider": "tavily",
            "results": response.get("results", [])
        }

    except Exception as e:

        return {
            "status": "error",
            "provider": "tavily",
            "message": str(e)
        }


if __name__ == "__main__":

    print("=" * 60)
    print("TAVILY RESEARCHER")
    print("=" * 60)

    problem = input("\nEnter problem statement:\n> ")

    result = research_with_tavily(problem)

    print("\nRESULT:")
    print(result)