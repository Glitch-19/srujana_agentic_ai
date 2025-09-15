import streamlit as st
import json
import pandas as pd
import random
import os
from PIL import Image
import io

# --- Helper Functions from the original project ---

def load_question_bank():
    """Loads the question bank from the JSON file."""
    with open('dataset/question_bank.JSON', 'r') as f:
        return json.load(f)

def select_question(question_bank, student_history):
    """Selects a new question, avoiding recently answered ones."""
    if student_history:
        recent_question_ids = [h['question_id'] for h in student_history[-3:] if 'question_id' in h]
        available_questions = [q for q in question_bank if q['id'] not in recent_question_ids]
        if not available_questions:
            return random.choice(question_bank)
        return random.choice(available_questions)
    return random.choice(question_bank)

def validate_solution(current_question, uploaded_image):
    """
    Simulated validation logic.
    In a real app, this would use OCR and a proper math validation engine.
    For this demo, we'll just pretend it's correct if an image is uploaded.
    """
    if uploaded_image is not None:
        # Simulate a 50/50 chance of being correct or incorrect for demo purposes
        if random.choice([True, False]):
            return True, {}
        else:
            # Simulate a common error
            error_analysis = {
                "error_step": 3,
                "error_type": "Factoring Error",
                "explanation": "It looks like there was a small mistake when factoring the equation. Remember to find two numbers that multiply to the constant term and add to the middle term's coefficient."
            }
            return False, error_analysis
    return False, {"error_type": "No submission", "explanation": "You didn't upload an image."}

def generate_feedback(error_analysis):
    """Generates feedback based on the error."""
    return (
        f"You're on the right track! However, I noticed an issue around step {error_analysis.get('error_step', 'N/A')}. "
        f"{error_analysis.get('explanation', 'Please review your steps.')} "
        "Take another look, correct your work, and upload the new image. You can do it!"
    )

# --- Streamlit App ---

st.set_page_config(page_title="Agentic Math Tutor", layout="wide")

st.title("Agentic AI Math Tutor 🧠")
st.write("Welcome! I'll help you master Class 10 math concepts. Solve the problem on paper and upload a picture of your solution.")

# --- Initialize State ---

if 'student_history' not in st.session_state:
    st.session_state.student_history = []

if 'correct_question_counter' not in st.session_state:
    st.session_state.correct_question_counter = 0

if 'question_bank' not in st.session_state:
    st.session_state.question_bank = load_question_bank()

if 'current_question' not in st.session_state or st.session_state.current_question is None:
    st.session_state.current_question = select_question(st.session_state.question_bank, st.session_state.student_history)

# --- Main App Logic ---

# Display the current question
st.header("Your Question:")
st.latex(st.session_state.current_question['question'].replace('x^2', 'x^2 ').replace('=', ' = '))

st.write("---")

# File uploader for the solution
uploaded_file = st.file_uploader("Upload an image of your handwritten solution", type=["png", "jpg", "jpeg"])

if uploaded_file is not None:
    # Display the uploaded image
    image = Image.open(uploaded_file)
    st.image(image, caption="Your Uploaded Solution", width=400)

    # Submit button
    if st.button("Submit My Solution"):
        with st.spinner("Analyzing your solution..."):
            # Simulate OCR and validation
            is_correct, error_analysis = validate_solution(st.session_state.current_question, uploaded_file)

            if is_correct:
                st.success("Excellent work! That's exactly right. Let's try another one.")
                st.balloons()
                
                # Update state
                st.session_state.correct_question_counter += 1
                st.session_state.student_history.append({
                    "question_id": st.session_state.current_question['id'],
                    "status": "correct"
                })
                
                # Check for completion
                if st.session_state.correct_question_counter >= 5:
                    st.header("🎉 Congratulations! You've mastered this topic! 🎉")
                    st.write("You have correctly solved 5 questions in a row. Great job!")
                    st.session_state.current_question = None # End session
                else:
                    # Select a new question
                    st.session_state.current_question = select_question(st.session_state.question_bank, st.session_state.student_history)
                
                # Rerun to display the new question or completion message
                st.experimental_rerun()

            else:
                # Generate and display feedback for incorrect solution
                feedback = generate_feedback(error_analysis)
                st.error(feedback)
                st.warning("Please correct your work on paper and upload a new image of the complete solution.")
                
                # Update history
                st.session_state.student_history.append({
                    "question_id": st.session_state.current_question['id'],
                    "status": "incorrect"
                })

st.write("---")

# --- Sidebar for Progress ---
st.sidebar.title("Your Progress")
st.sidebar.metric(label="Correct Answers in a Row", value=f"{st.session_state.correct_question_counter} / 5")

st.sidebar.header("Session History")
if not st.session_state.student_history:
    st.sidebar.write("No questions answered yet.")
else:
    # Display history in reverse chronological order
    for i, record in enumerate(reversed(st.session_state.student_history)):
        status_emoji = "✅" if record['status'] == 'correct' else "❌"
        st.sidebar.write(f"{i+1}. Q-ID: {record['question_id']} - {status_emoji}")

# Add a button to reset the session
if st.sidebar.button("Reset Session"):
    st.session_state.student_history = []
    st.session_state.correct_question_counter = 0
    st.session_state.current_question = select_question(st.session_state.question_bank, [])
    st.experimental_rerun()
