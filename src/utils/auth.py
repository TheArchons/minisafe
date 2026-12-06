from argon2 import PasswordHasher
from sqlalchemy.dialects.postgresql import insert

from src.db.session import Session
from src.db.users import Role, Users

ph = PasswordHasher()


class UserAlreadyExistsError(Exception):
    pass


def create_user(username: str, password: str, role: Role):
    assert len(password) >= 10

    password_hash = ph.hash(password)

    with Session.begin() as session:
        user_id = session.scalar(
            insert(Users)
            .values(username=username, password_hash=password_hash, role=role)
            .on_conflict_do_nothing(index_elements=[Users.username])
            .returning(Users.id)
        )

    if not user_id:
        # there was a conflict
        raise UserAlreadyExistsError("User already exists")

    return user_id
