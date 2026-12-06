import os
import sys
import json
import subprocess


# ============================================================
# HACKATHON AI - MASTER ORCHESTRATOR
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")


# ============================================================
# HELPER: RUN AN AGENT
# ============================================================

def run_agent(script_path, problem_statement=None):

    full_path = os.path.join(BASE_DIR, script_path)

    print("\n")
    print("=" * 75)
    print(f"RUNNING: {script_path}")
    print("=" * 75)

    if not os.path.exists(full_path):
        print(f"ERROR: Agent not found: {full_path}")
        return False

    try:

        if problem_statement is not None:

            result = subprocess.run(
                [sys.executable, full_path],
                input=problem_statement + "\n",
                text=True
            )

        else:

            result = subprocess.run(
                [sys.executable, full_path]
            )

        if result.returncode != 0:

            print()
            print(f"❌ Agent failed: {script_path}")

            return False

        print()
        print(f"✅ Agent completed: {script_path}")

        return True

    except Exception as error:

        print()
        print(f"❌ Error running {script_path}")
        print(error)

        return False


# ============================================================
# HELPER: LOAD JSON REPORT
# ============================================================

def load_report(filename):

    path = os.path.join(
        REPORTS_DIR,
        filename
    )

    if not os.path.exists(path):

        print(
            f"⚠️ Report not found: {filename}"
        )

        return {}

    try:

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except Exception as error:

        print(
            f"⚠️ Could not read {filename}: {error}"
        )

        return {}


# ============================================================
# RESEARCH PIPELINE
# ============================================================

def run_research(problem):

    print("\n")
    print("=" * 75)
    print("🔍 RESEARCH STAGE")
    print("=" * 75)

    # Gemini research

    run_agent(
        "researchers/gemini_researcher.py",
        problem
    )

    # Tavily research

    run_agent(
        "researchers/tavily_researcher.py",
        problem
    )

    # Research synthesis

    run_agent(
        "researchers/research_synthesizer.py",
        problem
    )


# ============================================================
# MAIN PIPELINE
# ============================================================

def run_pipeline(problem):

    os.makedirs(
        REPORTS_DIR,
        exist_ok=True
    )

    print("\n")
    print("=" * 75)
    print("🚀 HACKATHON MULTI-AGENT SYSTEM")
    print("=" * 75)

    print()
    print("Problem statement received.")
    print("The problem will NOT be requested again by the Manager.")

    # --------------------------------------------------------
    # STEP 1 - RESEARCH
    # --------------------------------------------------------

    run_research(problem)

    # --------------------------------------------------------
    # STEP 2 - COMPETITOR
    # --------------------------------------------------------

    run_agent(
        "competitors/competitor_agent.py",
        problem
    )

    # --------------------------------------------------------
    # STEP 3 - INNOVATION
    # --------------------------------------------------------

    run_agent(
        "innovation/innovation_agent.py",
        problem
    )

    # --------------------------------------------------------
    # STEP 4 - EVALUATION
    # --------------------------------------------------------

    run_agent(
        "evaluation/evaluation_agent.py",
        problem
    )

    # --------------------------------------------------------
    # STEP 5 - SOLUTION BRIEF
    # --------------------------------------------------------

    run_agent(
        "solution_brief/solution_brief_agent.py",
        problem
    )

    # --------------------------------------------------------
    # STEP 6 - HUMAN APPROVAL
    # --------------------------------------------------------

    print("\n")
    print("=" * 75)
    print("👤 HUMAN APPROVAL")
    print("=" * 75)

    run_agent(
        "approval/human_approval.py"
    )

    # --------------------------------------------------------
    # READ HUMAN DECISION
    # --------------------------------------------------------

    approval = load_report(
        "approval_result.json"
    )

    decision = str(
        approval.get(
            "decision",
            ""
        )
    ).upper()

    print()
    print(
        f"Human decision: {decision}"
    )

    # --------------------------------------------------------
    # REJECT / MODIFY LOOP
    # --------------------------------------------------------

    revision_count = 0

    while decision in ["REJECT", "MODIFY"]:

        revision_count += 1

        print("\n")
        print("=" * 75)
        print(
            f"🔄 REVISION CYCLE {revision_count}"
        )
        print("=" * 75)

        # Revision Agent

        run_agent(
            "revision/revision_agent.py",
            problem
        )

        # Re-evaluation

        run_agent(
            "evaluation/evaluation_agent.py",
            problem
        )

        # New solution brief

        run_agent(
            "solution_brief/solution_brief_agent.py",
            problem
        )

        # Human approval again

        run_agent(
            "approval/human_approval.py"
        )

        # Read new decision

        approval = load_report(
            "approval_result.json"
        )

        decision = str(
            approval.get(
                "decision",
                ""
            )
        ).upper()

        print()
        print(
            f"New human decision: {decision}"
        )

    # --------------------------------------------------------
    # APPROVED
    # --------------------------------------------------------

    if decision == "APPROVE":

        print("\n")
        print("=" * 75)
        print("🎉 SOLUTION APPROVED")
        print("=" * 75)

        print()
        print(
            "The idea-selection phase is complete."
        )

        print()
        print(
            "➡️ Next phase: Prototype Building"
        )

        print()
        print(
            "Product Manager → Architecture → "
            "Database → Backend → Frontend → "
            "Coding → Testing → Security → Deployment"
        )

    else:

        print("\n")
        print("=" * 75)
        print("⚠️ PIPELINE STOPPED")
        print("=" * 75)

        print(
            f"Unknown approval decision: {decision}"
        )


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print("\n")
    print("=" * 75)
    print("🤖 HACKATHON AI MULTI-AGENT ORCHESTRATOR")
    print("=" * 75)

    print()
    print("Enter your problem statement ONCE.")
    print()

    problem = input(
        "Problem statement:\n> "
    ).strip()

    if not problem:

        print()
        print(
            "❌ Problem statement cannot be empty."
        )

        sys.exit(1)

    run_pipeline(
        problem
    )