from pathlib import Path
from collections import Counter
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from .database import Base, engine, get_db
from .models import LogEvent
from .schemas import LogEventOut, ResolveRequest
from .parser import parse_line

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Application Log Analysis & Error Detection System", version="1.0.0")

@app.get("/")
def home():
    return {
        "project": "Application Log Analysis & Error Detection System",
        "docs": "/docs",
        "health": "/health",
    }

@app.get("/health")
def health():
    return {"status": "healthy", "service": "log-analysis-api"}

@app.post("/logs/upload")
async def upload_log(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith((".log", ".txt")):
        raise HTTPException(status_code=400, detail="Upload a .log or .txt file.")
    content = (await file.read()).decode("utf-8", errors="replace")
    inserted, skipped, malformed = 0, 0, 0
    for line in content.splitlines():
        if not line.strip():
            continue
        parsed = parse_line(line)
        if not parsed:
            malformed += 1
            continue
        exists = db.query(LogEvent).filter(
            LogEvent.fingerprint == parsed["fingerprint"],
            LogEvent.timestamp == parsed["timestamp"],
            LogEvent.source_file == file.filename,
        ).first()
        if exists:
            skipped += 1
            continue
        db.add(LogEvent(**parsed, source_file=file.filename))
        inserted += 1
    db.commit()
    return {"filename": file.filename, "inserted": inserted, "duplicates_skipped": skipped, "malformed_lines": malformed}

@app.get("/logs", response_model=list[LogEventOut])
def list_logs(
    level: str | None = Query(default=None),
    service: str | None = Query(default=None),
    resolved: bool | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    query = db.query(LogEvent)
    if level:
        query = query.filter(LogEvent.level == level.upper())
    if service:
        query = query.filter(LogEvent.service.ilike(f"%{service}%"))
    if resolved is not None:
        query = query.filter(LogEvent.is_resolved == resolved)
    return query.order_by(LogEvent.timestamp.desc()).limit(limit).all()

@app.get("/logs/summary")
def summary(db: Session = Depends(get_db)):
    total = db.query(func.count(LogEvent.id)).scalar() or 0
    by_level = dict(db.query(LogEvent.level, func.count(LogEvent.id)).group_by(LogEvent.level).all())
    by_service = dict(
        db.query(LogEvent.service, func.count(LogEvent.id))
        .group_by(LogEvent.service).order_by(func.count(LogEvent.id).desc()).limit(10).all()
    )
    unresolved_errors = db.query(func.count(LogEvent.id)).filter(
        LogEvent.level.in_([ "ERROR", "CRITICAL"]), LogEvent.is_resolved == False
    ).scalar() or 0
    return {
        "total_logs": total,
        "by_level": by_level,
        "by_service": by_service,
        "unresolved_errors": unresolved_errors,
    }

@app.get("/logs/errors", response_model=list[LogEventOut])
def errors(db: Session = Depends(get_db)):
    return db.query(LogEvent).filter(
        LogEvent.level.in_([ "ERROR", "CRITICAL"])
    ).order_by(LogEvent.timestamp.desc()).all()

@app.patch("/logs/{log_id}/resolve", response_model=LogEventOut)
def resolve_log(log_id: int, payload: ResolveRequest, db: Session = Depends(get_db)):
    event = db.query(LogEvent).filter(LogEvent.id == log_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Log event not found.")
    event.is_resolved = True
    event.resolution_note = payload.resolution_note
    db.commit()
    db.refresh(event)
    return event

@app.get("/logs/repeated")
def repeated_errors(min_count: int = Query(default=2, ge=2), db: Session = Depends(get_db)):
    rows = db.query(
        LogEvent.fingerprint, LogEvent.level, LogEvent.service, LogEvent.message,
        func.count(LogEvent.id).label("occurrences")
    ).filter(LogEvent.level.in_([ "ERROR", "CRITICAL"])).group_by(
        LogEvent.fingerprint, LogEvent.level, LogEvent.service, LogEvent.message
    ).having(func.count(LogEvent.id) >= min_count).order_by(func.count(LogEvent.id).desc()).all()
    return [
        {"fingerprint": r.fingerprint, "level": r.level, "service": r.service,
         "message": r.message, "occurrences": r.occurrences}
        for r in rows
    ]
