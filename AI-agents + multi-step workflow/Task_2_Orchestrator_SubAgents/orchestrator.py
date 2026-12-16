
import ollama
import json


# ==========================================
# 1. CONFIGURATION
# ==========================================

MODEL = "llama3.2"

COMPANY_NAME = "Acme Corporation"

GOAL = f"Prepare an outreach brief for {COMPANY_NAME}"


# ==========================================
# 2. OLLAMA HELPER FUNCTION
# ==========================================

def call_llm(system_prompt, user_prompt):

    response = ollama.chat(
        model=MODEL,
        format="json" if "JSON_OBJECT" in system_prompt else "",
        messages=[
            {
                "role": "system",
                "content": system_prompt.replace("JSON_OBJECT", "")
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        options={
            "temperature": 0
        }
    )

    return response["message"]["content"]


# ==========================================
# 3. ORCHESTRATOR AGENT
# ==========================================

class Orchestrator:

    def __init__(self):

        self.system_prompt = """
        You are an AI Orchestrator.

        Your job is to manage specialist agents.

        When given a goal:

        1. Understand the goal.
        2. Create exactly three subtasks.
        3. The subtasks must be in this order:
           - research
           - draft
           - review
        4. Give each agent a clear task description.
        5. Do not perform the subtasks yourself.

        Return ONLY a valid JSON object.

        Required format:

        {
            "goal": "Main goal",
            "plan": [
                {
                    "task": "research",
                    "description": "Research company information"
                },
                {
                    "task": "draft",
                    "description": "Prepare outreach brief"
                },
                {
                    "task": "review",
                    "description": "Review the outreach brief"
                }
            ]
        }

        JSON_OBJECT
        """

    def create_plan(self, goal):

        print("\n========== ORCHESTRATOR ==========")

        print("Goal:", goal)

        try:

            response = ollama.chat(
                model=MODEL,
                format="json",
                messages=[
                    {
                        "role": "system",
                        "content": self.system_prompt.replace(
                            "JSON_OBJECT", ""
                        )
                    },
                    {
                        "role": "user",
                        "content": goal
                    }
                ],
                options={
                    "temperature": 0
                }
            )

            raw_output = response["message"]["content"]

            plan = json.loads(raw_output)

            required_tasks = [
                "research",
                "draft",
                "review"
            ]

            actual_tasks = [
                item["task"].lower()
                for item in plan["plan"]
            ]

            if actual_tasks != required_tasks:

                raise ValueError(
                    "Incorrect task sequence"
                )

            print("\nLLM successfully generated the plan!")

            return plan

        except Exception as error:

            print("\nPlan generation error:", error)

            print("Using fallback execution plan.")

            return {
                "goal": goal,
                "plan": [
                    {
                        "task": "research",
                        "description": "Research company information"
                    },
                    {
                        "task": "draft",
                        "description": "Prepare outreach brief"
                    },
                    {
                        "task": "review",
                        "description": "Review the outreach brief"
                    }
                ]
            }


# ==========================================
# 4. RESEARCH SUB-AGENT
# ==========================================

class ResearchAgent:

    def run(self, company):

        print("\n========== RESEARCH AGENT ==========")

        system_prompt = """
        You are a Company Research Specialist.

        Your task is to prepare research findings
        about the given company.

        Include:

        1. Company overview.
        2. Main products or services, if known.
        3. Potential business opportunities.
        4. Possible outreach angle.

        IMPORTANT RULES:

        - Acme Corporation is a fictional example.
        - Do not invent company facts.
        - Do not invent products, services or financial details.
        - Clearly identify unknown information.
        - Label potential opportunities as suggestions.
        - Do not claim to have performed live web research.
        - Return clear and concise findings.
        """

        # Context isolation:
        # Research agent receives only the company name.

        research_output = call_llm(
            system_prompt,
            f"Research this company: {company}"
        )

        print("\nResearch completed.")

        print(research_output)

        return research_output


# ==========================================
# 5. DRAFT SUB-AGENT
# ==========================================

class DraftAgent:

    def run(self, research_output):

        print("\n========== DRAFT AGENT ==========")

        system_prompt = """
        You are a Professional Outreach Writing Specialist.

        Your job is to create an outreach brief
        using the supplied research findings.

        Include:

        1. Company overview.
        2. Potential business opportunities.
        3. Outreach objective.
        4. Suggested value proposition.
        5. Professional outreach email.
        6. Suggested next step.

        IMPORTANT RULES:

        - Use only the supplied research findings.
        - Do not invent company facts.
        - Clearly label assumptions.
        - Use professional language.
        - Keep the email concise and clear.
        """

        # Context isolation:
        # Draft agent receives only research output.

        draft_output = call_llm(
            system_prompt,
            "Prepare an outreach brief using these findings:\n"
            + research_output
        )

        print("\nDraft completed.")

        print(draft_output)

        return draft_output


# ==========================================
# 6. REVIEW SUB-AGENT
# ==========================================

class ReviewAgent:

    def run(self, draft_output):

        print("\n========== REVIEW AGENT ==========")

        system_prompt = """
        You are an Outreach Quality Review Specialist.

        Your job is to review and improve
        the provided outreach brief.

        Check:

        1. Professional tone.
        2. Clarity.
        3. Relevance.
        4. Value proposition.
        5. Grammar.
        6. Unsupported claims.

        IMPORTANT RULES:

        - Correct unclear sentences.
        - Remove unsupported factual claims.
        - Preserve useful information.
        - Clearly label assumptions.
        - Return the complete improved outreach brief.
        """

        # Context isolation:
        # Review agent receives only the draft.

        reviewed_output = call_llm(
            system_prompt,
            "Review and improve this outreach brief:\n"
            + draft_output
        )

        print("\nReview completed.")

        print(reviewed_output)

        return reviewed_output


# ==========================================
# 7. MAIN ORCHESTRATION WORKFLOW
# ==========================================

def main():

    print("\n====================================")
    print(" AI MULTI-AGENT ORCHESTRATION SYSTEM")
    print("====================================")

    # Create orchestrator and sub-agents

    orchestrator = Orchestrator()

    researcher = ResearchAgent()

    drafter = DraftAgent()

    reviewer = ReviewAgent()

    # STEP 1: Orchestrator creates a plan

    plan = orchestrator.create_plan(GOAL)

    print("\n========== EXECUTION PLAN ==========")

    print(json.dumps(plan, indent=4))

    # STEP 2: Delegate research task

    research_task = plan["plan"][0]["description"]

    print("\nDelegating task:", research_task)

    research_result = researcher.run(
        COMPANY_NAME
    )

    # STEP 3: Delegate drafting task

    draft_task = plan["plan"][1]["description"]

    print("\nDelegating task:", draft_task)

    draft_result = drafter.run(
        research_result
    )

    # STEP 4: Delegate review task

    review_task = plan["plan"][2]["description"]

    print("\nDelegating task:", review_task)

    final_result = reviewer.run(
        draft_result
    )

    # STEP 5: Collect all agent outputs

    results = {

        "goal": GOAL,

        "execution_plan": plan,

        "research_output": research_result,

        "draft_output": draft_result,

        "review_output": final_result

    }

    # STEP 6: Produce final brief

    print("\n====================================")

    print("         FINAL OUTREACH BRIEF")

    print("====================================")

    print(final_result)

    print("\n========== WORKFLOW COMPLETED ==========")

    return results


# ==========================================
# 8. EXECUTE PROGRAM
# ==========================================

if __name__ == "__main__":

    try:

        main()

    except Exception as error:

        print("\nWorkflow error:", error)

        print(
            "Check whether Ollama is running "
            "and Llama 3.2 is installed."
        )
