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
# 4. LOAD EVALUATION REPORT
# ============================================================

def load_evaluation_report():

    file_path = "reports/evaluation_report.json"

    if not os.path.exists(file_path):

        raise FileNotFoundError(
            "evaluation_report.json was not found. "
            "Run the Evaluation Agent first."
        )

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# 5. LOAD INNOVATION REPORT
# ============================================================

def load_innovation_report():

    file_path = "reports/innovation_report.json"

    if not os.path.exists(file_path):

        raise FileNotFoundError(
            "innovation_report.json was not found. "
            "Run the Innovation Agent first."
        )

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# 6. GENERATE SOLUTION BRIEF
# ============================================================

def generate_solution_brief(
    problem_statement,
    evaluation_report,
    innovation_report
):

    print()
    print("=" * 70)
    print("📝 SOLUTION BRIEF AGENT")
    print("=" * 70)


    evaluation_text = json.dumps(
        evaluation_report,
        indent=2,
        ensure_ascii=False
    )


    innovation_text = json.dumps(
        innovation_report,
        indent=2,
        ensure_ascii=False
    )


    # ========================================================
    # PROMPT
    # ========================================================

    prompt = f"""

You are the SOLUTION BRIEF AGENT in a multi-agent
hackathon system.

Your job is NOT to perform new research.

Your job is to convert the detailed analysis from the
previous agents into a VERY SHORT, CLEAR and CRISP
human-readable solution brief.

The person reading this brief should understand the
entire proposed solution in less than 60 seconds.


============================================================
ORIGINAL PROBLEM
============================================================

{problem_statement}


============================================================
EVALUATION REPORT
============================================================

{evaluation_text}


============================================================
INNOVATION REPORT
============================================================

{innovation_text}


============================================================
YOUR TASK
============================================================

Create a concise executive summary containing ONLY
the most important information.


The brief MUST explain:

1. EXACT PROBLEM
   What is the actual problem we are solving?

2. OUR SOLUTION
   How are we solving the problem?

3. BEST SOLUTION
   What exact solution/idea was selected by the
   Evaluation Agent?

4. HOW IT WORKS
   Explain the basic working in 2-4 simple steps.

5. PROTOTYPE TOOLS
   List the technologies/tools that should be used
   to build the prototype.

6. WHY THIS SOLUTION
   Give the strongest reason why this solution was
   selected.

7. EXPECTED IMPACT
   What useful result will the solution produce?


============================================================
IMPORTANT
============================================================

Keep the response extremely concise.

DO NOT:

- Repeat the research report.
- Repeat competitor analysis.
- Give long explanations.
- Invent technologies unnecessarily.
- Add unnecessary features.
- Generate code.
- Perform new research.

The human should be able to read the entire brief
in approximately 30-60 seconds.


============================================================
TOOL SELECTION
============================================================

Use tools already mentioned or implied by the previous
agents when possible.

Separate tools into:

AI / LLM
Research
Backend
Frontend
Database
Infrastructure
Deployment


============================================================
RETURN VALID JSON
============================================================

Return ONLY valid JSON.

Use exactly this structure:


{{
    "solution_brief": {{

        "problem": "",

        "solution": "",

        "best_solution": "",

        "how_it_works": [
            "",
            "",
            ""
        ],

        "prototype_tools": {{

            "ai_llm": [],

            "research": [],

            "backend": [],

            "frontend": [],

            "database": [],

            "infrastructure": [],

            "deployment": []

        }},

        "why_this_solution": "",

        "expected_impact": ""

    }},

    "human_approval": {{

        "decision": "PENDING",

        "approval_message":
            "Review the solution brief and approve or reject the proposed solution."

    }}

}}


============================================================
QUALITY RULE
============================================================

The result must be:

CLEAR
SHORT
SPECIFIC
REALISTIC
HACKATHON-FRIENDLY

Do not use vague statements such as:

"AI will improve everything."

Instead explain exactly what the proposed system does.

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
    # 8. TRY AVAILABLE MODELS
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
    # 9. CHECK RESPONSE
    # ========================================================

    if response is None:

        raise RuntimeError(
            "All Gemini models are currently unavailable."
        )


    # ========================================================
    # 10. CLEAN RESPONSE
    # ========================================================

    text = response.text.strip()


    if text.startswith("```json"):

        text = text[len("```json"):]


    elif text.startswith("```"):

        text = text[len("```"):]


    if text.endswith("```"):

        text = text[:-3]


    text = text.strip()


    # ========================================================
    # 11. PARSE JSON
    # ========================================================

    try:

        result = json.loads(text)


    except json.JSONDecodeError:

        print()
        print("=" * 70)
        print("❌ INVALID JSON FROM GEMINI")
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
    # 12. ADD METADATA
    # ========================================================

    result["_metadata"] = {

        "agent":
            "Solution Brief Agent",

        "model_used":
            successful_model,

        "input":
            "Evaluation Report + Innovation Report",

        "purpose":
            "Concise human-readable solution summary"

    }


    return result


# ============================================================
# 13. SAVE REPORT
# ============================================================

def save_report(report):

    os.makedirs(
        "reports",
        exist_ok=True
    )


    file_path = (
        "reports/solution_brief.json"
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
    print("📁 SOLUTION BRIEF SAVED")
    print("=" * 70)

    print()
    print(
        f"File: {file_path}"
    )


# ============================================================
# 14. DISPLAY HUMAN-READABLE BRIEF
# ============================================================

def display_brief(report):

    if "solution_brief" not in report:

        return


    brief = report["solution_brief"]


    print()
    print()
    print("=" * 70)
    print("🚀 SOLUTION BRIEF")
    print("=" * 70)


    print()
    print("🎯 EXACT PROBLEM")
    print("-" * 70)

    print(
        brief.get(
            "problem",
            "Not available"
        )
    )


    print()
    print("💡 OUR SOLUTION")
    print("-" * 70)

    print(
        brief.get(
            "solution",
            "Not available"
        )
    )


    print()
    print("🏆 BEST SOLUTION")
    print("-" * 70)

    print(
        brief.get(
            "best_solution",
            "Not available"
        )
    )


    print()
    print("⚙️ HOW IT WORKS")
    print("-" * 70)


    for index, step in enumerate(

        brief.get(
            "how_it_works",
            []
        ),

        start=1

    ):

        print(
            f"{index}. {step}"
        )


    print()
    print("🛠️ PROTOTYPE TOOLS")
    print("-" * 70)


    tools = brief.get(
        "prototype_tools",
        {}
    )


    for category, values in tools.items():

        if values:

            print(
                f"{category.upper()}: "
                + ", ".join(values)
            )


    print()
    print("⭐ WHY THIS SOLUTION")
    print("-" * 70)

    print(
        brief.get(
            "why_this_solution",
            "Not available"
        )
    )


    print()
    print("🌍 EXPECTED IMPACT")
    print("-" * 70)

    print(
        brief.get(
            "expected_impact",
            "Not available"
        )
    )


    print()
    print("=" * 70)
    print("👤 HUMAN APPROVAL REQUIRED")
    print("=" * 70)

    print()
    print(
        "Review the above solution before continuing."
    )

    print()
    print(
        "The next stage will begin only after approval."
    )

    print()


# ============================================================
# 15. MAIN AGENT
# ============================================================

def run_solution_brief_agent(
    problem_statement
):

    print()
    print(
        "Loading previous agent reports..."
    )


    evaluation_report = (
        load_evaluation_report()
    )


    innovation_report = (
        load_innovation_report()
    )


    print(
        "✅ Evaluation Report loaded."
    )

    print(
        "✅ Innovation Report loaded."
    )


    report = generate_solution_brief(

        problem_statement,

        evaluation_report,

        innovation_report

    )


    save_report(
        report
    )


    display_brief(
        report
    )


    return report


# ============================================================
# 16. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("📝 HACKATHON SOLUTION BRIEF AGENT")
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


    run_solution_brief_agent(
        problem
    )