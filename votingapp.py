from flask import Flask, render_template, request, redirect, url_for, session, flash
from database import get_db_connection, init_db
from werkzeug.security import generate_password_hash, check_password_hash
import os
import random
import mysql.connector

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Initialize DB on start (for dev purposes)
# init_db() # Call explicitly if needed, but safe to leave here if DB works

@app.route('/')
def index():
    if 'user_id' in session:
        role = session.get('role')
        if role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif role == 'candidate':
            return redirect(url_for('candidate_dashboard'))
        elif role == 'voter':
            return redirect(url_for('voter_dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()
            cursor.close()
            conn.close()

            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                flash('Login successful!', 'success')
                
                if user['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif user['role'] == 'candidate':
                    return redirect(url_for('candidate_dashboard'))
                elif user['role'] == 'voter':
                    return redirect(url_for('voter_dashboard'))
            else:
                flash('Invalid username or password', 'error')
        else:
            flash('Database connection failed', 'error')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        full_name = request.form['full_name']
        email = request.form['email']
        role = request.form['role']
        
        # Candidate specific fields
        position = request.form.get('position')
        party = request.form.get('party')
        bio = request.form.get('bio')

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                # Insert into users table
                cursor.execute(
                    "INSERT INTO users (username, password, role, full_name, email) VALUES (%s, %s, %s, %s, %s)",
                    (username, hashed_password, role, full_name, email)
                )
                user_id = cursor.lastrowid

                # If candidate, insert into candidates table
                if role == 'candidate':
                    cursor.execute(
                        "INSERT INTO candidates (user_id, position, party, bio) VALUES (%s, %s, %s, %s)",
                        (user_id, position, party, bio)
                    )
                
                conn.commit()
                cursor.close()
                conn.close()
                
                flash('Registration successful! Please login.', 'success')
                return redirect(url_for('login'))
            except Exception as e:
                flash(f'Registration failed: {str(e)}', 'error')
                if conn: conn.close()
        else:
            flash('Database connection failed', 'error')

    return render_template('register.html')



@app.route('/admin')
def admin_dashboard():
    if 'role' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    return render_template('admin_dashboard.html')

@app.route('/candidate')
def candidate_dashboard():
    if 'role' not in session or session['role'] != 'candidate':
        return redirect(url_for('login'))
    return render_template('candidate_dashboard.html')

@app.route('/voter', methods=['GET', 'POST'])
def voter_dashboard():
    if 'role' not in session or session['role'] != 'voter':
        return redirect(url_for('login'))
    
    conn = get_db_connection()

    if request.method == 'POST':
        candidate_id = request.form.get('candidate')
        voter_id = session['user_id']
        
        if conn and candidate_id:
            try:
                cursor = conn.cursor()
                # Insert vote
                cursor.execute(
                    "INSERT INTO votes (voter_id, candidate_id, position) VALUES (%s, %s, %s)",
                    (voter_id, candidate_id, 'President')
                )
                conn.commit()
                cursor.close()
                flash('Vote cast successfully!', 'success')
                return redirect(url_for('voter_dashboard')) # Post-Redirect-Get
            except mysql.connector.Error as e:
                # 1062 is duplicate entry code
                if e.errno == 1062:
                    flash('You have already voted for this position!', 'error')
                else:
                    flash(f'Error casting vote: {e}', 'error')
    
    has_voted = False
    candidates = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            
            # Check if user has already voted
            cursor.execute("SELECT id FROM votes WHERE voter_id = %s AND position = 'President'", (session['user_id'],))
            has_voted = cursor.fetchone() is not None
            
            # Join candidates with users to get names
            query = """
                SELECT u.full_name, c.id, c.position, c.party, c.bio, c.symbol
                FROM candidates c 
                JOIN users u ON c.user_id = u.id
            """
            cursor.execute(query)
            candidates = cursor.fetchall()
            cursor.close()
            conn.close()
        except Exception as e:
            print(f"Error fetching candidates: {e}")
            if conn: conn.close()

    return render_template('voter_dashboard.html', candidates=candidates, has_voted=has_voted)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)
