
import json
import logging
from graph import WorkflowGraph, TutorState
import pandas as pd

# Configure verbose logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def load_initial_data():
    logging.info("Loading initial data.")
    # Load question bank
    with open('dataset/question_bank.JSON', 'r') as f:
        question_bank = json.load(f)
    
    # Load or initialize student performance history
    try:
        student_history_df = pd.read_csv('dataset/student_performance.csv')
        student_history = student_history_df.to_dict('records')
    except FileNotFoundError:
        student_history = []
        
    logging.info(f"Loaded {len(question_bank)} questions and {len(student_history)} history records.")
    return question_bank, student_history

def main():
    logging.info("Starting the Agentic Math Tutor.")
    
    question_bank, student_history = load_initial_data()
    
    initial_state: TutorState = {
        "question_bank": question_bank,
        "student_history": student_history,
        "current_question": {},
        "solution_image": "",
        "extracted_steps": [],
        "is_correct": False,
        "error_analysis": {},
        "feedback_message": "",
        "correct_question_counter": 0
    }
    
    graph = WorkflowGraph()
    
    # The graph will run, and since the agents involve input(), it will be interactive.
    final_state = graph.run(initial_state)
    
    logging.info("Workflow finished. Final state:")
    # To prevent overly verbose output, we can select what to print
    final_state_summary = {
        "correct_question_counter": final_state['correct_question_counter'],
        "student_history": final_state['student_history']
    }
    print(json.dumps(final_state_summary, indent=4))

    # Save the updated student history
    if final_state['student_history']:
        updated_history_df = pd.DataFrame(final_state['student_history'])
        updated_history_df.to_csv('dataset/student_performance.csv', index=False)
        logging.info("Student performance history updated.")

if __name__ == "__main__":
    main()
