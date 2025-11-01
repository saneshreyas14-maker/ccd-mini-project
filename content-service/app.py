from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000"])

DATABASE_PATH = os.getenv('DATABASE_PATH', 'data/content.db')

def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content_type TEXT NOT NULL,
            content_data TEXT,
            order_index INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    
    # Seed data
    count = conn.execute('SELECT COUNT(*) as count FROM lessons').fetchone()['count']
    if count == 0:
        sample_lessons = [
            (1, 'Getting Started with Python', 'video', 'https://example.com/python-intro.mp4', 1),
            (1, 'Python Variables and Data Types', 'text', 'Variables store data values. Python has various data types including integers, floats, strings, and booleans.', 2),
            (1, 'Control Flow in Python', 'video', 'https://example.com/python-control.mp4', 3),
            (2, 'HTML Basics', 'text', 'HTML is the standard markup language for creating web pages.', 1),
            (2, 'CSS Styling', 'video', 'https://example.com/css-basics.mp4', 2),
            (3, 'Arrays and Lists', 'text', 'Understanding linear data structures.', 1),
            (4, 'Introduction to Machine Learning', 'video', 'https://example.com/ml-intro.mp4', 1),
        ]
        conn.executemany('INSERT INTO lessons (course_id, title, content_type, content_data, order_index) VALUES (?, ?, ?, ?, ?)', sample_lessons)
        conn.commit()
    
    conn.close()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'content-service'})

@app.route('/lessons/course/<int:course_id>', methods=['GET'])
def get_course_lessons(course_id):
    conn = get_db()
    lessons = conn.execute(
        'SELECT * FROM lessons WHERE course_id = ? ORDER BY order_index',
        (course_id,)
    ).fetchall()
    conn.close()
    
    return jsonify([{
        'id': lesson['id'],
        'course_id': lesson['course_id'],
        'title': lesson['title'],
        'content_type': lesson['content_type'],
        'content_data': lesson['content_data'],
        'order_index': lesson['order_index'],
        'created_at': lesson['created_at']
    } for lesson in lessons])

@app.route('/lessons/<int:lesson_id>', methods=['GET'])
def get_lesson(lesson_id):
    conn = get_db()
    lesson = conn.execute('SELECT * FROM lessons WHERE id = ?', (lesson_id,)).fetchone()
    conn.close()
    
    if not lesson:
        return jsonify({'error': 'Lesson not found'}), 404
    
    return jsonify({
        'id': lesson['id'],
        'course_id': lesson['course_id'],
        'title': lesson['title'],
        'content_type': lesson['content_type'],
        'content_data': lesson['content_data'],
        'order_index': lesson['order_index'],
        'created_at': lesson['created_at']
    })

@app.route('/lessons', methods=['POST'])
def create_lesson():
    data = request.json
    course_id = data.get('course_id')
    title = data.get('title')
    content_type = data.get('content_type')
    content_data = data.get('content_data')
    order_index = data.get('order_index', 0)
    
    if not all([course_id, title, content_type]):
        return jsonify({'error': 'course_id, title, and content_type required'}), 400
    
    conn = get_db()
    cursor = conn.execute(
        'INSERT INTO lessons (course_id, title, content_type, content_data, order_index) VALUES (?, ?, ?, ?, ?)',
        (course_id, title, content_type, content_data, order_index)
    )
    conn.commit()
    lesson_id = cursor.lastrowid
    conn.close()
    
    return jsonify({
        'message': 'Lesson created successfully',
        'lesson_id': lesson_id
    }), 201

@app.route('/lessons/<int:lesson_id>', methods=['PUT'])
def update_lesson(lesson_id):
    data = request.json
    title = data.get('title')
    content_type = data.get('content_type')
    content_data = data.get('content_data')
    order_index = data.get('order_index')
    
    conn = get_db()
    conn.execute(
        'UPDATE lessons SET title = ?, content_type = ?, content_data = ?, order_index = ? WHERE id = ?',
        (title, content_type, content_data, order_index, lesson_id)
    )
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Lesson updated successfully'})

@app.route('/lessons/<int:lesson_id>', methods=['DELETE'])
def delete_lesson(lesson_id):
    conn = get_db()
    conn.execute('DELETE FROM lessons WHERE id = ?', (lesson_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Lesson deleted successfully'})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5003, debug=True)
