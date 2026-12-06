import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY was not found.")

client = genai.Client(api_key=api_key)


def synthesize_research(problem_statement, tavily_data, gemini_data):

    prompt = f"""
You are the RESEARCH SYNTHESIZER in a hackathon
multi-agent system.

PROBLEM STATEMENT:
{problem_statement}

TAVILY WEB RESEARCH:
{tavily_data}

GEMINI RESEARCH:
{gemini_data}

Combine and critically analyze both research sources.

Create a reliable research report with these sections:

1. PROBLEM CONTEXT
2. WHO IS AFFECTED?
3. EXISTING SOLUTIONS
4. COMPETITORS
5. HOW EXISTING SOLUTIONS WORK
6. TECHNOLOGIES USED
7. STRENGTHS OF EXISTING SOLUTIONS
8. WEAKNESSES AND LIMITATIONS
9. UNSOLVED PROBLEMS
10. MARKET / USER GAPS
11. TECHNOLOGY OPPORTUNITIES
12. POTENTIAL AREAS FOR INNOVATION
13. IMPORTANT EVIDENCE
14. SOURCES

Rules:

- Do not invent facts.
- Give priority to information supported by web research.
- Clearly distinguish facts from analysis.
- If the two sources disagree, mention the disagreement.
- Do not design the final hackathon solution yet.
- The next Innovation Agent will use this report.
"""

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    return response.text