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
# 4. FILE PATHS
# ============================================================

APPROVAL_FILE = "reports/approval_result.json"

INNOVATION_FILE = "reports/innovation_report.json"

COMPETITOR_FILE = "reports/competitor_report.json"

REVISED_FILE = "reports/revised_solution.json"


# ============================================================
# 5. GENERIC JSON LOADER
# ============================================================

def load_json_file(file_path):

    if not os.path.exists(file_path):

        raise FileNotFoundError(
            f"{file_path} was not found."
        )

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# 6. LOAD PREVIOUS REPORTS
# ============================================================

def load_previous_data():

    approval = load_json_file(
        APPROVAL_FILE
    )

    innovation = load_json_file(
        INNOVATION_FILE
    )

    competitor = load_json_file(
        COMPETITOR_FILE
    )

    return (
        approval,
        innovation,
        competitor
    )


# ============================================================
# 7. GENERATE REVISED SOLUTION
# ============================================================

def generate_revision(
    problem_statement,
    approval,
    innovation,
    competitor
):

    print()
    print("=" * 70)
    print("🔄 REVISION AGENT")
    print("=" * 70)


    approval_text = json.dumps(
        approval,
        indent=2,
        ensure_ascii=False
    )

    innovation_text = json.dumps(
        innovation,
        indent=2,
        ensure_ascii=False
    )

    competitor_text = json.dumps(
        competitor,
        indent=2,
        ensure_ascii=False
    )


    decision = approval.get(
        "decision",
        ""
    )

    feedback = approval.get(
        "feedback",
        ""
    )


    # ========================================================
    # DIFFERENT BEHAVIOR FOR REJECT / MODIFY
    # ========================================================

    if decision == "REJECT":

        instruction = """

The human completely rejected the previous solution.

Create a NEW and substantially improved solution.

Do not simply rename the old idea.

Use the rejection feedback to identify why the
previous solution was unsuitable.

Explore a different approach if necessary.

"""


    elif decision == "MODIFY":

        instruction = """

The human requested modifications.

Preserve the useful parts of the previous solution,
but modify it according to the human's feedback.

Do not ignore any explicit modification requested.

"""


    else:

        instruction = """

No revision is required because the solution was approved.

"""


    # ========================================================
    # PROMPT
    # ========================================================

    prompt = f"""

You are the REVISION AGENT in a hackathon
multi-agent system.

Your task is to improve a proposed solution based
on direct HUMAN FEEDBACK.

============================================================
PROBLEM STATEMENT
============================================================

{problem_statement}


============================================================
HUMAN DECISION
============================================================

{decision}


============================================================
HUMAN FEEDBACK
============================================================

{feedback}


============================================================
PREVIOUS INNOVATION REPORT
============================================================

{innovation_text}


============================================================
COMPETITOR REPORT
============================================================

{competitor_text}


============================================================
REVISION INSTRUCTION
============================================================

{instruction}


============================================================
GOAL
============================================================

Create a stronger solution that:

- Directly addresses the original problem
- Responds to the human's feedback
- Is meaningfully differentiated
- Is technically feasible
- Is suitable for a hackathon
- Has a realistic MVP
- Avoids unnecessary complexity
- Improves upon weaknesses of the previous solution


============================================================
REQUIRED ANALYSIS
============================================================

Explain:

1. What was wrong with the previous solution?

2. What did the human request?

3. What has changed?

4. Why is the new solution better?

5. What makes the new solution different?

6. What should be included in the MVP?

7. What should be excluded from the MVP?


============================================================
RETURN VALID JSON
============================================================

Return ONLY valid JSON.

Use this structure:

{{
    "revision_summary": {{

        "previous_problem": "",

        "human_feedback": "",

        "changes_made": [],

        "why_improved": ""

    }},

    "revised_solution": {{

        "name": "",

        "problem": "",

        "solution": "",

        "target_users": [],

        "unique_value": "",

        "innovation": "",

        "how_it_works": [],

        "core_features": [],

        "mvp_features": [],

        "excluded_from_mvp": [],

        "technology_stack": [],

        "frontend": [],

        "backend": [],

        "database": [],

        "ai_components": [],

        "external_apis": [],

        "deployment": []

    }},

    "revision_risks": [],

    "next_step": "Send revised solution to Evaluation Agent"

}}

"""


    # ========================================================
    # 8. GEMINI MODEL FALLBACK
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
    # 9. TRY MODELS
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

            print(
                f"✅ SUCCESS: {model_name}"
            )

            break


        except Exception as error:

            print(
                f"❌ FAILED: {model_name}"
            )

            print(
                f"Reason: {error}"
            )

            print(
                "Trying next model..."
            )

            time.sleep(2)


    # ========================================================
    # 10. CHECK RESPONSE
    # ========================================================

    if response is None:

        raise RuntimeError(
            "All Gemini models are currently unavailable."
        )


    # ========================================================
    # 11. CLEAN RESPONSE
    # ========================================================

    text = response.text.strip()


    if text.startswith("```json"):

        text = text[
            len("```json"):
        ]


    elif text.startswith("```"):

        text = text[
            len("```"):
        ]


    if text.endswith("```"):

        text = text[:-3]


    text = text.strip()


    # ========================================================
    # 12. PARSE JSON
    # ========================================================

    try:

        result = json.loads(
            text
        )


    except json.JSONDecodeError:

        print()
        print("=" * 70)
        print("❌ GEMINI RETURNED INVALID JSON")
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
            "Revision Agent",

        "model_used":
            successful_model,

        "human_decision":
            decision,

        "purpose":
            "Revise solution using human feedback"

    }


    return result


# ============================================================
# 14. SAVE REVISED SOLUTION
# ============================================================

def save_revised_solution(
    report
):

    os.makedirs(
        "reports",
        exist_ok=True
    )


    with open(
        REVISED_FILE,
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
    print("📁 REVISED SOLUTION SAVED")
    print("=" * 70)

    print()
    print(
        f"File: {REVISED_FILE}"
    )


# ============================================================
# 15. DISPLAY REVISED SOLUTION
# ============================================================

def display_revision(
    report
):

    solution = report.get(
        "revised_solution",
        {}
    )

    summary = report.get(
        "revision_summary",
        {}
    )


    print()
    print("=" * 70)
    print("🔄 REVISED SOLUTION")
    print("=" * 70)


    print()
    print("📝 WHAT CHANGED")
    print("-" * 70)

    for change in summary.get(
        "changes_made",
        []
    ):

        print(
            f"• {change}"
        )


    print()
    print("💡 NEW SOLUTION")
    print("-" * 70)

    print(
        solution.get(
            "solution",
            "Not available"
        )
    )


    print()
    print("🏆 SOLUTION NAME")
    print("-" * 70)

    print(
        solution.get(
            "name",
            "Not available"
        )
    )


    print()
    print("⚙️ HOW IT WORKS")
    print("-" * 70)

    for number, step in enumerate(

        solution.get(
            "how_it_works",
            []
        ),

        start=1

    ):

        print(
            f"{number}. {step}"
        )


    print()
    print("🚀 MVP FEATURES")
    print("-" * 70)

    for feature in solution.get(
        "mvp_features",
        []
    ):

        print(
            f"• {feature}"
        )


    print()
    print("=" * 70)

    print(
        "NEXT: Evaluation Agent"
    )

    print("=" * 70)


# ============================================================
# 16. MAIN REVISION AGENT
# ============================================================

def run_revision_agent(
    problem_statement
):

    print()
    print(
        "Loading previous agent reports..."
    )


    approval, innovation, competitor = (
        load_previous_data()
    )


    decision = approval.get(
        "decision"
    )


    if decision not in [
        "REJECT",
        "MODIFY"
    ]:

        print()
        print(
            "No revision required."
        )

        print(
            f"Current decision: {decision}"
        )

        return None


    print(
        f"Human decision: {decision}"
    )


    report = generate_revision(

        problem_statement,

        approval,

        innovation,

        competitor

    )


    save_revised_solution(
        report
    )


    display_revision(
        report
    )


    return report


# ============================================================
# 17. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("🔄 HACKATHON REVISION AGENT")
    print("=" * 70)

    print()

    problem = input(
        "Enter your problem statement:\n> "
    ).strip()


    if not problem:

        print(
            "ERROR: Problem statement cannot be empty."
        )

        exit()


    run_revision_agent(
        problem
    )