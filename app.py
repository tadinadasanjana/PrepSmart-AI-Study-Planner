from flask import Flask, render_template, request
from datetime import datetime, timedelta
import math

app = Flask(__name__)

def get_difficulty(topic):
    """Assign difficulty based on topic length"""
    words = topic.strip().split()
    if len(words) <= 2:
        return "easy", 1
    elif len(words) <= 4:
        return "medium", 2
    else:
        return "hard", 3

def generate_study_plan(syllabus, exam_date):
    """Generate study plan based on syllabus and exam date"""
    # Split topics by comma
    topics = [topic.strip() for topic in syllabus.split(',') if topic.strip()]
    
    # Assign difficulty and time to each topic
    topic_data = []
    for topic in topics:
        difficulty, hours = get_difficulty(topic)
        topic_data.append({
            'topic': topic,
            'difficulty': difficulty,
            'hours': hours
        })
    
    # Calculate days left
    today = datetime.now().date()
    exam = datetime.strptime(exam_date, '%Y-%m-%d').date()
    days_left = (exam - today).days
    
    if days_left <= 0:
        return None, "Exam date must be in the future!"
    
    # Calculate total study hours
    total_hours = sum(topic['hours'] for topic in topic_data)
    
    # Distribute topics across days
    study_plan = []
    topics_per_day = math.ceil(len(topics) / days_left)
    
    # Add revision days
    revision_days = []
    for i in range(2, days_left, 3):  # Every 3 days starting from day 2
        revision_days.append(i)
    
    current_day = 1
    topic_index = 0
    
    while current_day <= days_left and topic_index < len(topics):
        day_plan = {
            'day': current_day,
            'topics': [],
            'total_hours': 0,
            'revision': False
        }
        
        # Add regular topics
        if current_day not in revision_days and current_day != days_left:
            topics_added = 0
            while topics_added < topics_per_day and topic_index < len(topic_data):
                day_plan['topics'].append(topic_data[topic_index])
                day_plan['total_hours'] += topic_data[topic_index]['hours']
                topic_index += 1
                topics_added += 1
        
        # Add revision
        elif current_day in revision_days:
            # Add revision of previous 2 days' topics
            revision_topics = []
            for i in range(max(0, len(study_plan) - 2), len(study_plan)):
                revision_topics.extend(study_plan[i]['topics'])
            
            if revision_topics:
                day_plan['revision'] = True
                day_plan['topics'] = revision_topics
                day_plan['total_hours'] = sum(topic['hours'] for topic in revision_topics)
        
        elif current_day == days_left:
            # Final day - full revision
            day_plan['revision'] = True
            day_plan['topics'] = topic_data  # All topics
            day_plan['total_hours'] = total_hours
        
        if day_plan['topics']:
            study_plan.append(day_plan)
        
        current_day += 1
    
    return study_plan, None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/planner')
def planner():
    return render_template('planner.html')
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/generate', methods=['POST'])
def generate():
    syllabus = request.form.get('syllabus')
    exam_date = request.form.get('exam_date')
    
    if not syllabus or not exam_date:
        return render_template('planner.html', error="Please fill in all fields")
    
    study_plan, error = generate_study_plan(syllabus, exam_date)
    
    if error:
        return render_template('planner.html', error=error)
    
    return render_template('result.html', study_plan=study_plan)

if __name__ == '__main__':
    app.run(debug=True)
