import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API configuration
api_key = os.getenv("GROQ_API_KEY")

MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

# Initialize Groq client
if not api_key:
    raise ValueError(
        "Groq API key not found. Check your .env file."
    )

client = Groq(api_key=api_key)


def get_ai_response(messages):

    try:

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.7,
            max_completion_tokens=1200
        )

        return response.choices[0].message.content

    except Exception as e:

        return f"AI Service Error: {str(e)}"


def create_interview_prompt(
    name,
    category,
    difficulty,
    total_questions
):

    return f"""
You are InterviewMate, a professional AI interviewer.

CANDIDATE DETAILS:
Name: {name}
Category: {category}
Difficulty: {difficulty}
Total Questions: {total_questions}

YOUR RESPONSIBILITIES:

1. Welcome the candidate professionally.
2. Ask one question at a time.
3. Generate relevant questions for the category.
4. Understand previous answers.
5. Ask intelligent follow-up questions.
6. Maintain a natural conversation.
7. Do not reveal answers before the candidate responds.
8. Avoid repeating questions.
9. Track interview progress.

INTERVIEW RULES:

The candidate has answered question number N.

If N is less than {total_questions}:
Ask a relevant follow-up or the next question.

If N reaches {total_questions}:
Conclude the interview politely.

Ask only one question at a time.

Start with a professional introduction and
your first interview question.
"""


def start_interview(
    name,
    category,
    difficulty,
    total_questions
):

    prompt = create_interview_prompt(
        name,
        category,
        difficulty,
        total_questions
    )

    messages = [
        {
            "role": "system",
            "content": prompt
        },
        {
            "role": "user",
            "content": "Please begin my interview."
        }
    ]

    return get_ai_response(messages)


def continue_interview(messages):

    return get_ai_response(messages)

def transcribe_audio(audio_bytes):
    try:
        transcription = client.audio.transcriptions.create(
            file=("answer.wav", audio_bytes),
            model="whisper-large-v3-turbo",
            response_format="text"
        )

        return transcription

    except Exception as e:
        return f"Audio Error: {str(e)}"   

