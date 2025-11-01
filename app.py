from flask import Flask, render_template, request, redirect, url_for
import markdown
import sqlite3
from datetime import datetime

conn = sqlite3.connect('blog.db')

cursor = conn.cursor()
cursor.execute('''
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    date TEXT NOT NULL
)
''')
conn.commit()
conn.close()

def add_post(title, content):
    conn = sqlite3.connect('blog.db')
    cursor = conn.cursor()
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('INSERT INTO posts (title, content, date) VALUES (?, ?, ?)', (title, content, date))
    conn.commit()
    conn.close()
    print("Post added successfully!")

#add_post("My first post", "Hello world! This is my first blog entry.")


app = Flask(__name__)

def get_posts():
    conn = sqlite3.connect('blog.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM posts ORDER BY date DESC")
    posts = cursor.fetchall()
    conn.close()
    return posts

@app.route('/')
def home():
    posts = get_posts()
    # Convert Markdown content to HTML
    posts = [(p[0], p[1], markdown.markdown(p[2]), p[3]) for p in posts]
    return render_template('home.html', posts=posts)

@app.route('/new')
def new_post_form():
    return render_template('new_post.html')

@app.route('/add', methods=['POST'])
def add_post_route():
    title = request.form['title']
    content = request.form['content']
    add_post(title, content)
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)


