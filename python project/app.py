from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "change-this-secret-key"


# Quiz data: 5 Python questions
QUIZ_QUESTIONS = [
    {
        "question": "Which keyword is used to define a function in Python?",
        "options": ["func", "define", "def", "function"],
        "answer_index": 2,
    },
    {
        "question": "What is the output of print(type([]))?",
        "options": ["<class 'list'>", "<class 'tuple'>", "<class 'dict'>", "<class 'set'>"],
        "answer_index": 0,
    },
    {
        "question": "Which of the following is used to handle exceptions in Python?",
        "options": ["try-except", "do-catch", "if-else", "loop-except"],
        "answer_index": 0,
    },
    {
        "question": "What is the correct way to open a file named \"data.txt\" for reading?",
        "options": ["open(\"data.txt\", \"r\")", "open.file(\"data.txt\")", "file.open(\"data.txt\")", "open.read(\"data.txt\")"],
        "answer_index": 0,
    },
    {
        "question": "Which data type is immutable in Python?",
        "options": ["List", "Dictionary", "Set", "Tuple"],
        "answer_index": 3,
    },
]

NUM_QUESTIONS = len(QUIZ_QUESTIONS)


def init_session_state() -> None:
    if "answers" not in session or not isinstance(session.get("answers"), list) or len(session.get("answers")) != NUM_QUESTIONS:
        session["answers"] = [None] * NUM_QUESTIONS


@app.route("/")
def index():
    return render_template("index.html", num_questions=NUM_QUESTIONS)


@app.route("/start")
def start_quiz():
    session.clear()
    init_session_state()
    return redirect(url_for("quiz", q=0))


@app.route("/quiz", methods=["GET", "POST"]) 
def quiz():
    init_session_state()

    try:
        current_index = int(request.args.get("q", 0))
    except ValueError:
        current_index = 0

    current_index = max(0, min(NUM_QUESTIONS - 1, current_index))

    if request.method == "POST":
        selected_option = request.form.get("option")
        if selected_option is not None:
            try:
                selected_index = int(selected_option)
                if 0 <= selected_index < 4:
                    answers = session.get("answers", [None] * NUM_QUESTIONS)
                    answers[current_index] = selected_index
                    session["answers"] = answers
            except ValueError:
                pass

        action = request.form.get("action")
        if action == "prev":
            next_index = max(0, current_index - 1)
            return redirect(url_for("quiz", q=next_index))
        elif action == "next":
            next_index = min(NUM_QUESTIONS - 1, current_index + 1)
            return redirect(url_for("quiz", q=next_index))
        elif action == "submit":
            return redirect(url_for("result"))

    question = QUIZ_QUESTIONS[current_index]
    saved_answer = session.get("answers", [None] * NUM_QUESTIONS)[current_index]

    return render_template(
        "quiz.html",
        question_index=current_index,
        total_questions=NUM_QUESTIONS,
        question=question["question"],
        options=question["options"],
        saved_answer=saved_answer,
    )


@app.route("/result")
def result():
    init_session_state()
    answers = session.get("answers", [None] * NUM_QUESTIONS)

    score = 0
    details = []
    for idx, q in enumerate(QUIZ_QUESTIONS):
        correct_index = q["answer_index"]
        user_index = answers[idx]
        is_correct = user_index == correct_index
        if is_correct:
            score += 1
        details.append(
            {
                "question": q["question"],
                "options": q["options"],
                "correct_index": correct_index,
                "user_index": user_index,
                "is_correct": is_correct,
            }
        )

    return render_template("result.html", score=score, total=NUM_QUESTIONS, details=details)


if __name__ == "__main__":
    app.run(debug=True)
