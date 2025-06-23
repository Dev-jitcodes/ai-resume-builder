from sqlalchemy import Column, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from uuid import uuid4
from datetime import datetime, timezone
from auth.database import Base

class Resume(Base):
    __tablename__ = "resumes"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    user_id = Column(String, ForeignKey("user.id"))
    filename = Column(String)
    content = Column(String)  
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    ai_suggestion = Column(Text)
    cover_letter = Column(Text)

    user = relationship("User", back_populates="resumes")
