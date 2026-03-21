import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class ResearchSession(Base):
    __tablename__ = "research_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topic = Column(Text, nullable=False)
    status = Column(String(50), nullable=False, default="pending")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    papers = relationship("PaperRecord", back_populates="session", cascade="all, delete-orphan")
    outputs = relationship("GeneratedOutputRecord", back_populates="session", cascade="all, delete-orphan")


class PaperRecord(Base):
    __tablename__ = "papers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("research_sessions.id"), nullable=False)
    semantic_scholar_id = Column(String(100))
    title = Column(Text, nullable=False)
    authors = Column(JSON, default=list)
    year = Column(Integer)
    abstract = Column(Text)
    url = Column(Text)
    citation_count = Column(Integer)

    session = relationship("ResearchSession", back_populates="papers")
    summary = relationship("PaperSummaryRecord", back_populates="paper", uselist=False, cascade="all, delete-orphan")


class PaperSummaryRecord(Base):
    __tablename__ = "paper_summaries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    paper_id = Column(UUID(as_uuid=True), ForeignKey("papers.id"), nullable=False)
    problem = Column(Text)
    methods = Column(Text)
    datasets = Column(Text)
    results = Column(Text)
    limitations = Column(Text)
    key_contributions = Column(Text)

    paper = relationship("PaperRecord", back_populates="summary")


class GeneratedOutputRecord(Base):
    __tablename__ = "generated_outputs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("research_sessions.id"), nullable=False)
    output_type = Column(String(50), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    session = relationship("ResearchSession", back_populates="outputs")
