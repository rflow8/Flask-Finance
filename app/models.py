from app import db, login
from sqlalchemy.orm import Mapped, mapped_column,relationship, WriteOnlyMapped
from sqlalchemy import String, ForeignKey, Date, Numeric
from datetime import date
from decimal import Decimal
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin


class User(UserMixin, db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(30), unique=True)
    email: Mapped[str] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(256))
    entries: WriteOnlyMapped["Finance"] = relationship(back_populates="user")

    def __repr__(self):
        return f'<User {self.username}>'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login.user_loader
def load_user(id):
    return db.session.get(User, int(id))

class Finance(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    month: Mapped[date] = mapped_column(Date, index=True)
    description: Mapped[str] = mapped_column(String(30))
    amount: Mapped[Decimal] = mapped_column(Numeric(precision=10, scale=2))
    transaction: Mapped[str] = mapped_column(String(6), index=True)
    category: Mapped[str] = mapped_column(String(50), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey(User.id), index=True)
    user: Mapped["User"] = relationship(back_populates="entries")

    def __repr__(self):
        return f'<Month {self.month} Description {self.description} Amount {self.amount} Transaction {self.transaction} Category {self.category} '
