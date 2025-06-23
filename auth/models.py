from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from fastapi_users.db import SQLAlchemyBaseUserTableUUID
from auth.database import Base
from sqlalchemy.orm import relationship

class User(SQLAlchemyBaseUserTableUUID, Base):
    username: Mapped[str] = mapped_column(String, nullable=True)
    
    resumes = relationship("Resume", back_populates="user")