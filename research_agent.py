import json

from researchers.gemini_researcher import research_with_gemini
from researchers.tavily_researcher import research_with_tavily
from researchers.research_synthesizer import synthesize_research


def run_research(problem_statement):

    print("\n" + "=" * 70)
    print("🌐 RESEARCH AGENT")
    print("=" * 70)

    results = {}

    # --------------------------------------------------
    # 1. TAVILY WEB RESEARCH
    # --------------------------------------------------

    print("\n🟢 Running Tavily Web Research...")

    tavily_result = research_with_tavily(problem_statement)

    results["tavily"] = tavily_result

    if tavily_result["status"] == "success":
        print("✅ Tavily research completed.")
    else:
        print("⚠️ Tavily research unavailable.")

    # --------------------------------------------------
    # 2. GEMINI RESEARCH
    # --------------------------------------------------

    print("\n🔵 Running Gemini Research...")

    try:

        gemini_result = research_with_gemini(problem_statement)

        results["gemini"] = {
            "status": "success",
            "data": gemini_result
        }

        print("✅ Gemini research completed.")

    except Exception as e:

        results["gemini"] = {
            "status": "error",
            "data": str(e)
        }

        print("❌ Gemini research failed.")
        print(e)

    # --------------------------------------------------
    # 3. RESEARCH SYNTHESIS
    # --------------------------------------------------

    print("\n🧠 Synthesizing research...")

    try:

        synthesized_report = synthesize_research(
            problem_statement,
            results["tavily"],
            results["gemini"]
        )

        results["synthesis"] = {
            "status": "success",
            "data": synthesized_report
        }

        print("✅ Research synthesis completed.")

    except Exception as e:

        results["synthesis"] = {
            "status": "error",
            "data": str(e)
        }

        print("❌ Research synthesis failed.")
        print(e)

    return results


# ------------------------------------------------------
# TEST RESEARCH AGENT
# ------------------------------------------------------

if __name__ == "__main__":

    print("=" * 70)
    print("🌐 HACKATHON RESEARCH AGENT")
    print("=" * 70)

    problem = input(
        "\nEnter your hackathon problem statement:\n> "
    )

    results = run_research(problem)

    # --------------------------------------------------
    # DISPLAY TAVILY RESULTS
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("🟢 TAVILY WEB RESEARCH")
    print("=" * 70)

    print(
        json.dumps(
            results["tavily"],
            indent=2
        )
    )

    # --------------------------------------------------
    # DISPLAY GEMINI RESULTS
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("🔵 GEMINI RESEARCH")
    print("=" * 70)

    print(
        results["gemini"]
    )

    # --------------------------------------------------
    # DISPLAY FINAL SYNTHESIS
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("🧠 FINAL RESEARCH REPORT")
    print("=" * 70)

    if results["synthesis"]["status"] == "success":

        print(
            results["synthesis"]["data"]
        )

    else:

        print(
            "Research synthesis failed:"
        )

        print(
            results["synthesis"]["data"]
        )