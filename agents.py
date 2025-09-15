
import logging
import random
from typing import Dict, Any, List
import pandas as pd
import os
import json

# Configure verbose logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def select_question(state: Dict[str, Any]) -> Dict[str, Any]:
    logging.info("Selecting a new question.")
    question_bank = state['question_bank']
    student_history = state['student_history']
    
    # Simple logic to avoid recent questions
    if student_history:
        recent_question_ids = [h['question_id'] for h in student_history[-3:] if 'question_id' in h]
        available_questions = [q for q in question_bank if q['id'] not in recent_question_ids]
        if not available_questions:
            available_questions = question_bank # fallback if all questions are recent
    else:
        available_questions = question_bank

    selected_question = random.choice(available_questions)
    logging.info(f"Selected question ID: {selected_question['id']}")
    
    state['current_question'] = selected_question
    # This is a placeholder for presenting the question to the user
    print(f"\nNew Question: {selected_question['question']}")
    
    return state

def process_solution_image(state: Dict[str, Any]) -> Dict[str, Any]:
    logging.info("Processing solution image.")
    # In a real application, this would involve OCR processing of the image.
    # For now, we simulate by taking manual input.
    print("Please enter the steps of your solution, separated by a new line. Type 'done' when finished.")
    steps = []
    while True:
        step = input("Step: ")
        if step.lower() == 'done':
            break
        steps.append(step)
    
    state['extracted_steps'] = steps
    logging.info(f"Extracted steps: {steps}")
    return state

def validate_solution_steps(state: Dict[str, Any]) -> Dict[str, Any]:
    logging.info("Validating solution steps.")
    current_question = state['current_question']
    extracted_steps = state['extracted_steps']
    
    # Simulated validation logic
    # In a real scenario, this would involve a more robust mathematical check.
    correct_solution_steps = current_question.get('solution_steps', [])
    
    is_correct = True
    error_analysis = {}

    if len(extracted_steps) != len(correct_solution_steps):
        is_correct = False
        error_analysis = {
            "error_step": len(extracted_steps),
            "error_type": "Incorrect number of steps",
            "explanation": f"You provided {len(extracted_steps)} steps, but the correct solution has {len(correct_solution_steps)} steps."
        }
    else:
        for i, step in enumerate(extracted_steps):
            if step.replace(" ", "") != correct_solution_steps[i].replace(" ", ""):
                is_correct = False
                error_analysis = {
                    "error_step": i + 1,
                    "error_type": "Calculation Error", # This is a placeholder
                    "explanation": f"There seems to be a mistake in step {i + 1}. Your step was '{step}', but it should be '{correct_solution_steps[i]}'."
                }
                break

    state['is_correct'] = is_correct
    state['error_analysis'] = error_analysis
    
    if is_correct:
        logging.info("Solution is correct.")
        state['correct_question_counter'] = state.get('correct_question_counter', 0) + 1
        state['student_history'].append({"question_id": current_question['id'], "status": "correct"})
    else:
        logging.info(f"Solution is incorrect. Error: {error_analysis}")
        state['student_history'].append({"question_id": current_question['id'], "status": "incorrect"})

    return state

def generate_feedback(state: Dict[str, Any]) -> Dict[str, Any]:
    logging.info("Generating feedback for the student.")
    error_analysis = state['error_analysis']
    current_question = state['current_question']
    
    # This simulates a call to an LLM to get a more detailed explanation.
    # In a real application, you would pass the error details to a language model.
    error_step_index = error_analysis['error_step'] - 1
    student_step = state['extracted_steps'][error_step_index]
    correct_step = current_question['solution_steps'][error_step_index]

    # Heuristic-based analysis to provide better feedback
    feedback_prompt = f"""
    A student is solving the math problem: "{current_question['question']}"
    The student made a mistake at step {error_analysis['error_step']}.
    The student's incorrect step was: "{student_step}"
    The correct step should have been: "{correct_step}"

    Please provide feedback that does the following:
    1. Acknowledge the student's effort.
    2. Clearly explain the mistake and the underlying mathematical concept they might have misunderstood.
    3. Give a hint for how to correct the step without giving away the direct answer.
    4. Encourage them to try again.
    """

    # Simulated LLM response based on the prompt
    # This is a more sophisticated template than before.
    feedback_message = (
        f"You're on the right track, great effort!\n"
        f"Let's take a closer look at step {error_analysis['error_step']}. You wrote: '{student_step}'.\n"
        f"It seems there might be a small mix-up here. Remember the rules for this type of problem. For example, when factoring a quadratic equation like x^2 + bx + c, we look for two numbers that multiply to 'c' and add up to 'b'.\n"
        f"Take another look at your work for that step. What should the correct numbers be?\n"
        f"Please correct it from there and resubmit your answer. You can do it!"
    )
    
    state['feedback_message'] = feedback_message
    print(f"\nFeedback: {feedback_message}")

    # Save logs
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    log_file = os.path.join(log_dir, "tutor_log.json")
    
    log_entry = {
        "timestamp": pd.Timestamp.now().isoformat(),
        "session_id": "session_123", # Placeholder
        "student_id": "student_abc", # Placeholder
        "question_id": state['current_question']['id'],
        "is_correct": state['is_correct'],
        "error_analysis": error_analysis,
        "feedback": feedback_message,
        "steps": state['extracted_steps']
    }
    
    logs = []
    if os.path.exists(log_file):
        with open(log_file, 'r') as f:
            try:
                logs = json.load(f)
            except json.JSONDecodeError:
                logs = [] # Start with an empty list if the file is empty or corrupt
    
    logs.append(log_entry)
    
    with open(log_file, 'w') as f:
        json.dump(logs, f, indent=4)
        
    logging.info("Log entry saved.")

    return state
