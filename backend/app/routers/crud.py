"""Fábrica de routers CRUD para el panel admin."""

from typing import Any, Callable

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import make_update

Hook = Callable[[Any, dict, Session], None]


def _default_apply(obj: Any, data: dict, db: Session) -> None:
    for k, v in data.items():
        setattr(obj, k, v)


def crud_router(
    path: str,
    model: type,
    schema_in: type[BaseModel],
    schema_out: type[BaseModel],
    order_by: tuple = (),
    apply: Hook = _default_apply,
    allow_create: bool = True,
    on_delete: Callable[[Any], None] | None = None,
) -> APIRouter:
    router = APIRouter(prefix=f"/{path}", tags=[f"admin:{path}"])
    schema_update = make_update(schema_in)

    def get_or_404(db: Session, item_id: int):
        obj = db.get(model, item_id)
        if obj is None:
            raise HTTPException(404, "No encontrado")
        return obj

    def commit(db: Session, obj: Any):
        try:
            db.commit()
        except IntegrityError as e:
            db.rollback()
            raise HTTPException(409, f"Conflicto de datos: {e.orig}") from e
        db.refresh(obj)
        return obj

    @router.get("", response_model=list[schema_out])
    def list_items(db: Session = Depends(get_db)):
        stmt = select(model).order_by(*order_by, model.id)
        return db.scalars(stmt).all()

    @router.get("/{item_id}", response_model=schema_out)
    def get_item(item_id: int, db: Session = Depends(get_db)):
        return get_or_404(db, item_id)

    if allow_create:

        @router.post("", response_model=schema_out, status_code=201)
        def create_item(body: schema_in, db: Session = Depends(get_db)):  # type: ignore[valid-type]
            obj = model()
            apply(obj, body.model_dump(), db)
            db.add(obj)
            return commit(db, obj)

    @router.patch("/{item_id}", response_model=schema_out)
    def update_item(item_id: int, body: schema_update, db: Session = Depends(get_db)):  # type: ignore[valid-type]
        obj = get_or_404(db, item_id)
        apply(obj, body.model_dump(exclude_unset=True), db)
        return commit(db, obj)

    @router.delete("/{item_id}", status_code=204)
    def delete_item(item_id: int, db: Session = Depends(get_db)):
        obj = get_or_404(db, item_id)
        db.delete(obj)
        db.commit()
        if on_delete:
            on_delete(obj)

    return router
