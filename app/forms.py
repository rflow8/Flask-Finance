from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import EmailField, StringField, SubmitField, PasswordField, ValidationError, form
from wtforms.validators import DataRequired, Email, EqualTo
from flask_uploads import UploadSet, configure_uploads
from app import ff, db
from app.models import User
import sqlalchemy as sa

# restricting to csv files
csv_u = UploadSet('csv', ('csv',))
# Store the uploadset in the app instance, so we can use it later
ff.config['UPLOADED_CSV_DEST'] = "/home/flow/projects/atbs/flask-finance"
configure_uploads(ff, csv_u)

class UploadForm(FlaskForm):
    file = FileField('File', validators=[FileAllowed(csv_u, 'CSV files only!')])
    submit = SubmitField('Upload')

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Log in')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    password2 = PasswordField('Repeat Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Sign up')

    def validate_username(self, username):
        user = db.session.scalar(sa.select(User).where(User.username == username.data))
        if user is not None:
            raise ValidationError('Please choose another username')
    
    def validate_email(self, email):
        user = db.session.scalar(sa.select(User).where(User.email == email.data))
        if user is not None:
            raise ValidationError('Please choose another email')

class EditProfileForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    submit = SubmitField('Edit Profile')

    def __init__(self, original_username, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_username = original_username

    def validate_username(self, username):
        if username.data != self.original_username:
            user = db.session.scalar(sa.select(User).where(User.username == username.data))
            if user is not None:
                raise ValidationError('Please choose another username')