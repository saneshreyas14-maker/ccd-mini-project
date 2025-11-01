from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000"])

DATABASE_PATH = os.getenv('DATABASE_PATH', 'data/courses.db')

def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            instructor_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    
    # Seed data
    count = conn.execute('SELECT COUNT(*) as count FROM courses').fetchone()['count']
    if count == 0:
        sample_courses = [
            ('Introduction to Python', 'Learn Python programming from scratch', 1),
            ('Web Development Fundamentals', 'Master HTML, CSS, and JavaScript', 1),
            ('Data Structures and Algorithms', 'Essential CS concepts', 2),
            ('Machine Learning Basics', 'Introduction to ML and AI', 2),
        ]
        conn.executemany('INSERT INTO courses (title, description, instructor_id) VALUES (?, ?, ?)', sample_courses)
        conn.commit()
    
    conn.close()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'course-service'})

@app.route('/courses', methods=['GET'])
def get_courses():
    conn = get_db()
    courses = conn.execute('SELECT * FROM courses ORDER BY created_at DESC').fetchall()
    conn.close()
    
    return jsonify([{
        'id': course['id'],
        'title': course['title'],
        'description': course['description'],
        'instructor_id': course['instructor_id'],
        'created_at': course['created_at']
    } for course in courses])

@app.route('/courses/<int:course_id>', methods=['GET'])
def get_course(course_id):
    conn = get_db()
    course = conn.execute('SELECT * FROM courses WHERE id = ?', (course_id,)).fetchone()
    conn.close()
    
    if not course:
        return jsonify({'error': 'Course not found'}), 404
    
    return jsonify({
        'id': course['id'],
        'title': course['title'],
        'description': course['description'],
        'instructor_id': course['instructor_id'],
        'created_at': course['created_at']
    })

@app.route('/courses', methods=['POST'])
def create_course():
    data = request.json
    title = data.get('title')
    description = data.get('description')
    instructor_id = data.get('instructor_id')
    
    if not title or not instructor_id:
        return jsonify({'error': 'Title and instructor_id required'}), 400
    
    conn = get_db()
    cursor = conn.execute(
        'INSERT INTO courses (title, description, instructor_id) VALUES (?, ?, ?)',
        (title, description, instructor_id)
    )
    conn.commit()
    course_id = cursor.lastrowid
    conn.close()
    
    return jsonify({
        'message': 'Course created successfully',
        'course_id': course_id
    }), 201

@app.route('/courses/<int:course_id>', methods=['PUT'])
def update_course(course_id):
    data = request.json
    title = data.get('title')
    description = data.get('description')
    
    conn = get_db()
    conn.execute(
        'UPDATE courses SET title = ?, description = ? WHERE id = ?',
        (title, description, course_id)
    )
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Course updated successfully'})

@app.route('/courses/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    conn = get_db()
    conn.execute('DELETE FROM courses WHERE id = ?', (course_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Course deleted successfully'})

@app.route('/courses/instructor/<int:instructor_id>', methods=['GET'])
def get_instructor_courses(instructor_id):
    conn = get_db()
    courses = conn.execute('SELECT * FROM courses WHERE instructor_id = ?', (instructor_id,)).fetchall()
    conn.close()
    
    return jsonify([{
        'id': course['id'],
        'title': course['title'],
        'description': course['description'],
        'instructor_id': course['instructor_id'],
        'created_at': course['created_at']
    } for course in courses])

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5002, debug=True)
