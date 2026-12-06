import os
import json
from datetime import datetime


# ============================================================
# FILE PATHS
# ============================================================

SOLUTION_BRIEF_FILE = "reports/solution_brief.json"
APPROVAL_FILE = "reports/approval_result.json"


# ============================================================
# LOAD SOLUTION BRIEF
# ============================================================

def load_solution_brief():

    if not os.path.exists(SOLUTION_BRIEF_FILE):

        raise FileNotFoundError(
            "solution_brief.json was not found. "
            "Run the Solution Brief Agent first."
        )

    with open(
        SOLUTION_BRIEF_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# DISPLAY SOLUTION
# ============================================================

def display_solution_brief(report):

    brief = report.get(
        "solution_brief",
        {}
    )

    print()
    print("=" * 70)
    print("📝 SOLUTION FOR HUMAN APPROVAL")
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

    print("💡 PROPOSED SOLUTION")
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

    steps = brief.get(
        "how_it_works",
        []
    )

    for number, step in enumerate(
        steps,
        start=1
    ):

        print(
            f"{number}. {step}"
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


# ============================================================
# SAVE APPROVAL RESULT
# ============================================================

def save_approval_result(
    decision,
    feedback=""
):

    result = {

        "decision": decision,

        "feedback": feedback,

        "timestamp":
            datetime.now().isoformat(),

        "next_action": ""

    }


    if decision == "APPROVE":

        result["next_action"] = (
            "Proceed to Product Manager Agent."
        )


    elif decision == "REJECT":

        result["next_action"] = (
            "Send solution back to Revision Agent."
        )


    elif decision == "MODIFY":

        result["next_action"] = (
            "Send human modification request "
            "to Revision Agent."
        )


    os.makedirs(
        "reports",
        exist_ok=True
    )


    with open(
        APPROVAL_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            result,
            file,
            indent=4,
            ensure_ascii=False
        )


    print()

    print(
        f"Approval result saved to: "
        f"{APPROVAL_FILE}"
    )

    return result


# ============================================================
# HUMAN APPROVAL
# ============================================================

def human_approval():

    report = load_solution_brief()

    display_solution_brief(
        report
    )

    print()
    print("=" * 70)
    print("👤 HUMAN APPROVAL")
    print("=" * 70)

    print()

    print("Choose an option:")

    print()
    print("1. ✅ APPROVE")
    print("2. ❌ REJECT")
    print("3. ✏️ MODIFY")

    print()

    while True:

        choice = input(
            "Enter 1, 2 or 3: "
        ).strip()


        if choice == "1":

            print()
            print("=" * 70)
            print("✅ SOLUTION APPROVED")
            print("=" * 70)

            print()
            print(
                "Proceeding to Product Manager Agent."
            )

            return save_approval_result(
                "APPROVE"
            )


        elif choice == "2":

            print()

            feedback = input(
                "Why are you rejecting this solution?\n> "
            ).strip()


            if not feedback:

                feedback = (
                    "Human rejected the solution "
                    "without additional feedback."
                )


            print()
            print("=" * 70)
            print("❌ SOLUTION REJECTED")
            print("=" * 70)

            print()
            print(
                "The solution will be sent "
                "back for revision."
            )

            return save_approval_result(
                "REJECT",
                feedback
            )


        elif choice == "3":

            print()

            feedback = input(
                "What changes do you want?\n> "
            ).strip()


            if not feedback:

                print(
                    "Please provide at least "
                    "one modification."
                )

                continue


            print()
            print("=" * 70)
            print("✏️ MODIFICATION REQUESTED")
            print("=" * 70)

            print()
            print(
                "The solution will be revised "
                "using your instructions."
            )

            return save_approval_result(
                "MODIFY",
                feedback
            )


        else:

            print()
            print(
                "Invalid choice."
            )

            print(
                "Please enter 1, 2 or 3."
            )


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("👤 HUMAN-IN-THE-LOOP APPROVAL")
    print("=" * 70)

    print()

    human_approval()