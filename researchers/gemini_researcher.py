import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY was not found.")

client = genai.Client(api_key=api_key)


def research_with_gemini(problem_statement):
    """
    Gemini Researcher

    Takes a hackathon problem statement and researches:
    - existing solutions
    - technologies
    - limitations
    - opportunities
    """

    prompt = f"""
You are the GEMINI RESEARCHER inside a multi-agent
hackathon system.

Problem statement:
{problem_statement}

Research and analyze the problem.

Find and explain:

1. Existing solutions
2. Existing products/platforms
3. Technologies currently used
4. How existing solutions work
5. Strengths of existing solutions
6. Weaknesses and limitations
7. Unsolved problems
8. Potential opportunities
9. Important facts that a hackathon team should know

Rules:

- Do not invent facts.
- Clearly separate facts from your analysis.
- Focus on information useful for building a prototype.
- Be concise but detailed.
- Do NOT create the final solution.
- Your role is research only.

Return the research in a structured format.
"""

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    return response.text


# Test this researcher independently
if __name__ == "__main__":

    print("=" * 70)
    print("GEMINI RESEARCHER")
    print("=" * 70)

    problem = input("\nEnter problem statement:\n> ")

    print("\n🔍 Gemini is researching...\n")

    result = research_with_gemini(problem)

    print("=" * 70)
    print("GEMINI RESEARCH RESULTS")
    print("=" * 70)

    print(result)