import json
from agent import GenAIPCConfigAgent

def main():
    agent = GenAIPCConfigAgent()
    print("====================================================")
    print("      Welcome to GenAI PC Configuration Agent       ")
    print("====================================================\n")

    user_prompt = input("Describe your desired PC build (e.g., '1440p Gaming PC under $1300'): ")
    if not user_prompt.strip():
        user_prompt = "Build me a 1440p Gaming PC for $1300"

    # Step 1: Initial Recommendation
    response = agent.generate_recommendation(user_prompt)
    
    print("\n" + "="*20 + " AGENT RECOMMENDATION " + "="*20)
    print(response.explanation)
    print("\n--- CONFIGURATION SUMMARY ---")
    print(f"CPU: {response.build.cpu.name} (${response.build.cpu.price})")
    print(f"Motherboard: {response.build.motherboard.name} (${response.build.motherboard.price})")
    print(f"RAM: {response.build.ram.name} (${response.build.ram.price})")
    print(f"GPU: {response.build.gpu.name if response.build.gpu else 'N/A'} (${response.build.gpu.price if response.build.gpu else 0})")
    print(f"Storage: {response.build.storage.name} (${response.build.storage.price})")
    print(f"PSU: {response.build.psu.name} (${response.build.psu.price})")
    print(f"Case: {response.build.case.name} (${response.build.case.price})")
    print(f"Cooler: {response.build.cooler.name} (${response.build.cooler.price})")
    print(f"TOTAL COST: ${response.build.total_cost:.2f} / ${response.requirements.budget:.2f}")
    print(f"COMPATIBILITY STATUS: {'✅ PASSED' if response.build.is_compatible else '❌ FAILED'}")
    print(f"SELF-CRITIQUE SCORE: {response.critique.score_out_of_10}/10")

    # Step 2: Interactive Feedback Loop
    while True:
        print("\n" + "-"*50)
        feedback = input("\nWould you like to make amends/feedback? (e.g., 'Switch to NVIDIA GPU', 'Reduce budget to $1100', or 'exit'): ")
        if feedback.strip().lower() in ["exit", "no", "n", "quit"]:
            print("\nThank you for using GenAI PC Configuration Agent!")
            break
        
        logging_resp = agent.generate_recommendation(user_prompt, user_feedback=feedback)
        print("\n" + "="*20 + " REVISED RECOMMENDATION " + "="*20)
        print(logging_resp.explanation)
        print(f"REVISED TOTAL COST: ${logging_resp.build.total_cost:.2f}")

if __name__ == "__main__":
    main()