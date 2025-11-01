from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
import os

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000"])

DATABASE_PATH = os.getenv('DATABASE_PATH', 'data/quiz.db')

def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = get_db()
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS quizzes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id INTEGER NOT NULL,
            question_text TEXT NOT NULL,
            question_type TEXT DEFAULT 'multiple_choice',
            options TEXT,
            correct_answer TEXT NOT NULL,
            points INTEGER DEFAULT 1,
            FOREIGN KEY (quiz_id) REFERENCES quizzes (id)
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            quiz_id INTEGER NOT NULL,
            answers TEXT NOT NULL,
            score REAL,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (quiz_id) REFERENCES quizzes (id)
        )
    ''')
    
    conn.commit()
    
    # Seed data
    count = conn.execute('SELECT COUNT(*) as count FROM quizzes').fetchone()['count']
    if count == 0:
        cursor = conn.execute(
            'INSERT INTO quizzes (course_id, title, description) VALUES (?, ?, ?)',
            (1, 'Python Basics Quiz', 'Test your knowledge of Python fundamentals')
        )
        quiz_id = cursor.lastrowid
        
        questions = [
            (quiz_id, 'What is the output of print(2 ** 3)?', 'multiple_choice', 
             json.dumps(['6', '8', '9', '5']), '8', 1),
            (quiz_id, 'Which keyword is used to define a function in Python?', 'multiple_choice',
             json.dumps(['func', 'def', 'function', 'define']), 'def', 1),
            (quiz_id, 'Is Python case-sensitive?', 'multiple_choice',
             json.dumps(['Yes', 'No']), 'Yes', 1),
        ]
        conn.executemany(
            'INSERT INTO questions (quiz_id, question_text, question_type, options, correct_answer, points) VALUES (?, ?, ?, ?, ?, ?)',
            questions
        )
        conn.commit()
    
    conn.close()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'quiz-service'})

@app.route('/quizzes/course/<int:course_id>', methods=['GET'])
def get_course_quizzes(course_id):
    conn = get_db()
    quizzes = conn.execute(
        'SELECT * FROM quizzes WHERE course_id = ?',
        (course_id,)
    ).fetchall()
    conn.close()
    
    return jsonify([{
        'id': quiz['id'],
        'course_id': quiz['course_id'],
        'title': quiz['title'],
        'description': quiz['description'],
        'created_at': quiz['created_at']
    } for quiz in quizzes])

@app.route('/quizzes/<int:quiz_id>', methods=['GET'])
def get_quiz(quiz_id):
    conn = get_db()
    quiz = conn.execute('SELECT * FROM quizzes WHERE id = ?', (quiz_id,)).fetchone()
    
    if not quiz:
        conn.close()
        return jsonify({'error': 'Quiz not found'}), 404
    
    questions = conn.execute(
        'SELECT id, quiz_id, question_text, question_type, options, points FROM questions WHERE quiz_id = ?',
        (quiz_id,)
    ).fetchall()
    conn.close()
    
    return jsonify({
        'id': quiz['id'],
        'course_id': quiz['course_id'],
        'title': quiz['title'],
        'description': quiz['description'],
        'questions': [{
            'id': q['id'],
            'quiz_id': q['quiz_id'],
            'question_text': q['question_text'],
            'question_type': q['question_type'],
            'options': json.loads(q['options']) if q['options'] else [],
            'points': q['points']
        } for q in questions]
    })

@app.route('/quizzes', methods=['POST'])
def create_quiz():
    data = request.json
    course_id = data.get('course_id')
    title = data.get('title')
    description = data.get('description')
    
    if not course_id or not title:
        return jsonify({'error': 'course_id and title required'}), 400
    
    conn = get_db()
    cursor = conn.execute(
        'INSERT INTO quizzes (course_id, title, description) VALUES (?, ?, ?)',
        (course_id, title, description)
    )
    conn.commit()
    quiz_id = cursor.lastrowid
    conn.close()
    
    return jsonify({
        'message': 'Quiz created successfully',
        'quiz_id': quiz_id
    }), 201

@app.route('/questions', methods=['POST'])
def create_question():
    data = request.json
    quiz_id = data.get('quiz_id')
    question_text = data.get('question_text')
    question_type = data.get('question_type', 'multiple_choice')
    options = data.get('options', [])
    correct_answer = data.get('correct_answer')
    points = data.get('points', 1)
    
    if not all([quiz_id, question_text, correct_answer]):
        return jsonify({'error': 'quiz_id, question_text, and correct_answer required'}), 400
    
    conn = get_db()
    cursor = conn.execute(
        'INSERT INTO questions (quiz_id, question_text, question_type, options, correct_answer, points) VALUES (?, ?, ?, ?, ?, ?)',
        (quiz_id, question_text, question_type, json.dumps(options), correct_answer, points)
    )
    conn.commit()
    question_id = cursor.lastrowid
    conn.close()
    
    return jsonify({
        'message': 'Question created successfully',
        'question_id': question_id
    }), 201

@app.route('/submissions', methods=['POST'])
def submit_quiz():
    data = request.json
    user_id = data.get('user_id')
    quiz_id = data.get('quiz_id')
    answers = data.get('answers')  # dict of question_id: answer
    
    if not all([user_id, quiz_id, answers]):
        return jsonify({'error': 'user_id, quiz_id, and answers required'}), 400
    
    conn = get_db()
    
    # Get all questions and calculate score
    questions = conn.execute(
        'SELECT id, correct_answer, points FROM questions WHERE quiz_id = ?',
        (quiz_id,)
    ).fetchall()
    
    total_points = 0
    earned_points = 0
    
    for question in questions:
        total_points += question['points']
        user_answer = answers.get(str(question['id']))
        if user_answer and user_answer == question['correct_answer']:
            earned_points += question['points']
    
    score = (earned_points / total_points * 100) if total_points > 0 else 0
    
    cursor = conn.execute(
        'INSERT INTO submissions (user_id, quiz_id, answers, score) VALUES (?, ?, ?, ?)',
        (user_id, quiz_id, json.dumps(answers), score)
    )
    conn.commit()
    submission_id = cursor.lastrowid
    conn.close()
    
    return jsonify({
        'message': 'Quiz submitted successfully',
        'submission_id': submission_id,
        'score': score,
        'earned_points': earned_points,
        'total_points': total_points
    }), 201

@app.route('/submissions/user/<int:user_id>/quiz/<int:quiz_id>', methods=['GET'])
def get_user_quiz_submissions(user_id, quiz_id):
    conn = get_db()
    submissions = conn.execute(
        'SELECT * FROM submissions WHERE user_id = ? AND quiz_id = ? ORDER BY submitted_at DESC',
        (user_id, quiz_id)
    ).fetchall()
    conn.close()
    
    return jsonify([{
        'id': sub['id'],
        'user_id': sub['user_id'],
        'quiz_id': sub['quiz_id'],
        'answers': json.loads(sub['answers']),
        'score': sub['score'],
        'submitted_at': sub['submitted_at']
    } for sub in submissions])

@app.route('/submissions/user/<int:user_id>', methods=['GET'])
def get_user_submissions(user_id):
    conn = get_db()
    submissions = conn.execute(
        'SELECT * FROM submissions WHERE user_id = ? ORDER BY submitted_at DESC',
        (user_id,)
    ).fetchall()
    conn.close()
    
    return jsonify([{
        'id': sub['id'],
        'user_id': sub['user_id'],
        'quiz_id': sub['quiz_id'],
        'score': sub['score'],
        'submitted_at': sub['submitted_at']
    } for sub in submissions])

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5005, debug=True)
