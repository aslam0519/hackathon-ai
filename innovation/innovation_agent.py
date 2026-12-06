import os
import json
import time

from dotenv import load_dotenv
from google import genai


# ============================================================
# 1. LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# ============================================================
# 2. CHECK API KEY
# ============================================================

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing from your .env file."
    )


# ============================================================
# 3. CREATE GEMINI CLIENT
# ============================================================

gemini = genai.Client(
    api_key=GEMINI_API_KEY
)


# ============================================================
# 4. LOAD COMPETITOR REPORT
# ============================================================

def load_competitor_report():

    file_path = "reports/competitor_report.json"

    if not os.path.exists(file_path):

        raise FileNotFoundError(
            "competitor_report.json was not found. "
            "Run the Competitor Agent first."
        )

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# 5. LOAD RESEARCH REPORT
# ============================================================

def find_research_report():

    possible_files = [

        "reports/research_report.json",

        "reports/tavily_research.json",

        "reports/researcher_report.json"

    ]

    for file_path in possible_files:

        if os.path.exists(file_path):

            return file_path

    return None


def load_research_report():

    file_path = find_research_report()

    if file_path is None:

        print()
        print(
            "Research report file was not found."
        )

        print(
            "Innovation Agent will continue "
            "using the Competitor Report."
        )

        return {}

    print()
    print(
        f"Research report found: {file_path}"
    )

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# 6. GEMINI INNOVATION ANALYSIS
# ============================================================

def generate_innovations(
    problem_statement,
    competitor_report,
    research_report
):

    print()
    print("=" * 70)
    print("INNOVATION AGENT")
    print("=" * 70)

    competitor_text = json.dumps(
        competitor_report,
        indent=2,
        ensure_ascii=False
    )

    research_text = json.dumps(
        research_report,
        indent=2,
        ensure_ascii=False
    )


    # ========================================================
    # INNOVATION PROMPT
    # ========================================================

    prompt = f"""

You are an expert Innovation Strategy Agent.

We are building a solution for this problem:

============================================================
PROBLEM STATEMENT
============================================================

{problem_statement}


============================================================
COMPETITOR ANALYSIS
============================================================

{competitor_text}


============================================================
RESEARCH INFORMATION
============================================================

{research_text}


============================================================
YOUR OBJECTIVE
============================================================

Find opportunities to create a genuinely better solution.

Do NOT simply copy an existing competitor.

You must identify weaknesses, unmet needs, gaps and
opportunities and then create innovative solutions around them.


============================================================
STEP 1 — IDENTIFY THE CORE PROBLEM
============================================================

Explain:

- Who experiences this problem?
- Why does the problem exist?
- What causes the problem?
- What are the biggest pain points?
- What happens if the problem is not solved?


============================================================
STEP 2 — IDENTIFY EXISTING SOLUTION GAPS
============================================================

Study the competitor analysis.

Find:

- Common weaknesses
- Missing features
- Poor user experiences
- Expensive approaches
- Manual processes
- Scalability problems
- Integration problems
- AI limitations
- Automation limitations
- Accessibility problems
- Security/privacy concerns
- Problems that competitors do not solve


============================================================
STEP 3 — GENERATE INNOVATION IDEAS
============================================================

Generate 5 DIFFERENT solution ideas.

Each idea must:

- Solve a real problem
- Be meaningfully different from existing solutions
- Be technically possible
- Be suitable for a prototype
- Have a clear target user
- Have a clear value proposition


For every idea explain:

- Name
- One-line concept
- Problem solved
- Target users
- How it works
- Key features
- What makes it innovative
- What existing solutions it improves upon
- Required technologies
- Prototype difficulty
- Expected impact
- Main risks


============================================================
STEP 4 — SCORE THE IDEAS
============================================================

Score every idea from 1 to 10 for:

- Innovation
- Problem relevance
- Technical feasibility
- User value
- Market potential
- Prototype feasibility
- Differentiation


Calculate an overall score.

Use this formula:

Overall Score =
(
Innovation
+
Problem Relevance
+
Technical Feasibility
+
User Value
+
Market Potential
+
Prototype Feasibility
+
Differentiation
) / 7


============================================================
STEP 5 — SELECT THE BEST IDEA
============================================================

Choose the highest-potential idea.

Explain:

- Why this idea is better
- Why users would want it
- Why competitors do not already solve it
- What makes it technically feasible
- Why it is suitable for a hackathon prototype
- What the MVP should contain
- What can be added later


============================================================
STEP 6 — DESIGN THE MVP
============================================================

For the selected idea define:

1. MVP objective

2. Main user

3. Main user journey

4. Core features

5. Optional features

6. Technology stack

7. Frontend requirements

8. Backend requirements

9. Database requirements

10. AI requirements

11. External APIs

12. Deployment requirements


============================================================
STEP 7 — CREATE A BUILD PLAN
============================================================

Create a practical implementation roadmap:

Phase 1:
Basic prototype

Phase 2:
Backend

Phase 3:
AI integration

Phase 4:
Database

Phase 5:
Frontend

Phase 6:
Testing

Phase 7:
Deployment


============================================================
IMPORTANT RULES
============================================================

Do not invent competitor facts.

Do not claim something is missing from a competitor unless
the supplied evidence supports that conclusion.

Clearly distinguish:

- FACT
- INFERENCE
- PROPOSED IDEA


The goal is not to generate a random startup idea.

The goal is to create a solution that is:

REALISTIC
+
INNOVATIVE
+
DIFFERENTIATED
+
TECHNICALLY BUILDABLE
+
USEFUL


============================================================
RETURN VALID JSON
============================================================

Use exactly this structure:

{{
    "problem_analysis": {{
        "core_problem": "",
        "affected_users": [],
        "root_causes": [],
        "pain_points": [],
        "consequences": []
    }},

    "identified_gaps": [
        {{
            "gap": "",
            "evidence": "",
            "opportunity": ""
        }}
    ],

    "innovation_ideas": [
        {{
            "name": "",
            "concept": "",
            "problem_solved": "",
            "target_users": [],
            "how_it_works": "",
            "key_features": [],
            "innovation": "",
            "existing_solution_improved": "",
            "technologies": [],
            "prototype_difficulty": "",
            "expected_impact": "",
            "risks": [],

            "scores": {{
                "innovation": 0,
                "problem_relevance": 0,
                "technical_feasibility": 0,
                "user_value": 0,
                "market_potential": 0,
                "prototype_feasibility": 0,
                "differentiation": 0,
                "overall_score": 0
            }}
        }}
    ],

    "best_solution": {{
        "name": "",
        "reason": "",
        "unique_value": "",
        "target_users": [],
        "mvp_objective": "",
        "user_journey": [],
        "core_features": [],
        "future_features": [],
        "technology_stack": [],
        "frontend": [],
        "backend": [],
        "database": [],
        "ai_components": [],
        "external_apis": [],
        "deployment": []
    }},

    "build_roadmap": [
        {{
            "phase": "",
            "tasks": [],
            "expected_output": ""
        }}
    ]
}}

"""


    # ========================================================
    # 7. GEMINI MODEL FALLBACK
    # ========================================================

    models = [

        "gemini-3.6-flash",

        "gemini-3.5-flash",

        "gemini-3.5-flash-lite",

        "gemini-3.1-flash-lite",

        "gemini-2.5-flash"

    ]


    response = None

    successful_model = None


    # ========================================================
    # 8. TRY GEMINI MODELS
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
    # 9. IF ALL MODELS FAIL
    # ========================================================

    if response is None:

        raise RuntimeError(
            "All Gemini models are currently unavailable."
        )


    # ========================================================
    # 10. GET RESPONSE TEXT
    # ========================================================

    text = response.text.strip()


    # ========================================================
    # 11. REMOVE MARKDOWN JSON FENCES
    # ========================================================

    if text.startswith("```json"):

        text = text[len("```json"):]


    elif text.startswith("```"):

        text = text[len("```"):]


    if text.endswith("```"):

        text = text[:-3]


    text = text.strip()


    # ========================================================
    # 12. PARSE JSON
    # ========================================================

    try:

        result = json.loads(text)

    except json.JSONDecodeError:

        print()
        print("=" * 70)
        print("GEMINI RETURNED INVALID JSON")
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
    # 13. ADD METADATA
    # ========================================================

    result["_metadata"] = {

        "agent":
            "Innovation Agent",

        "model_used":
            successful_model,

        "input":
            "Research + Competitor Analysis",

        "analysis_provider":
            "Gemini"

    }


    return result


# ============================================================
# 14. SAVE INNOVATION REPORT
# ============================================================

def save_report(report):

    os.makedirs(
        "reports",
        exist_ok=True
    )

    file_path = (
        "reports/innovation_report.json"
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
    print("INNOVATION REPORT SAVED")
    print("=" * 70)

    print()
    print(
        f"File: {file_path}"
    )


# ============================================================
# 15. MAIN INNOVATION AGENT
# ============================================================

def run_innovation_agent(
    problem_statement
):

    # --------------------------------------------------------
    # LOAD COMPETITOR REPORT
    # --------------------------------------------------------

    print()
    print(
        "Loading competitor report..."
    )

    competitor_report = (
        load_competitor_report()
    )


    # --------------------------------------------------------
    # LOAD RESEARCH REPORT
    # --------------------------------------------------------

    print()
    print(
        "Loading research report..."
    )

    research_report = (
        load_research_report()
    )


    # --------------------------------------------------------
    # GENERATE INNOVATIONS
    # --------------------------------------------------------

    report = generate_innovations(

        problem_statement,

        competitor_report,

        research_report

    )


    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    save_report(
        report
    )


    # --------------------------------------------------------
    # DISPLAY
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("INNOVATION ANALYSIS COMPLETE")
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
# 16. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("INTELLIGENT INNOVATION AGENT")
    print("=" * 70)

    print()
    print(
        "Input:"
    )

    print(
        "Research Report"
    )

    print(
        "+"
    )

    print(
        "Competitor Report"
    )

    print()
    print(
        "Output:"
    )

    print(
        "Innovation Ideas + Best Solution + MVP Plan"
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


    run_innovation_agent(
        problem
    )