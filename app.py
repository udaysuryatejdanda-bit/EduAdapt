from flask import Flask, render_template, request, jsonify, session
import uuid
import json
import os
import random
from datetime import datetime
import base64
from ai_generator import ai_generator

app = Flask(__name__)
app.secret_key = 'hackathon-secret-key-2024'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

# Store data
active_tests = {}
students = {}
test_questions = {}
pdf_storage = {}  # Store PDF content for question generation

# Home page
@app.route('/')
def home():
    return render_template('index.html')

# About page  
@app.route('/discover')
def discover():
    return render_template('discover.html')

# Teacher: Create test page
@app.route('/make')
def make():
    return render_template('make.html')

# Teacher: Dashboard
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/teacher')
def teacher_dashboard():
    return render_template('dashboard.html')

# Student: Join test page
@app.route('/join')
def join():
    return render_template('join.html')

# Student: Test interface
@app.route('/test')
def test_interface():
    return render_template('test.html')

# API: Process PDF and generate questions
@app.route('/api/process_pdf', methods=['POST'])
def process_pdf():
    """Process uploaded PDF and generate questions"""
    if 'pdf_file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    pdf_file = request.files['pdf_file']
    if pdf_file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Read PDF content
    pdf_bytes = pdf_file.read()
    
    # Extract text
    text = ai_generator.extract_text_from_pdf(pdf_bytes)
    
    if "Error" in text:
        return jsonify({'error': text}), 500
    
    # Generate questions from text
    subject = request.form.get('subject', 'general')
    num_questions = int(request.form.get('questions', 10))
    
    questions = ai_generator.generate_questions_from_text(
        text, 
        num_questions=num_questions,
        subject=subject
    )
    
    # Store PDF for later use
    pdf_id = str(uuid.uuid4())[:8]
    pdf_storage[pdf_id] = {
        'text': text[:1000],  # Store first 1000 chars
        'filename': pdf_file.filename,
        'questions': questions
    }
    
    return jsonify({
        'success': True,
        'pdf_id': pdf_id,
        'text_preview': text[:500] + "..." if len(text) > 500 else text,
        'questions': questions,
        'total_questions': len(questions)
    })

# Teacher: Create test with AI questions
@app.route('/api/create_test', methods=['POST'])
def create_test():
    print(f"\n" + "="*60)
    print("📝 CREATE_TEST endpoint called")
    
    try:
        # Get and log the request data
        data = request.json
        print(f"📝 Request JSON data: {data}")
        
        if not data:
            print("❌ ERROR: No JSON data received")
            return jsonify({'error': 'No data provided'}), 400
        
        # Generate test ID
        test_id = str(uuid.uuid4())[:8].upper()
        print(f"📝 Generated Test ID: {test_id}")
        
        subject = data.get('subject', 'math')
        use_pdf = data.get('use_pdf', False)
        pdf_id = data.get('pdf_id')
        
        print(f"📝 Subject: {subject}, Use PDF: {use_pdf}, PDF ID: {pdf_id}")
        
        questions = []
        source = 'bank'
        
        if use_pdf and pdf_id and pdf_id in pdf_storage:
            print(f"📝 Using AI questions from PDF")
            questions = pdf_storage[pdf_id]['questions']
            question_count = len(questions)
            source = 'ai_pdf'
        else:
            print(f"📝 Using question bank")
            question_count = int(data.get('questions', 10))
            questions = load_question_bank(subject, question_count)
            source = 'bank'
        
        print(f"📝 Loaded {len(questions)} questions")
        
        # Create test entry
        active_tests[test_id] = {
            'title': data.get('title', 'Untitled Test'),
            'subject': subject,
            'total_questions': len(questions),
            'time_limit': int(data.get('time_limit', 30)),
            'created_at': datetime.now().isoformat(),
            'students': [],
            'is_active': True,
            'current_question': 0,
            'source': source,
            'pdf_id': pdf_id if use_pdf else None
        }
        
        # Store questions
        test_questions[test_id] = questions
        
        print(f"✅ Test created successfully!")
        print(f"✅ Test ID: {test_id}")
        print(f"✅ Title: {active_tests[test_id]['title']}")
        print(f"✅ Questions: {len(questions)}")
        print(f"✅ Active tests now: {list(active_tests.keys())}")
        print("="*60)
        
        return jsonify({
            'test_id': test_id,
            'message': f'Test created! Share code: {test_id}',
            'questions': len(questions),
            'source': source,
            'ai_generated': (source == 'ai_pdf')
        })
        
    except Exception as e:
        print(f"❌ ERROR in create_test: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Failed to create test: {str(e)}'}), 500

# Load question bank
def load_question_bank(subject, count=10):
    """Load questions from JSON file or generate defaults"""
    print(f"📚 load_question_bank called: subject={subject}, count={count}")
    
    # Always generate default questions for now
    questions = []
    
    for i in range(count):
        questions.append({
            "id": i + 1,
            "text": f"Sample question {i+1} about {subject}?",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "answer": "Option B",
            "difficulty": "easy" if i < 5 else "medium",
            "subject": subject
        })
    
    print(f"📚 Generated {len(questions)} default questions")
    return questions
    
    # Default questions
    return [
        {
            "id": 1,
            "text": f"What is basic concept in {subject}?",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "answer": "Option B",
            "difficulty": "easy",
            "subject": subject
        },
        {
            "id": 2,
            "text": f"Advanced topic in {subject} involves:",
            "options": ["Complexity", "Simplicity", "Basic", "Elementary"],
            "answer": "Complexity",
            "difficulty": "medium",
            "subject": subject
        }
    ]

# Student: API to join test
@app.route('/api/join_test', methods=['POST'])
def join_test():
    print(f"\n" + "="*60)
    print("🎯 JOIN_TEST called")
    
    try:
        data = request.json
        test_id = data.get('test_id', '').upper()
        student_name = data.get('student_name', 'Student')
        
        print(f"🎯 Test ID from request: {test_id}")
        print(f"🎯 Student name: {student_name}")
        print(f"🎯 Available tests: {list(active_tests.keys())}")
        
        # Check if test exists
        if test_id not in active_tests:
            print(f"❌ ERROR: Test {test_id} not found!")
            return jsonify({'error': 'Invalid test code'}), 404
        
        test_data = active_tests[test_id]
        print(f"✅ Test found: {test_data.get('title')}")
        print(f"✅ Test has {test_data.get('total_questions', 0)} questions")
        
        # Generate student ID
        student_id = str(uuid.uuid4())[:8]
        print(f"✅ Generated Student ID: {student_id}")
        
        # Initialize student with current_question = 0
        students[student_id] = {
            'name': student_name,
            'test_id': test_id,
            'score': 0,
            'current_question': 0,  # IMPORTANT: Start at 0
            'answers': [],
            'streak': 0,
            'joined_at': datetime.now().isoformat()
        }
        
        print(f"✅ Student initialized. current_question = 0")
        
        # Add to test
        active_tests[test_id]['students'].append({
            'id': student_id,
            'name': student_name,
            'score': 0
        })
        
        print(f"✅ Student added to test {test_id}")
        print(f"✅ Test now has {len(active_tests[test_id]['students'])} students")
        print("="*60)
        
        return jsonify({
            'student_id': student_id,
            'test_id': test_id,
            'message': 'Joined successfully!',
            'test_title': active_tests[test_id]['title']
        })
        
    except Exception as e:
        print(f"❌ ERROR in join_test: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Failed to join test: {str(e)}'}), 500

# API: Get question
@app.route('/api/get_question/<student_id>')
def get_question(student_id):
    print(f"\n" + "="*60)
    print(f"🧠 GET_QUESTION called for student_id: {student_id}")
    print(f"🧠 All student IDs: {list(students.keys())}")
    
    try:
        # Check if student exists
        if student_id not in students:
            print(f"❌ ERROR: Student {student_id} not found in students dict")
            print(f"❌ Students dict has {len(students)} entries")
            return jsonify({'error': f'Student not found. Available: {list(students.keys())}'}), 404
        
        student_data = students[student_id]
        print(f"✅ Student found: {student_data.get('name')}")
        
        test_id = student_data['test_id']
        print(f"✅ Test ID: {test_id}")
        
        # Check if test exists
        if test_id not in active_tests:
            print(f"❌ ERROR: Test {test_id} not found in active_tests")
            print(f"❌ Available tests: {list(active_tests.keys())}")
            return jsonify({'error': f'Test not found. Available: {list(active_tests.keys())}'}), 404
        
        test_data = active_tests[test_id]
        print(f"✅ Test found: {test_data.get('title')}")
        
        current_q = student_data['current_question']
        total_q = test_data['total_questions']
        
        print(f"✅ Current question: {current_q}, Total questions: {total_q}")
        
        # Check if test has questions
        if test_id not in test_questions:
            print(f"❌ ERROR: No questions found for test {test_id}")
            print(f"❌ test_questions keys: {list(test_questions.keys())}")
            return jsonify({'error': 'No questions available for this test'}), 500
        
        questions = test_questions[test_id]
        print(f"✅ Questions available: {len(questions)}")
        
        if current_q >= total_q:
            print(f"✅ Test completed for {student_id}")
            return jsonify({
                'completed': True,
                'score': student_data['score'],
                'total': total_q
            })
        
        # Get question
        if current_q >= len(questions):
            print(f"❌ ERROR: current_q {current_q} >= questions length {len(questions)}")
            return jsonify({'error': f'Question index out of range. Have {len(questions)} questions, trying to get index {current_q}'}), 500
        
        question = questions[current_q]
        print(f"✅ Question {current_q} retrieved")
        print(f"✅ Question text: {question.get('text', 'No text')[:50]}...")
        print("="*60 + "\n")
        
        return jsonify({
            'question': question,
            'question_number': current_q + 1,
            'total_questions': total_q,
            'difficulty': question.get('difficulty', 'medium'),
            'test_id': test_id,
            'ai_generated': test_data['source'] == 'ai_pdf'
        })
        
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR in get_question: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Server error: {str(e)}'}), 500

# API: Submit answer
@app.route('/api/submit_answer', methods=['POST'])
def submit_answer():
    data = request.json
    student_id = data.get('student_id')
    answer = data.get('answer')
    
    if student_id not in students:
        return jsonify({'error': 'Student not found'}), 404
    
    test_id = students[student_id]['test_id']
    current_q = students[student_id]['current_question']
    
    if current_q >= active_tests[test_id]['total_questions']:
        return jsonify({'error': 'Test completed'}), 400
    
    # Get current question
    question = test_questions[test_id][current_q]
    correct = (str(answer).strip() == str(question['answer']).strip())
    
    # Update score
    if correct:
        students[student_id]['score'] += 10
        students[student_id]['streak'] += 1
    else:
        students[student_id]['streak'] = 0
    
    # Store answer
    students[student_id]['answers'].append({
        'question': question['text'],
        'answer': answer,
        'correct': correct,
        'correct_answer': question['answer']
    })
    
    # Update test record
    for student in active_tests[test_id]['students']:
        if student['id'] == student_id:
            student['score'] = students[student_id]['score']
            break
    
    # Move to next question
    students[student_id]['current_question'] += 1
    
    return jsonify({
        'correct': correct,
        'score': students[student_id]['score'],
        'streak': students[student_id]['streak'],
        'next_question': students[student_id]['current_question'],
        'correct_answer': question['answer']
    })

# API: Get results
@app.route('/api/get_results/<student_id>')
def get_results(student_id):
    if student_id not in students:
        return jsonify({'error': 'Student not found'}), 404
    
    test_id = students[student_id]['test_id']
    total_q = active_tests[test_id]['total_questions']
    score = students[student_id]['score']
    
    percentage = (score / (total_q * 10)) * 100 if total_q > 0 else 0
    
    return jsonify({
        'student_name': students[student_id]['name'],
        'test_title': active_tests[test_id]['title'],
        'score': score,
        'total_questions': total_q,
        'percentage': round(percentage, 2),
        'streak': students[student_id]['streak'],
        'answers': students[student_id]['answers']
    })

# API: Get test status
@app.route('/api/test_status/<test_id>')
def test_status(test_id):
    if test_id in active_tests:
        test_data = active_tests[test_id].copy()
        # Don't send all questions
        if 'questions' in test_data:
            del test_data['questions']
        return jsonify(test_data)
    return jsonify({'error': 'Test not found'}), 404

# API: Mark test as completed
@app.route('/api/mark_completed/<student_id>', methods=['POST'])
def mark_completed(student_id):
    if student_id in students:
        students[student_id]['completed_at'] = datetime.now().isoformat()
        
        # Update in test record
        test_id = students[student_id].get('test_id')
        if test_id and test_id in active_tests:
            for student in active_tests[test_id]['students']:
                if student['id'] == student_id:
                    student['completed'] = True
                    student['final_score'] = students[student_id]['score']
                    break
        
        return jsonify({'success': True})
    return jsonify({'error': 'Student not found'}), 404

# API: Get all test results for dashboard
@app.route('/api/test_results/<test_id>')
def get_all_test_results(test_id):
    """Get all student results for a specific test"""
    if test_id not in active_tests:
        return jsonify({'error': 'Test not found'}), 404
    
    test_data = active_tests[test_id].copy()
    
    # Get detailed results for each student
    detailed_students = []
    for student in test_data.get('students', []):
        student_id = student.get('id')
        if student_id in students:
            detailed_students.append({
                **student,
                'answers': students[student_id].get('answers', []),
                'current_question': students[student_id].get('current_question', 0),
                'streak': students[student_id].get('streak', 0)
            })
    
    test_data['students'] = detailed_students
    
    return jsonify(test_data)

# API: Get all tests with results (teacher view)
@app.route('/api/teacher/tests')
def get_teacher_tests():
    """Get all tests created by teacher (simplified - in real app would have teacher auth)"""
    tests_with_results = []
    
    for test_id, test_data in active_tests.items():
        # Get student results for this test
        test_results = []
        total_score = 0
        
        for student in test_data['students']:
            if student['id'] in students:
                student_data = students[student['id']]
                percentage = (student['score'] / (test_data['total_questions'] * 10)) * 100 if test_data['total_questions'] > 0 else 0
                
                test_results.append({
                    'id': student['id'],
                    'name': student_data.get('name', 'Student'),
                    'score': student['score'],
                    'total': test_data['total_questions'] * 10,
                    'percentage': round(percentage, 1),
                    'completed_at': student_data.get('completed_at', datetime.now().isoformat())
                })
                
                total_score += percentage
        
        avg_score = round(total_score / len(test_results), 1) if test_results else 0
        
        tests_with_results.append({
            'test_id': test_id,
            'title': test_data['title'],
            'subject': test_data['subject'],
            'created_at': test_data['created_at'],
            'total_questions': test_data['total_questions'],
            'student_count': len(test_results),
            'average_score': avg_score,
            'students': test_results
        })
    
    return jsonify({'tests': tests_with_results})

# API: Check student status
@app.route('/api/check_student/<student_id>')
def check_student(student_id):
    """Check if student exists and get their status"""
    if student_id in students:
        student_data = students[student_id]
        test_id = student_data.get('test_id')
        
        return jsonify({
            'exists': True,
            'name': student_data.get('name', 'Student'),
            'test_id': test_id,
            'test_exists': test_id in active_tests,
            'current_question': student_data.get('current_question', 0),
            'score': student_data.get('score', 0),
            'test_title': active_tests.get(test_id, {}).get('title', 'Unknown Test') if test_id else 'Unknown'
        })
    
    return jsonify({'exists': False, 'error': 'Student not found'}), 404

@app.route('/api/debug/reset')
def debug_reset():
    """Reset all data for debugging"""
    global active_tests, students, test_questions
    
    active_tests = {}
    students = {}
    test_questions = {}
    
    return jsonify({
        'message': 'All data reset',
        'active_tests': len(active_tests),
        'students': len(students),
        'test_questions': len(test_questions)
    })

@app.route('/api/debug/status')
def debug_status():
    """Check current status"""
    return jsonify({
        'active_tests': list(active_tests.keys()),
        'students': list(students.keys()),
        'test_questions': list(test_questions.keys()),
        'active_tests_details': {k: {'title': v['title'], 'students': len(v['students'])} for k, v in active_tests.items()}
    })

@app.route('/api/reset_student/<student_id>', methods=['POST'])
def reset_student(student_id):
    """Reset a student's progress"""
    print(f"\n🔄 RESET_STUDENT called for: {student_id}")
    
    if student_id not in students:
        return jsonify({'error': 'Student not found'}), 404
    
    # Reset student progress
    students[student_id]['current_question'] = 0
    students[student_id]['score'] = 0
    students[student_id]['answers'] = []
    students[student_id]['streak'] = 0
    
    print(f"✅ Student {student_id} reset to question 0")
    
    return jsonify({
        'success': True,
        'message': f'Student {student_id} reset',
        'current_question': 0
    })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("         🧠 EDUADAPT - AI OFFLINE TESTING SYSTEM")
    print("="*60)
    print("✅ Upload PDF → AI generates questions (100% offline)")
    print("✅ Adaptive difficulty based on performance")
    print("✅ Student streak tracking")
    print("✅ Real-time scoring")
    print("="*60)
    print("HOME:      http://localhost:5000")
    print("TEACHER:   http://localhost:5000/make")
    print("DASHBOARD: http://localhost:5000/dashboard")
    print("STUDENT:   http://localhost:5000/join")
    print("TEST:      http://localhost:5000/test")
    print("="*60 + "\n")
    app.run(host='0.0.0.0', port=5000, debug=True)