import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY was not found.")

# Connect to Gemini
client = genai.Client(api_key=api_key)


def analyze_problem(problem_statement):
    prompt = f"""
You are a Hackathon Problem Analysis Agent.

Analyze the following hackathon problem statement:

"{problem_statement}"

Your job is ONLY to understand and analyze the problem.
Do NOT propose a solution yet.

Answer these sections:

1. WHO FACES THE PROBLEM?
- Identify the main users or organizations affected.
- Explain their pain points.

2. WHAT IS THE ACTUAL PROBLEM?
- Clearly explain the problem in simple words.

3. WHY DOES THE PROBLEM EXIST?
- Explain the major reasons behind the problem.

4. ROOT CAUSES
- Identify the deeper/root causes.

5. CONSEQUENCES
- Explain what happens if the problem is not solved.

6. ASSUMPTIONS
- List assumptions that need to be verified.

7. IMPORTANT QUESTIONS
- List questions that should be researched before designing a solution.

Be specific and practical.
Think like a hackathon problem researcher.
"""

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt
    )

    return response.text


# Test the agent
if __name__ == "__main__":

    problem = input(
        "\nEnter your hackathon problem statement:\n> "
    )

    print("\nAnalyzing problem...\n")

    result = analyze_problem(problem)

    print("=" * 70)
    print("PROBLEM ANALYSIS")
    print("=" * 70)

    print(result)