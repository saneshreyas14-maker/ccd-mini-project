from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000"])

DATABASE_PATH = os.getenv('DATABASE_PATH', 'data/enrollment.db')

def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = get_db()
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, course_id)
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            lesson_id INTEGER NOT NULL,
            completed BOOLEAN DEFAULT 0,
            completed_at TIMESTAMP,
            UNIQUE(user_id, lesson_id)
        )
    ''')
    
    conn.commit()
    conn.close()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'enrollment-service'})

@app.route('/enrollments', methods=['POST'])
def enroll():
    data = request.json
    user_id = data.get('user_id')
    course_id = data.get('course_id')
    
    if not user_id or not course_id:
        return jsonify({'error': 'user_id and course_id required'}), 400
    
    conn = get_db()
    try:
        cursor = conn.execute(
            'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
            (user_id, course_id)
        )
        conn.commit()
        enrollment_id = cursor.lastrowid
        conn.close()
        
        return jsonify({
            'message': 'Enrollment successful',
            'enrollment_id': enrollment_id
        }), 201
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error': 'Already enrolled'}), 400

@app.route('/enrollments/user/<int:user_id>', methods=['GET'])
def get_user_enrollments(user_id):
    conn = get_db()
    enrollments = conn.execute(
        'SELECT * FROM enrollments WHERE user_id = ? ORDER BY enrolled_at DESC',
        (user_id,)
    ).fetchall()
    conn.close()
    
    return jsonify([{
        'id': enrollment['id'],
        'user_id': enrollment['user_id'],
        'course_id': enrollment['course_id'],
        'enrolled_at': enrollment['enrolled_at']
    } for enrollment in enrollments])

@app.route('/enrollments/course/<int:course_id>', methods=['GET'])
def get_course_enrollments(course_id):
    conn = get_db()
    enrollments = conn.execute(
        'SELECT * FROM enrollments WHERE course_id = ?',
        (course_id,)
    ).fetchall()
    conn.close()
    
    return jsonify([{
        'id': enrollment['id'],
        'user_id': enrollment['user_id'],
        'course_id': enrollment['course_id'],
        'enrolled_at': enrollment['enrolled_at']
    } for enrollment in enrollments])

@app.route('/progress', methods=['POST'])
def mark_progress():
    data = request.json
    user_id = data.get('user_id')
    lesson_id = data.get('lesson_id')
    completed = data.get('completed', True)
    
    if not user_id or not lesson_id:
        return jsonify({'error': 'user_id and lesson_id required'}), 400
    
    conn = get_db()
    try:
        conn.execute(
            'INSERT OR REPLACE INTO progress (user_id, lesson_id, completed, completed_at) VALUES (?, ?, ?, CURRENT_TIMESTAMP)',
            (user_id, lesson_id, completed)
        )
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Progress updated successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'error': str(e)}), 500

@app.route('/progress/user/<int:user_id>/course/<int:course_id>', methods=['GET'])
def get_course_progress(user_id, course_id):
    conn = get_db()
    progress = conn.execute(
        '''SELECT p.* FROM progress p 
           INNER JOIN lessons l ON p.lesson_id = l.id 
           WHERE p.user_id = ? AND l.course_id = ?''',
        (user_id, course_id)
    ).fetchall()
    conn.close()
    
    return jsonify([{
        'id': p['id'],
        'user_id': p['user_id'],
        'lesson_id': p['lesson_id'],
        'completed': bool(p['completed']),
        'completed_at': p['completed_at']
    } for p in progress])

@app.route('/progress/user/<int:user_id>/lesson/<int:lesson_id>', methods=['GET'])
def get_lesson_progress(user_id, lesson_id):
    conn = get_db()
    progress = conn.execute(
        'SELECT * FROM progress WHERE user_id = ? AND lesson_id = ?',
        (user_id, lesson_id)
    ).fetchone()
    conn.close()
    
    if not progress:
        return jsonify({'completed': False})
    
    return jsonify({
        'id': progress['id'],
        'user_id': progress['user_id'],
        'lesson_id': progress['lesson_id'],
        'completed': bool(progress['completed']),
        'completed_at': progress['completed_at']
    })

@app.route('/enrollments/<int:enrollment_id>', methods=['DELETE'])
def unenroll(enrollment_id):
    conn = get_db()
    conn.execute('DELETE FROM enrollments WHERE id = ?', (enrollment_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Unenrolled successfully'})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5004, debug=True)
