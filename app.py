from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "myverysecretkey"

def get_db_connection(): 
    conn = sqlite3.connect("notes.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect('/viewall')
    return redirect('/login')

# ---------- Register ----------
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        hashed_pw = generate_password_hash(request.form['password'])

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO users
            (first_name, last_name, username, email, password)
            VALUES (?,?,?,?,?)
        """, (
            request.form['first_name'],
            request.form['last_name'],
            request.form['username'],
            request.form['email'],
            hashed_pw
        ))
        conn.commit()
        conn.close()
        flash("Registration successful! Please login.", "success")
        return redirect('/login')
    return render_template('register.html')

# ---------- Login ----------
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=?",
                    (request.form['username'],))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user['password'], request.form['password']):
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect('/viewall')
        flash("Invalid login", "danger")
    return render_template('login.html')

# ---------- Logout ----------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# ---------- Add Note ----------
@app.route('/addnote', methods=['GET','POST'])
def addnote():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO notes(title, content, user_id)
            VALUES (?,?,?)
        """, (
            request.form['title'],
            request.form['content'],
            session['user_id']
        ))
        conn.commit()
        conn.close()
        return redirect('/viewall')
    return render_template('addnote.html')

# ---------- View Notes ----------
@app.route('/viewall')
def viewall():
    if 'user_id' not in session:
        return redirect('/login')

    search = request.args.get('search','')
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM notes 
        WHERE user_id=? AND title LIKE ?
        ORDER BY created_at DESC
    """, (session['user_id'], f"%{search}%"))
    notes = cur.fetchall()
    conn.close()
    return render_template('viewnotes.html', notes=notes)

# ---------- View Single ----------
@app.route('/viewnotes/<int:id>')
def viewnotes(id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM notes WHERE id=?",(id,))
    note = cur.fetchone()
    conn.close()
    return render_template('singlenote.html', note=note)

# ---------- Update ----------
@app.route('/updatenote/<int:id>', methods=['GET','POST'])
def updatenote(id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM notes WHERE id=?",(id,))
    note = cur.fetchone()

    if request.method == 'POST':
        cur.execute("""
            UPDATE notes SET title=?, content=? WHERE id=?
        """, (
            request.form['title'],
            request.form['content'],
            id
        ))
        conn.commit()
        conn.close()
        return redirect('/viewall')

    conn.close()
    return render_template('updatenote.html', note=note)

# ---------- Delete ----------
@app.route('/deletenote/<int:id>', methods=['POST'])
def deletenote(id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM notes WHERE id=?",(id,))
    conn.commit()
    conn.close()
    return redirect('/viewall')

# ---------- Pages ----------
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

if __name__ == "__main__":
    app.run(debug=True)
