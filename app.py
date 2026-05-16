# app.py
"""
LunaCare - Women's Health Platform
Main Flask application file
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from functools import wraps
import json
from datetime import datetime, timedelta
import random

app = Flask(__name__)
app.secret_key = 'lunacare-secret-key-2024'

# ============================================
# MOCK DATA
# ============================================

# Mock user database
users_db = {}

# Health categories for Explore section
HEALTH_CATEGORIES = {
    'periods': {
        'title': 'Periods',
        'icon': '🌙',
        'description': 'Understanding your menstrual cycle, managing symptoms, and tracking patterns.',
        'videos': [
            {'id': 1, 'title': 'Understanding Your Menstrual Cycle', 'duration': '8:45', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/WOi2Bwvp6hw/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=WOi2Bwvp6hw)'},
            {'id': 2, 'title': 'Managing Period Pain Naturally', 'duration': '12:30', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/L2sV-5PPqWM/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=L2sV-5PPqWM)'},
            {'id': 3, 'title': 'Period Products Explained', 'duration': '10:15', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/StGl1fYmPCo/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=StGl1fYmPCo)'},
        ]
    },
    'hormones': {
        'title': 'Hormones',
        'icon': '⚡',
        'description': 'Learn about hormonal balance, imbalances, and how hormones affect your body.',
        'videos': [
            {'id': 1, 'title': 'Hormones 101: What You Need to Know', 'duration': '15:20', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/ELhKhMwjZqg/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=ELhKhMwjZqg)'},
            {'id': 2, 'title': 'Signs of Hormonal Imbalance', 'duration': '11:45', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/Dgb5iYocHgE/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=Dgb5iYocHgE)'},
            {'id': 3, 'title': 'Natural Ways to Balance Hormones', 'duration': '14:00', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/KJYyfH5y4lI/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=KJYyfH5y4lI)'},
        ]
    },
    'fertility': {
        'title': 'Fertility',
        'icon': '🌸',
        'description': 'Fertility awareness, conception tips, and reproductive health information.',
        'videos': [
            {'id': 1, 'title': 'Understanding Fertility Windows', 'duration': '9:30', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/TseSXvnUspE/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=TseSXvnUspE)'},
            {'id': 2, 'title': 'Fertility Diet Tips', 'duration': '13:15', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/2N1A1k4LSrI/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=2N1A1k4LSrI)'},
            {'id': 3, 'title': 'When to See a Fertility Specialist', 'duration': '8:45', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/L0jLjb3eMRw/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=L0jLjb3eMRw)'},
        ]
    },
    'reproductive-health': {
        'title': 'Reproductive Health',
        'icon': '💗',
        'description': 'Comprehensive guide to reproductive system health and wellness.',
        'videos': [
            {'id': 1, 'title': 'Reproductive System Overview', 'duration': '16:00', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/REHLrJVGbNw/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=REHLrJVGbNw)'},
            {'id': 2, 'title': 'Common Reproductive Health Issues', 'duration': '12:30', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/bEi8O1JCvj0/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=bEi8O1JCvj0)'},
            {'id': 3, 'title': 'Preventive Care Guidelines', 'duration': '10:45', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/rq1w4GQZE-Y/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=rq1w4GQZE-Y)'},
        ]
    },
    'pregnancy': {
        'title': 'Pregnancy',
        'icon': '🤰',
        'description': 'Pregnancy journey guidance, trimester information, and prenatal care.',
        'videos': [
            {'id': 1, 'title': 'First Trimester Guide', 'duration': '18:30', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/8mB1d4VBKAA/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=8mB1d4VBKAA)'},
            {'id': 2, 'title': 'Prenatal Nutrition Essentials', 'duration': '14:20', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/l0gXZ7u0xQk/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=l0gXZ7u0xQk)'},
            {'id': 3, 'title': 'Preparing for Labor', 'duration': '20:15', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/kkwf4K3CSGY/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=kkwf4K3CSGY)'},
        ]
    },
    'postpartum': {
        'title': 'Postpartum',
        'icon': '👶',
        'description': 'Recovery after birth, mental health support, and new mother wellness.',
        'videos': [
            {'id': 1, 'title': 'Postpartum Recovery Timeline', 'duration': '11:00', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/6NmUH_soKqQ/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=6NmUH_soKqQ)'},
            {'id': 2, 'title': 'Managing Postpartum Emotions', 'duration': '15:45', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/j-5lPJkWxtg/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=j-5lPJkWxtg)'},
            {'id': 3, 'title': 'Breastfeeding Basics', 'duration': '13:30', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/Y7rm0KXWBNE/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=Y7rm0KXWBNE)'},
        ]
    },
    'menopause': {
        'title': 'Menopause',
        'icon': '🦋',
        'description': 'Navigating perimenopause and menopause with confidence and care.',
        'videos': [
            {'id': 1, 'title': 'Understanding Menopause Stages', 'duration': '14:30', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/1rHvqXZ4ljQ/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=1rHvqXZ4ljQ)'},
            {'id': 2, 'title': 'Managing Hot Flashes', 'duration': '9:45', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/nXkMUWxuL18/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=nXkMUWxuL18)'},
            {'id': 3, 'title': 'HRT: Pros and Cons', 'duration': '16:00', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/JhXhKb-ejhU/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=JhXhKb-ejhU)'},
        ]
    },
    'cancers': {
        'title': 'Cancers Affecting Women',
        'icon': '🎗️',
        'description': 'Awareness, prevention, and early detection of cancers common in women.',
        'videos': [
            {'id': 1, 'title': 'Breast Cancer Awareness', 'duration': '12:00', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/iYhCn0jf46U/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=iYhCn0jf46U)'},
            {'id': 2, 'title': 'Cervical Cancer Prevention', 'duration': '10:30', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/Sd7Jlhz0qCc/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=Sd7Jlhz0qCc)'},
            {'id': 3, 'title': 'Ovarian Cancer Signs', 'duration': '11:15', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/HXhHWXe9_Bw/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=HXhHWXe9_Bw)'},
        ]
    },
    'mental-health': {
        'title': 'Mental & Emotional Health',
        'icon': '🧠',
        'description': 'Mental wellness, stress management, and emotional well-being.',
        'videos': [
            {'id': 1, 'title': 'Women and Anxiety', 'duration': '13:45', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/WWloIAQpMcQ/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=WWloIAQpMcQ)'},
            {'id': 2, 'title': 'Self-Care Practices', 'duration': '8:30', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/w0iVTQS8ftg/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=w0iVTQS8ftg)'},
            {'id': 3, 'title': 'Hormones and Mood', 'duration': '15:00', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/LnDVYoF7c54/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=LnDVYoF7c54)'},
        ]
    },
    'common-issues': {
        'title': 'Common Health Issues',
        'icon': '🩺',
        'description': 'Anaemia, thyroid disorders, bone density, and other common conditions.',
        'videos': [
            {'id': 1, 'title': 'Understanding Anaemia', 'duration': '10:00', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/0PH1Qk3hvUM/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=0PH1Qk3hvUM)'},
            {'id': 2, 'title': 'Thyroid Health for Women', 'duration': '14:15', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/uyPv2nlDhXk/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=uyPv2nlDhXk)'},
            {'id': 3, 'title': 'Building Strong Bones', 'duration': '11:30', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/qn19BQkSbEE/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=qn19BQkSbEE)'},
        ]
    },
    'birth-control': {
        'title': 'Birth Control',
        'icon': '💊',
        'description': 'Contraception options, effectiveness, and choosing the right method.',
        'videos': [
            {'id': 1, 'title': 'Birth Control Options Explained', 'duration': '17:30', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/BRqgCwNaHXo/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=BRqgCwNaHXo)'},
            {'id': 2, 'title': 'IUD: What to Expect', 'duration': '12:45', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/WGGK_e7Rui4/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=WGGK_e7Rui4)'},
            {'id': 3, 'title': 'Natural Family Planning', 'duration': '10:00', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/AYFL8u0QQCA/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=AYFL8u0QQCA)'},
        ]
    },
    'skin-hair': {
        'title': 'Skin & Hair Care',
        'icon': '✨',
        'description': 'Hormonal effects on skin and hair, care routines, and treatments.',
        'videos': [
            {'id': 1, 'title': 'Hormonal Acne Solutions', 'duration': '11:00', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/7v0pWpxb8FI/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=7v0pWpxb8FI)'},
            {'id': 2, 'title': 'Hair Loss in Women', 'duration': '13:30', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/KU0lzZb-F2Y/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=KU0lzZb-F2Y)'},
            {'id': 3, 'title': 'Skincare Through Life Stages', 'duration': '15:45', 'thumbnail': '[img.youtube.com](https://img.youtube.com/vi/OrElyY7MFVs/maxresdefault.jpg)', 'youtube_url': '[youtube.com](https://www.youtube.com/watch?v=OrElyY7MFVs)'},
        ]
    }
}

# Mock doctors database
DOCTORS = [
    {'id': 1, 'name': 'Dr. Sarah Johnson', 'specialization': 'Gynecologist', 'rating': 4.9, 'experience': '15 years', 'location': '123 Medical Center Dr, New York, NY', 'lat': 40.7128, 'lng': -74.0060, 'available': True, 'image': '[randomuser.me](https://randomuser.me/api/portraits/women/1.jpg)', 'consultation_fee': 150},
    {'id': 2, 'name': 'Dr. Emily Chen', 'specialization': 'Fertility Specialist', 'rating': 4.8, 'experience': '12 years', 'location': '456 Women\'s Health Blvd, New York, NY', 'lat': 40.7580, 'lng': -73.9855, 'available': True, 'image': '[randomuser.me](https://randomuser.me/api/portraits/women/2.jpg)', 'consultation_fee': 200},
    {'id': 3, 'name': 'Dr. Maria Rodriguez', 'specialization': 'Obstetrician', 'rating': 4.7, 'experience': '18 years', 'location': '789 Care Lane, Brooklyn, NY', 'lat': 40.6782, 'lng': -73.9442, 'available': False, 'image': '[randomuser.me](https://randomuser.me/api/portraits/women/3.jpg)', 'consultation_fee': 175},
    {'id': 4, 'name': 'Dr. Amanda White', 'specialization': 'Reproductive Endocrinologist', 'rating': 4.9, 'experience': '20 years', 'location': '321 Wellness Ave, Manhattan, NY', 'lat': 40.7831, 'lng': -73.9712, 'available': True, 'image': '[randomuser.me](https://randomuser.me/api/portraits/women/4.jpg)', 'consultation_fee': 225},
    {'id': 5, 'name': 'Dr. Lisa Thompson', 'specialization': 'Gynecologist', 'rating': 4.6, 'experience': '10 years', 'location': '555 Health Street, Queens, NY', 'lat': 40.7282, 'lng': -73.7949, 'available': True, 'image': '[randomuser.me](https://randomuser.me/api/portraits/women/5.jpg)', 'consultation_fee': 125},
    {'id': 6, 'name': 'Dr. Rachel Kim', 'specialization': 'Maternal-Fetal Medicine', 'rating': 4.8, 'experience': '14 years', 'location': '888 Prenatal Plaza, Bronx, NY', 'lat': 40.8448, 'lng': -73.8648, 'available': True, 'image': '[randomuser.me](https://randomuser.me/api/portraits/women/6.jpg)', 'consultation_fee': 250},
]

# Symptom checker logic
SYMPTOM_QUESTIONS = {
    'initial': {
        'question': 'What symptoms are you experiencing?',
        'type': 'text'
    },
    'duration': {
        'question': 'How long have you been experiencing these symptoms?',
        'options': ['Less than 24 hours', '1-3 days', '4-7 days', 'More than a week', 'More than a month']
    },
    'intensity': {
        'question': 'How would you rate the intensity of your symptoms?',
        'options': ['Mild - barely noticeable', 'Moderate - uncomfortable but manageable', 'Severe - significantly affecting daily activities', 'Very severe - unable to function normally']
    },
    'additional': {
        'question': 'Are you experiencing any of these additional symptoms?',
        'options': ['Fever', 'Nausea', 'Fatigue', 'Headache', 'Dizziness', 'None of these']
    },
    'cycle': {
        'question': 'Where are you in your menstrual cycle?',
        'options': ['Currently menstruating', 'About to start (1-3 days)', 'Mid-cycle', 'Just finished', 'Irregular/Not sure', 'Not applicable']
    }
}

# ============================================
# HELPER FUNCTIONS
# ============================================

def login_required(f):
    """Decorator to require login for certain routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def calculate_triage_score(symptoms_data):
    """Calculate a triage score based on symptom data"""
    score = 3  # Base score
    
    # Adjust based on duration
    duration = symptoms_data.get('duration', '')
    if 'More than a month' in duration:
        score += 2
    elif 'More than a week' in duration:
        score += 1.5
    elif '4-7 days' in duration:
        score += 1
    
    # Adjust based on intensity
    intensity = symptoms_data.get('intensity', '')
    if 'Very severe' in intensity:
        score += 3
    elif 'Severe' in intensity:
        score += 2
    elif 'Moderate' in intensity:
        score += 1
    
    # Adjust based on additional symptoms
    additional = symptoms_data.get('additional', [])
    if isinstance(additional, list):
        score += len([s for s in additional if s != 'None of these']) * 0.5
    
    # Cap the score at 10
    return min(round(score, 1), 10)

def get_severity_level(score):
    """Get severity level based on triage score"""
    if score <= 3:
        return {'level': 'Low', 'color': '#4CAF50', 'action': 'Monitor your symptoms at home. Rest and stay hydrated.'}
    elif score <= 6:
        return {'level': 'Medium', 'color': '#FF9800', 'action': 'Consider scheduling an appointment with your healthcare provider within the next few days.'}
    else:
        return {'level': 'High', 'color': '#f44336', 'action': 'Please consult a healthcare professional as soon as possible or visit urgent care.'}

# ============================================
# ROUTES
# ============================================

@app.route('/')
def index():
    """Redirect to login or explore based on session"""
    if 'user' in session:
        return redirect(url_for('explore'))
    return redirect(url_for('login'))

# --------------------------------------------
# Authentication Routes
# --------------------------------------------

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Mock authentication
        if email and password:
            if email in users_db:
                session['user'] = users_db[email]
                return redirect(url_for('explore'))
            else:
                # New user - redirect to onboarding
                session['temp_email'] = email
                session['temp_password'] = password
                return redirect(url_for('onboarding'))
        
        return render_template('login.html', error='Please enter valid credentials')
    
    return render_template('login.html')

@app.route('/google-auth')
def google_auth():
    """Mock Google authentication"""
    # Simulate Google auth - in production, use proper OAuth
    session['temp_email'] = 'user@gmail.com'
    return redirect(url_for('onboarding'))

@app.route('/onboarding', methods=['GET', 'POST'])
def onboarding():
    """Onboarding form for new users"""
    if request.method == 'POST':
        # Collect user data
        user_data = {
            'email': session.get('temp_email', 'user@example.com'),
            'name': request.form.get('name'),
            'age': request.form.get('age'),
            'height': request.form.get('height'),
            'weight': request.form.get('weight'),
            'health_conditions': request.form.getlist('health_conditions'),
            'medications': request.form.get('medications'),
            'family_history': request.form.get('family_history'),
            'lifestyle': request.form.get('lifestyle'),
            'interests': request.form.getlist('interests'),
            'created_at': datetime.now().isoformat()
        }
        
        # Store in mock database
        users_db[user_data['email']] = user_data
        session['user'] = user_data
        
        # Clean up temp data
        session.pop('temp_email', None)
        session.pop('temp_password', None)
        
        return redirect(url_for('explore'))
    
    return render_template('onboarding.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('login'))

# --------------------------------------------
# Explore Routes
# --------------------------------------------

@app.route('/explore')
@login_required
def explore():
    """Explore/Education Hub page"""
    return render_template('explore.html', categories=HEALTH_CATEGORIES)

@app.route('/explore/<category>')
@login_required
def category_detail(category):
    """Individual category page with videos"""
    if category not in HEALTH_CATEGORIES:
        return redirect(url_for('explore'))
    
    cat_data = HEALTH_CATEGORIES[category]
    return render_template('category.html', category=cat_data, category_id=category)

# --------------------------------------------
# Tracker Routes
# --------------------------------------------

@app.route('/tracker')
@login_required
def tracker():
    """Health tracker page"""
    # Generate mock calendar data
    today = datetime.now()
    
    # Mock period data (last period started 14 days ago, lasted 5 days)
    period_start = today - timedelta(days=14)
    period_data = {
        'last_period_start': period_start.strftime('%Y-%m-%d'),
        'cycle_length': 28,
        'period_length': 5,
        'next_period': (period_start + timedelta(days=28)).strftime('%Y-%m-%d'),
        'ovulation_date': (period_start + timedelta(days=14)).strftime('%Y-%m-%d'),
        'fertile_window_start': (period_start + timedelta(days=10)).strftime('%Y-%m-%d'),
        'fertile_window_end': (period_start + timedelta(days=15)).strftime('%Y-%m-%d')
    }
    
    # Mock medications
    medications = [
        {'name': 'Prenatal Vitamins', 'dosage': '1 tablet', 'frequency': 'Daily', 'taken_today': True},
        {'name': 'Iron Supplement', 'dosage': '65mg', 'frequency': 'Daily', 'taken_today': False},
        {'name': 'Vitamin D', 'dosage': '1000 IU', 'frequency': 'Daily', 'taken_today': True},
    ]
    
    return render_template('tracker.html', period_data=period_data, medications=medications)

@app.route('/tracker/log', methods=['POST'])
@login_required
def log_tracker_data():
    """API endpoint to log tracker data"""
    data = request.json
    # In production, save to database
    return jsonify({'success': True, 'message': 'Data logged successfully'})

# --------------------------------------------
# Symptom Checker Routes
# --------------------------------------------

@app.route('/symptom-checker')
@login_required
def symptom_checker():
    """Symptom checker page"""
    return render_template('symptom_checker.html')

@app.route('/symptom-checker/analyze', methods=['POST'])
@login_required
def analyze_symptoms():
    """API endpoint to analyze symptoms"""
    data = request.json
    
    # Calculate triage score
    score = calculate_triage_score(data)
    severity = get_severity_level(score)
    
    return jsonify({
        'score': score,
        'severity': severity['level'],
        'color': severity['color'],
        'action': severity['action']
    })

# --------------------------------------------
# Consult Routes
# --------------------------------------------

@app.route('/consult')
@login_required
def consult():
    """Telemedicine consultation page"""
    specialization = request.args.get('specialization', '')
    
    doctors = DOCTORS
    if specialization:
        doctors = [d for d in DOCTORS if d['specialization'].lower() == specialization.lower()]
    
    specializations = list(set(d['specialization'] for d in DOCTORS))
    
    return render_template('consult.html', doctors=doctors, specializations=specializations, selected_spec=specialization)

@app.route('/consult/book', methods=['POST'])
@login_required
def book_appointment():
    """API endpoint to book appointment"""
    data = request.json
    # In production, save appointment to database
    return jsonify({
        'success': True,
        'message': f"Appointment booked with {data.get('doctor_name')} for {data.get('date')} at {data.get('time')}",
        'appointment_id': f"APT{random.randint(10000, 99999)}"
    })

# --------------------------------------------
# Profile Routes
# --------------------------------------------

@app.route('/profile')
@login_required
def profile():
    """User profile page"""
    user = session.get('user', {})
    
    # Mock activity summary
    activity = {
        'tracker_entries': 45,
        'symptom_checks': 12,
        'consultations': 3,
        'videos_watched': 28,
        'member_since': user.get('created_at', datetime.now().isoformat())[:10]
    }
    
    # Mock saved reports
    reports = [
        {'id': 1, 'title': 'Blood Test Results', 'date': '2024-01-15', 'type': 'Lab Report'},
        {'id': 2, 'title': 'Annual Checkup Summary', 'date': '2024-01-10', 'type': 'Medical Report'},
        {'id': 3, 'title': 'Ultrasound Report', 'date': '2023-12-20', 'type': 'Imaging'},
    ]
    
    return render_template('profile.html', user=user, activity=activity, reports=reports)

@app.route('/profile/update', methods=['POST'])
@login_required
def update_profile():
    """API endpoint to update profile"""
    data = request.json
    user = session.get('user', {})
    
    # Update user data
    user.update(data)
    session['user'] = user
    
    # Update in mock database
    if user.get('email') in users_db:
        users_db[user['email']] = user
    
    return jsonify({'success': True, 'message': 'Profile updated successfully'})

# --------------------------------------------
# Settings Routes
# --------------------------------------------

@app.route('/settings')
@login_required
def settings():
    """Settings page"""
    # Mock settings
    user_settings = {
        'notifications': {
            'period_reminders': True,
            'medication_reminders': True,
            'appointment_reminders': True,
            'health_tips': False
        },
        'privacy': {
            'share_data_for_research': False,
            'show_profile_to_doctors': True
        },
        'language': 'English',
        'theme': 'light'
    }
    
    return render_template('settings.html', settings=user_settings)

@app.route('/settings/update', methods=['POST'])
@login_required
def update_settings():
    """API endpoint to update settings"""
    data = request.json
    # In production, save to database
    return jsonify({'success': True, 'message': 'Settings updated successfully'})

# ============================================
# RUN APPLICATION
# ============================================

if __name__ == '__main__':
    app.run(debug=True, port=5000)
