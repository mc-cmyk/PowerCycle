
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_mysqldb import MySQL

# Use Template directory for templates and Template/static for static files
app = Flask(__name__, template_folder='Template', static_folder='Template/static')

app.secret_key = "Mak"

app.config['MYSQL_HOST'] = "localhost"
app.config['MYSQL_USER'] = "root"
app.config['MYSQL_PASSWORD'] = ""
app.config['MYSQL_DB'] = "PowerCycle"
app.config['MYSQL_CURSORCLASS'] = "DictCursor"
mysql = MySQL(app)


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/Home')
def home():
    return render_template('Home.html')

#log in
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM `user` WHERE Email=%s AND isCurrent=1", (email,))
        user = cursor.fetchone()
        cursor.close()

        if user:
            stored = user.get('Password') if isinstance(user, dict) else user[4]
            if stored and stored == password:
                session['user_id'] = user.get('UserID') if isinstance(user, dict) else user[0]
                session['user_email'] = user.get('Email') if isinstance(user, dict) else user[3]
                flash('Logged in successfully', 'success')
                return redirect(url_for('home'))
            else:
                flash('Incorrect email or password', 'danger')
        else:
            flash('Incorrect email or password', 'danger')

    return render_template('Log_in.html')

#register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        first = request.form.get('first')
        last = request.form.get('last')
        email = request.form.get('email')
        password = request.form.get('password')
        usertype = request.form.get('usertype') or 'Buyer'

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM `user` WHERE Email=%s", (email,))
        existing = cursor.fetchone()
        if existing:
            cursor.close()
            flash('Email already registered', 'warning')
            return redirect(url_for('register'))

        # Store password as plain text per user preference
        cursor.execute(
            "INSERT INTO `user` (FirstName, LastName, Email, Password) VALUES (%s, %s, %s, %s)",
            (first, last, email, password)
        )
        mysql.connection.commit()
        cursor.close()

        flash('Account created — please log in', 'success')
        return redirect(url_for('login'))

    return render_template('Register.html')

#log out
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out', 'info')
    return redirect(url_for('home'))


# @app.run('/Seller')
# def seller():


if __name__ == '__main__':
    app.run(debug=True)