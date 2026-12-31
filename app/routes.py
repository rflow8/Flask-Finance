from wtforms.validators import url
import sqlalchemy as sa  #noqa: I001
import csv, os
from app import ff, db
from app.forms import EditProfileForm, LoginForm, RegistrationForm, UploadForm, csv_u
from app.models import User, Finance
from decimal import Decimal
from datetime import datetime, date
from flask import flash, redirect, render_template, request, url_for
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from urllib.parse import urlsplit
from sqlalchemy import insert, func, select, desc

@ff.route('/')
@ff.route('/index')
@login_required
def index():
    return render_template('index.html')

@ff.route('/', methods=['GET','POST'])
@login_required
def upload():
    if request.method == 'POST':
        uploaded_file = request.files['file']
        if uploaded_file.filename != '':
            uploaded_file.save(uploaded_file.filename)
        return redirect(url_for('index'))
    return render_template('upload.html')

@ff.route('/upload', methods=['GET','POST'])
@login_required
def upload_csv():
    form = UploadForm()
    if form.validate_on_submit():
        f = form.file.data # storage, uploaded file to save
        uploaded_file = secure_filename(f.filename)
        csv_u.save(f, name=uploaded_file)
        # return redirect(url_for('upload'))
        with open(uploaded_file, 'r', encoding='UTF-8') as so:
            st = csv.DictReader(so)
            data = [
                {
                    'month': datetime.strptime(row['Month'], '%Y-%m').date(),
                    'description': row['Description'],
                    'amount': Decimal(row['Amount']),
                    'transaction': row['Transaction'],
                    'category': row['Category'],
                    'user_id': current_user.id
                }
                for row in st ] 
        # Insert into database
            db.session.execute(insert(Finance), data)
            db.session.commit()
            flash('Inserted values to database')
        return redirect(url_for('dashboard'))
    return render_template('csvupload.html', form=form)

@ff.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(sa.select(User).where(User.username == form.username.data))
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password.')
            return redirect(url_for('login'))
        login_user(user)
        flash('Logged in succesfully')
        next_page = request.args.get('next')
        if not next_page or urlsplit(next_page).netloc != '':
            next_page = url_for('index')
        return redirect(next_page)
    return render_template('login.html', form=form)

@ff.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Congratulations, you are now a registered user!')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)


@ff.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@ff.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    form = EditProfileForm(current_user.username)
# wants to change something checks if the incoming HTTP request is a submission method
    if form.validate_on_submit(): 
        current_user.username = form.username.data
        db.session.commit()
        flash('Username updated succesfully.')
        return redirect(url_for('index'))
    elif request.method == 'GET':
        form.username.data = current_user.username
    return render_template('edit_profile.html', form=form)

@ff.route('/dashboard')
@login_required
def dashboard():
    stmt = ( select(Finance.category.label('category'), func.sum
    (Finance.amount).label('amount')).where(Finance.transaction
    == 'debit', Finance.user_id == current_user.id).group_by(Finance.category) )
    res = db.session.execute(stmt).all()
    labels = [i[0] for i in res]
    data = [float(i[1]) for i in res]

    te = (select(Finance.description.label('description'),
    func.sum(Finance.amount).label('amount'))).where(Finance.transaction 
    == 'debit').where(Finance.user_id == current_user.id).group_by(Finance.description).order_by(desc('amount')).limit(5)
    te_res = db.session.execute(te).all()
    labels2 = [i[0] for i in te_res]
    data2 = [float(i[1]) for i in te_res]

    tspm = ( select(Finance.month.label('month'), func.sum(Finance.amount).label('amount')).where(Finance.transaction == 'debit', Finance.user_id == current_user.id).group_by('month') )
    tepm = ( select(Finance.month.label('month'), func.sum(Finance.amount).label('amount')).where(Finance.transaction == 'credit', Finance.user_id == current_user.id).group_by('month') )
    tspm_res = db.session.execute(tspm).all()
    tepm_res = db.session.execute(tepm).all()
    ts_month = [i[0] for i in tspm_res]
    ts_amount = [float(i[1]) for i in tspm_res]
    te_month = [i[0] for i in tepm_res]
    te_amount = [float(i[1]) for i in tepm_res]

    return render_template('chart.html', data=data, labels=labels, data2=data2, labels2=labels2, ts_month=ts_month, ts_amount=ts_amount, te_amount=te_amount, te_month=te_month)

# @ff.route('/spending_category')
# @login_required
# def spending_category():
# # Spending by category
#     spending_category = db.session.scalars(sa.select(Finance))
#     spending_category = conn.execute("SELECT Category AS category, SUM(Amount) AS Total_spent FROM statements WHERE \"Transaction\" = 'debit' GROUP BY category").fetchall()
#     return spending_category