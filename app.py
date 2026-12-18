import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback-secret-key')
# Configure local SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Model (Table)
class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)

# Create database tables automatically
with app.app_context():
    db.create_all()

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        note_content = request.form.get('content', '').strip()
        if not note_content:
            flash('Note cannot be empty!', 'error')
        else:
            new_note = Note(content=note_content)
            db.session.add(new_note)
            db.session.commit()
            flash('Note saved successfully!', 'success')
        return redirect(url_for('home'))

    # Fetch all saved notes to display on the page
    notes = Note.query.all()
    return render_template('index.html', notes=notes)

@app.route('/delete/<int:id>')
def delete(id):
    note = Note.query.get_or_404(id)
    db.session.delete(note)
    db.session.commit()
    flash('Note deleted.', 'info')
    return redirect(url_for('home'))

# Custom 404 Error Page
@app.errorhandler(404)
def page_not_found(e):
    return "<h1>404 - Page Not Found</h1><a href='/'>Go Home</a>", 404

if __name__ == '__main__':
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode)
