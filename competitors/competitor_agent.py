import os
import json
import time

from dotenv import load_dotenv
from tavily import TavilyClient
from google import genai


# ============================================================
# 1. LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# ============================================================
# 2. CHECK API KEYS
# ============================================================

if not TAVILY_API_KEY:
    raise ValueError(
        "TAVILY_API_KEY is missing from your .env file."
    )

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing from your .env file."
    )


# ============================================================
# 3. CREATE CLIENTS
# ============================================================

tavily = TavilyClient(
    api_key=TAVILY_API_KEY
)

gemini = genai.Client(
    api_key=GEMINI_API_KEY
)


# ============================================================
# 4. WEB SEARCH USING TAVILY
# ============================================================

def web_search(query):

    print()
    print("-" * 70)
    print("SEARCHING WEB")
    print("-" * 70)
    print(f"Query: {query}")

    try:

        response = tavily.search(
            query=query,
            search_depth="basic",
            max_results=5,
            include_answer=True
        )

        results = response.get(
            "results",
            []
        )

        formatted_results = []

        for result in results:

            formatted_results.append(
                {
                    "title": result.get(
                        "title",
                        ""
                    ),

                    "url": result.get(
                        "url",
                        ""
                    ),

                    "content": result.get(
                        "content",
                        ""
                    )
                }
            )

        return {
            "query": query,

            "answer": response.get(
                "answer",
                ""
            ),

            "results": formatted_results
        }

    except Exception as error:

        print("Tavily search failed:")
        print(error)

        return {
            "query": query,
            "answer": "",
            "results": [],
            "error": str(error)
        }


# ============================================================
# 5. DISCOVER COMPETITORS
# ============================================================

def discover_competitors(problem_statement):

    print()
    print("=" * 70)
    print("COMPETITOR DISCOVERY AGENT")
    print("=" * 70)

    queries = [

        # Direct companies
        f"companies startups solving {problem_statement}",

        # Existing software
        f"software platforms solving {problem_statement}",

        # AI solutions
        f"AI solutions for {problem_statement}",

        # Open source
        f"open source projects solving {problem_statement}",

        # Market solutions
        f"existing products tools systems for {problem_statement}"

    ]

    all_research = []

    for query in queries:

        research = web_search(query)

        all_research.append(
            research
        )

        # Small delay between searches
        time.sleep(1)

    return all_research


# ============================================================
# 6. GEMINI COMPETITOR ANALYSIS
# ============================================================

def analyze_competitors(
    problem_statement,
    research
):

    print()
    print("=" * 70)
    print("GEMINI COMPETITOR ANALYSIS")
    print("=" * 70)

    research_text = json.dumps(
        research,
        indent=2,
        ensure_ascii=False
    )

    prompt = f"""

You are an expert Competitive Intelligence Agent.

Our project/problem statement is:

{problem_statement}


Your job is to analyze existing solutions and competitors.

Below is web research collected using Tavily:

{research_text}


============================================================
TASK
============================================================

Identify and analyze the existing competitive landscape.


1. DIRECT COMPETITORS

Find companies/products that solve approximately the
same problem.


2. INDIRECT COMPETITORS

Find products that solve the problem differently or solve
an important part of the problem.


3. OPEN-SOURCE ALTERNATIVES

Find relevant open-source projects, frameworks or platforms.


For every important competitor identify:

- Name
- Description
- Target users
- Main features
- Technology/AI capabilities if available
- Strengths
- Weaknesses
- Pricing if available
- What problem they solve
- Competitive gap
- Source URLs


============================================================
IMPORTANT
============================================================

DO NOT invent companies.

DO NOT invent product features.

DO NOT invent prices.

DO NOT invent source URLs.

If information cannot be verified, write:

"Unknown"


Use the supplied research as evidence.

Preserve the original source URLs.


============================================================
MOST IMPORTANT
============================================================

After analyzing competitors, identify:

1. Common weaknesses across existing solutions.

2. Problems users still face.

3. Features that existing products lack.

4. Technology gaps.

5. Market gaps.

6. Opportunities for a new product.

7. Potential differentiation ideas.


============================================================
RETURN VALID JSON
============================================================

Use exactly this structure:


{{
    "direct_competitors": [

        {{
            "name": "",
            "description": "",
            "target_users": [],
            "features": [],
            "technology": [],
            "strengths": [],
            "weaknesses": [],
            "pricing": "",
            "problem_solved": "",
            "competitive_gap": "",
            "sources": []
        }}

    ],


    "indirect_competitors": [

        {{
            "name": "",
            "description": "",
            "target_users": [],
            "features": [],
            "strengths": [],
            "weaknesses": [],
            "pricing": "",
            "problem_solved": "",
            "competitive_gap": "",
            "sources": []
        }}

    ],


    "open_source_competitors": [

        {{
            "name": "",
            "description": "",
            "features": [],
            "strengths": [],
            "weaknesses": [],
            "competitive_gap": "",
            "sources": []
        }}

    ],


    "common_weaknesses": [],

    "user_problems_still_unsolved": [],

    "technology_gaps": [],

    "market_gaps": [],

    "top_opportunities": [],

    "potential_differentiation": []
}}

"""


    # ========================================================
    # GEMINI MODEL FALLBACK SYSTEM
    # ========================================================

    models = [

        "gemini-3.6-flash",

        "gemini-3.5-flash",

        "gemini-3.5-flash-lite",

        "gemini-2.5-flash-lite"

    ]


    response = None

    successful_model = None


    # ========================================================
    # TRY EACH MODEL
    # ========================================================

    for model_name in models:

        print()
        print(
            f"Trying Gemini model: {model_name}"
        )

        try:

            response = gemini.models.generate_content(

                model=model_name,

                contents=prompt

            )

            successful_model = model_name

            print()
            print(
                f"SUCCESS: {model_name}"
            )

            break


        except Exception as error:

            print()
            print(
                f"FAILED: {model_name}"
            )

            print(
                f"Reason: {error}"
            )

            print(
                "Trying next model..."
            )

            time.sleep(2)


    # ========================================================
    # IF ALL MODELS FAIL
    # ========================================================

    if response is None:

        raise RuntimeError(

            "All Gemini models are currently unavailable. "
            "Please try again later."

        )


    # ========================================================
    # GET GEMINI RESPONSE
    # ========================================================

    text = response.text.strip()


    # ========================================================
    # REMOVE MARKDOWN JSON FENCES
    # ========================================================

    if text.startswith("```json"):

        text = text[
            len("```json"):
        ]


    elif text.startswith("```"):

        text = text[
            len("```"):
        ]


    if text.endswith("```"):

        text = text[
            :-len("```")
        ]


    text = text.strip()


    # ========================================================
    # CONVERT JSON
    # ========================================================

    try:

        result = json.loads(
            text
        )

    except json.JSONDecodeError:

        print()
        print("=" * 70)
        print("WARNING: GEMINI RETURNED INVALID JSON")
        print("=" * 70)

        print(text)

        return {

            "error":
                "Gemini returned invalid JSON.",

            "model":
                successful_model,

            "raw_response":
                text

        }


    # ========================================================
    # ADD MODEL INFORMATION
    # ========================================================

    result["_metadata"] = {

        "model_used":
            successful_model,

        "agent":
            "Competitor Agent",

        "research_provider":
            "Tavily",

        "analysis_provider":
            "Gemini"

    }


    return result


# ============================================================
# 7. SAVE COMPETITOR REPORT
# ============================================================

def save_report(report):

    # Create reports folder
    os.makedirs(
        "reports",
        exist_ok=True
    )


    file_path = (
        "reports/competitor_report.json"
    )


    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(

            report,

            file,

            indent=4,

            ensure_ascii=False

        )


    print()
    print("=" * 70)
    print("REPORT SAVED")
    print("=" * 70)

    print()
    print(
        f"File: {file_path}"
    )


# ============================================================
# 8. MAIN COMPETITOR AGENT
# ============================================================

def run_competitor_agent(
    problem_statement
):

    # --------------------------------------------------------
    # STEP 1
    # --------------------------------------------------------

    print()
    print(
        "STEP 1: Discovering competitors..."
    )

    research = discover_competitors(
        problem_statement
    )


    # --------------------------------------------------------
    # STEP 2
    # --------------------------------------------------------

    print()
    print(
        "STEP 2: Analyzing competitors..."
    )

    report = analyze_competitors(

        problem_statement,

        research

    )


    # --------------------------------------------------------
    # STEP 3
    # --------------------------------------------------------

    print()
    print(
        "STEP 3: Saving competitor report..."
    )

    save_report(
        report
    )


    # --------------------------------------------------------
    # STEP 4
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("COMPETITOR ANALYSIS COMPLETE")
    print("=" * 70)

    print()

    print(
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False
        )
    )


    return report


# ============================================================
# 9. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("INTELLIGENT COMPETITOR AGENT")
    print("=" * 70)

    print()
    print(
        "This agent uses:"
    )

    print(
        "Tavily  -> Web research"
    )

    print(
        "Gemini  -> Competitor analysis"
    )

    print()


    problem = input(
        "Enter your problem statement:\n> "
    ).strip()


    if not problem:

        print(
            "ERROR: Problem statement cannot be empty."
        )

        exit()


    run_competitor_agent(
        problem
    )