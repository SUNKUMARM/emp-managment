from sqlalchemy.orm import Session
from schemas.auth import UserCreate
from models.user import User
from security import hash_password

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def create_user(db:Session, user_data:UserCreate):
   user_dict = user_data.model_dump()
   user_dict['hashed_password'] = hash_password(user_dict.pop('password'))
   db_user = User(**user_dict)
   db.add(db_user)
   db.commit()
   db.refresh(db_user)
   return db_user

