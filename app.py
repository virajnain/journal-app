from flask import Flask, render_template, request, redirect, url_for, jsonify
import markdown
import sqlite3
from datetime import datetime

app = Flask(__name__)

# ----------------------------
# Database setup
# ----------------------------
def init_db():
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

init_db()

# ----------------------------
# Utility functions
# ----------------------------
def add_post(title, content):
    conn = sqlite3.connect('blog.db')
    cursor = conn.cursor()
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('INSERT INTO posts (title, content, date) VALUES (?, ?, ?)',
                   (title, content, date))
    conn.commit()
    conn.close()

def get_posts():
    conn = sqlite3.connect('blog.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM posts ORDER BY date DESC")
    posts = cursor.fetchall()
    conn.close()
    return posts

def search_posts(search_string):
    conn = sqlite3.connect('blog.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM posts WHERE title LIKE ? OR content LIKE ? ORDER BY date DESC",
        (f"%{search_string}%", f"%{search_string}%")
    )
    posts = cursor.fetchall()
    conn.close()
    return posts
@app.template_filter('preview')
def preview_filter(s, num_words=30):
    words = s.split()
    result = ' '.join(words[:num_words])
    if len(words) > num_words:
        result += "..."
    return result

# ----------------------------
# Routes
# ----------------------------
@app.route('/')
def home():
    posts = get_posts()
    posts = [(p[0], p[1], markdown.markdown(p[2]), p[3]) for p in posts]
    return render_template('home.html', posts=posts, search_string="")

@app.route('/new')
def new_post_form():
    return render_template('new_post.html')

@app.route('/add', methods=['POST'])
def add_post_route():
    title = request.form['title']
    content = request.form['content']
    add_post(title, content)
    return redirect(url_for('home'))

@app.route('/all', methods=['GET', 'POST'])
def all_posts():
    query = ""
    posts = get_posts()  # show all posts by default

    if request.method == "POST":
        query = request.form.get("query", "")
        posts = search_posts(query)

    # Convert Markdown to HTML
    posts = [(p[0], p[1], markdown.markdown(p[2]), p[3]) for p in posts]

    return render_template('all.html', posts=posts, search_string=query)

@app.route('/post/<int:post_id>')
def view_post(post_id):
    conn = sqlite3.connect('blog.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM posts WHERE id = ?", (post_id,))
    post = cursor.fetchone()
    conn.close()

    if post:
        # Convert content from Markdown to HTML
        post = (post[0], post[1], markdown.markdown(post[2]), post[3])
        return render_template('post.html', post=post)
    else:
        return "Post not found", 404

@app.route('/delete/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    conn = sqlite3.connect('blog.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('all_posts'))

@app.route('/edit/<int:post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    conn = sqlite3.connect('blog.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        # Update the post
        title = request.form['title']
        content = request.form['content']
        cursor.execute("UPDATE posts SET title = ?, content = ? WHERE id = ?", 
                       (title, content, post_id))
        conn.commit()
        conn.close()
        return redirect(url_for('view_post', post_id=post_id))

    # GET request: fetch the post to pre-fill the form
    cursor.execute("SELECT * FROM posts WHERE id = ?", (post_id,))
    post = cursor.fetchone()
    conn.close()

    if not post:
        return "Post not found", 404

    return render_template('edit_post.html', post=post)



# ----------------------------
# AJAX route for live search
# ----------------------------
@app.route('/search_posts')
def search_posts_ajax():
    query = request.args.get('query', '')
    if query:
        posts = search_posts(query)
    else:
        posts = get_posts()

    # Convert Markdown to HTML
    posts = [(p[0], p[1], markdown.markdown(p[2]), p[3]) for p in posts]

    results = [{"id": p[0], "title": p[1], "content": p[2], "date": p[3]} for p in posts]
    return jsonify(results)

# ----------------------------
if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000, debug=True)