from modules.ai_interviewer import get_ai_response


def evaluate_interview(transcript, category, difficulty):

    prompt = f"""
You are an expert professional interview evaluator.

Evaluate the candidate's interview performance.

INTERVIEW DETAILS:
Category: {category}
Difficulty: {difficulty}

INTERVIEW TRANSCRIPT:
{transcript}

EVALUATION CRITERIA:

1. Technical Knowledge - 25 marks
2. Answer Accuracy - 25 marks
3. Communication Skills - 20 marks
4. Confidence and Clarity - 15 marks
5. Problem-Solving Ability - 15 marks

YOUR REPORT MUST CONTAIN:

1. Overall Score out of 100.
2. Individual scores for all five criteria.
3. Performance Level.
4. Strong Areas.
5. Weak Areas.
6. Suggestions for Improvement.
7. Recommended Topics to Study.

IMPORTANT RULES:

- Evaluate answers fairly.
- Do not give marks without evidence.
- Consider the selected difficulty.
- Give constructive feedback.
- Do not claim to measure actual confidence
  or body language from text responses.
- Return the report in professional Markdown.

"""

    messages = [
        {
            "role": "user",
            "content": prompt
        }
    ]

    return get_ai_response(messages)