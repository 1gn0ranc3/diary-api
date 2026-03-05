from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Entry
from app.schemas import EntryCreate, EntryResponse, EntryUpdate

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Diary API",
    description="REST API ежедневника — создавайте, редактируйте и отмечайте записи.",
    version="1.0.0",
)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Diary API is running. Visit /docs for Swagger UI."}


@app.get("/api/v1/entries/", response_model=dict, tags=["Entries"], summary="Список записей")
def list_entries(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_done: Optional[bool] = Query(None, description="Фильтр по статусу"),
    search: Optional[str] = Query(None, description="Поиск по заголовку и тексту"),
    db: Session = Depends(get_db),
):
    query = db.query(Entry)

    if is_done is not None:
        query = query.filter(Entry.is_done == is_done)
    if search:
        pattern = f"%{search}%"
        query = query.filter(Entry.title.ilike(pattern) | Entry.content.ilike(pattern))

    total = query.count()
    items = query.order_by(Entry.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return {"total": total, "page": page, "page_size": page_size, "items": [EntryResponse.model_validate(i).model_dump() for i in items]}


@app.post("/api/v1/entries/", response_model=EntryResponse, status_code=status.HTTP_201_CREATED, tags=["Entries"], summary="Создать запись")
def create_entry(data: EntryCreate, db: Session = Depends(get_db)):
    entry = Entry(title=data.title, content=data.content)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return EntryResponse.model_validate(entry).model_dump()


@app.get("/api/v1/entries/{entry_id}", response_model=EntryResponse, tags=["Entries"], summary="Получить запись")
def get_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.query(Entry).filter(Entry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return EntryResponse.model_validate(entry).model_dump()


@app.patch("/api/v1/entries/{entry_id}", response_model=EntryResponse, tags=["Entries"], summary="Обновить запись")
def update_entry(entry_id: int, data: EntryUpdate, db: Session = Depends(get_db)):
    entry = db.query(Entry).filter(Entry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(entry, field, value)

    db.commit()
    db.refresh(entry)
    return EntryResponse.model_validate(entry).model_dump()


@app.delete("/api/v1/entries/{entry_id}", tags=["Entries"], summary="Удалить запись")
def delete_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.query(Entry).filter(Entry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    db.delete(entry)
    db.commit()
    return {"message": f"Запись #{entry_id} успешно удалена"}


@app.patch("/api/v1/entries/{entry_id}/done", response_model=EntryResponse, tags=["Entries"], summary="Отметить выполненной")
def mark_done(entry_id: int, is_done: bool, db: Session = Depends(get_db)):
    entry = db.query(Entry).filter(Entry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    entry.is_done = is_done
    db.commit()
    db.refresh(entry)
    return EntryResponse.model_validate(entry).model_dump()
