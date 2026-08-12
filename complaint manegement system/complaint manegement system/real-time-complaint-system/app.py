from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configuration - Using SQLite
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'dev-secret-key-123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///complaints.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Database setup

db = SQLAlchemy(app)

# Database Models
class Complaint(db.Model):
    __tablename__ = 'complaints'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    priority = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_name = db.Column(db.String(100), nullable=False)
    user_email = db.Column(db.String(100), nullable=False)
    assigned_to = db.Column(db.String(100), default='Unassigned')
    resolution = db.Column(db.Text, default='')
    
    # Relationship for comments
    comments = db.relationship('Comment', backref='complaint', lazy=True, cascade='all, delete-orphan')

class Comment(db.Model):
    __tablename__ = 'comments'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    text = db.Column(db.Text, nullable=False)
    user = db.Column(db.String(100), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    complaint_id = db.Column(db.String(36), db.ForeignKey('complaints.id'), nullable=False)

# Initialize database with sample data
def init_db():
    with app.app_context():
        db.create_all()
        
        # Check if database is empty
        if Complaint.query.count() == 0:
            sample_complaints = [
                Complaint(
                    id=str(uuid.uuid4()),
                    title='Website Not Loading',
                    description='Home page takes too long to load',
                    category='Technical',
                    priority='High',
                    status='In Progress',
                    created_at=datetime.utcnow(),
                    user_name='John Doe',
                    user_email='john@example.com',
                    assigned_to='Support Team',
                    resolution='Investigating server issue'
                ),
                Complaint(
                    id=str(uuid.uuid4()),
                    title='Billing Issue',
                    description='Charged twice for monthly subscription',
                    category='Billing',
                    priority='Urgent',
                    status='Pending',
                    created_at=datetime.utcnow(),
                    user_name='Jane Smith',
                    user_email='jane@example.com',
                    assigned_to='Billing Team',
                    resolution=''
                )
            ]
            
            db.session.add_all(sample_complaints)
            
            # Add a comment to first complaint
            comment = Comment(
                id=str(uuid.uuid4()),
                text='We are looking into this issue',
                user='Support Agent',
                timestamp=datetime.utcnow(),
                complaint_id=sample_complaints[0].id
            )
            db.session.add(comment)
            
            db.session.commit()
            print("✓ Sample data inserted into SQLite database")
        else:
            print(f"✓ Database already has {Complaint.query.count()} complaints")

# ============== PAGE ROUTES ==============

@app.route('/')
def index():
    # Redirect root to login page
    return redirect('/login.html')

@app.route('/login.html')
def login():
    return render_template('login.html')

@app.route('/dashboard.html')
def dashboard():
    return render_template('dashboard.html')

@app.route('/submit.html')
def submit():
    return render_template('submit.html')

@app.route('/view.html')
def view():
    return render_template('view.html')

@app.route('/admin.html')
def admin():
    return render_template('admin.html')

# ============== API ENDPOINTS ==============

@app.route('/api/complaints', methods=['GET'])
def get_complaints():
    """Get all complaints"""
    try:
        complaints = Complaint.query.order_by(Complaint.created_at.desc()).all()
        complaints_list = []
        
        for complaint in complaints:
            comments_list = []
            for comment in complaint.comments:
                comments_list.append({
                    'id': comment.id,
                    'text': comment.text,
                    'user': comment.user,
                    'timestamp': comment.timestamp.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            complaints_list.append({
                '_id': complaint.id,
                'title': complaint.title,
                'description': complaint.description,
                'category': complaint.category,
                'priority': complaint.priority,
                'status': complaint.status,
                'created_at': complaint.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'user_name': complaint.user_name,
                'user_email': complaint.user_email,
                'assigned_to': complaint.assigned_to,
                'resolution': complaint.resolution,
                'comments': comments_list
            })
        
        return jsonify({'success': True, 'complaints': complaints_list})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/submit', methods=['POST'])
def submit_complaint():
    """Submit a new complaint"""
    try:
        new_complaint = Complaint(
            id=str(uuid.uuid4()),
            title=request.form.get('title'),
            description=request.form.get('description'),
            category=request.form.get('category'),
            priority=request.form.get('priority'),
            status='Pending',
            user_name=request.form.get('user_name'),
            user_email=request.form.get('user_email'),
            assigned_to='Unassigned',
            resolution=''
        )
        
        db.session.add(new_complaint)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Complaint submitted successfully!', 'id': new_complaint.id})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/update_status', methods=['POST'])
def update_status():
    """Update complaint status"""
    try:
        complaint_id = request.form.get('complaint_id')
        new_status = request.form.get('status')
        
        complaint = Complaint.query.get(complaint_id)
        if complaint:
            complaint.status = new_status
            complaint.updated_at = datetime.utcnow()
            db.session.commit()
            return jsonify({'success': True, 'message': 'Status updated!'})
        else:
            return jsonify({'success': False, 'message': 'Complaint not found'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/add_comment', methods=['POST'])
def add_comment():
    """Add comment to complaint"""
    try:
        complaint_id = request.form.get('complaint_id')
        
        new_comment = Comment(
            id=str(uuid.uuid4()),
            text=request.form.get('comment'),
            user=request.form.get('user_name'),
            complaint_id=complaint_id
        )
        
        db.session.add(new_comment)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Comment added!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get complaint statistics"""
    try:
        total = Complaint.query.count()
        pending = Complaint.query.filter_by(status='Pending').count()
        in_progress = Complaint.query.filter_by(status='In Progress').count()
        resolved = Complaint.query.filter_by(status='Resolved').count()
        
        return jsonify({
            'success': True,
            'stats': {
                'total': total,
                'pending': pending,
                'in_progress': in_progress,
                'resolved': resolved
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/resolve', methods=['POST'])
def resolve_complaint():
    """Resolve a complaint"""
    try:
        complaint_id = request.form.get('complaint_id')
        resolution = request.form.get('resolution')
        
        complaint = Complaint.query.get(complaint_id)
        if complaint:
            complaint.status = 'Resolved'
            complaint.resolution = resolution
            complaint.updated_at = datetime.utcnow()
            db.session.commit()
            return jsonify({'success': True, 'message': 'Complaint resolved!'})
        else:
            return jsonify({'success': False, 'message': 'Complaint not found'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    try:
        # Check if database file exists
        if os.path.exists('instance/complaints.db'):
            return jsonify({'status': 'healthy', 'database': 'connected'})
        else:
            return jsonify({'status': 'degraded', 'database': 'initializing'})
    except:
        return jsonify({'status': 'unhealthy', 'database': 'error'})

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Real-Time Complaint Management System")
    print("=" * 60)
    
    # Initialize database
    init_db()
    
    print(f"\n📌 AVAILABLE PAGES:")
    print(f"   🔐 Login Page:     http://localhost:5000/login.html")
    print(f"   📊 Admin Dashboard: http://localhost:5000/dashboard.html")
    print(f"   📝 User Submit:     http://localhost:5000/submit.html")
    print(f"   📋 View All:        http://localhost:5000/view.html")
    print(f"   👨‍💼 Admin Panel:     http://localhost:5000/admin.html")
    print("\n📌 API ENDPOINTS:")
    print(f"   📊 Stats:           http://localhost:5000/api/stats")
    print(f"   📋 Complaints:      http://localhost:5000/api/complaints")
    print(f"   ❤️  Health:          http://localhost:5000/api/health")
    print("\n📌 DEMO CREDENTIALS:")
    print(f"   👑 Admin:           admin@system.com / admin123")
    print(f"   👤 User:            user@example.com / user123")
    print("=" * 60)
    print("✅ Using SQLite database")
    print("📁 Database file: instance/complaints.db")
    print("=" * 60)
    print("Starting server... Press Ctrl+C to stop\n")
    
    app.run(debug=True, port=5000)