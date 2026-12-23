from sqlalchemy.orm import Session
from models import User, RoleType
from tools import return_eror

def create_user(db: Session, login: str, password: str, role: RoleType) -> User:
    if get_user_login(db, login):
        return_eror("User already exist with this login")
    
    new_user = User(login = login, password = password, role = role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def get_user_id(db: Session, id_user) -> User |None:
    return db.get(User,id_user)

def get_user_login(db: Session, login) -> User | None:
    return db.query(User).filter(User.login == login).first()

def get_all_users(db: Session) -> list[User]:
    return db.query(User).all()


def update_user_password(db: Session, id_user: int, new_password: str) -> User:
    update_user = db.get(User, id_user)
    if not update_user:
        return_eror("User not found")

    update_user.password = new_password
    db.commit()
    return update_user


def delete_user(db: Session, id_user: int) -> bool:
    del_user = db.get(User,id_user)
    if not del_user:
        return False
    db.delete(del_user)
    db.commit()
    return True




