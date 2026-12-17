"""Editor manual do proprietário local."""

import json
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from .database import engine
from .jobs import CATALOG, OWNER, Row, local

router = APIRouter(prefix="/api/v1/resumes", dependencies=[Depends(local)])
Section = Annotated[str, Field(max_length=10000)]


class Content(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: Section = ""
    contact: Section = ""
    summary: Section = ""
    experience: Section = ""
    education: Section = ""
    projects: Section = ""
    skills: Section = ""
    languages: Section = ""


class BaseReference(BaseModel):
    job_id: UUID
    version: int = Field(ge=1)


class Edit(BaseModel):
    base: BaseReference | None = None
    content: Content
    version: int = Field(ge=0)


LATEST = f"""SELECT version,snapshot,content FROM resume_versions
    WHERE owner_id={OWNER} AND job_id=:id ORDER BY version DESC LIMIT 1"""


@router.get("")
def index() -> list[Row]:
    with engine().connect() as db:
        rows = db.execute(
            text(f"""SELECT DISTINCT ON(job_id) job_id,version,
            snapshot->>'title' AS title,snapshot->>'company' AS company
            FROM resume_versions WHERE owner_id={OWNER}
            ORDER BY job_id,version DESC""")
        ).mappings()
        return [dict(row) for row in rows]


@router.get("/{job_id}")
def draft(job_id: UUID) -> Row:
    with engine().connect() as db:
        stored = db.execute(text(LATEST), {"id": job_id}).mappings().first()
        if stored:
            return dict(stored)
        job = (
            db.execute(text(CATALOG + " AND r.id=:id"), {"id": job_id})
            .mappings()
            .first()
        )
        if not job:
            raise HTTPException(404, "Vaga indisponível")
        snapshot = {k: job[k] for k in ("title", "company", "description", "origins")}
        return dict(version=0, snapshot=snapshot, content=Content().model_dump())


@router.get("/{job_id}/versions/{version}")
def read_version(job_id: UUID, version: int) -> Row:
    with engine().connect() as db:
        row = (
            db.execute(
                text(f"""SELECT content FROM resume_versions
            WHERE owner_id={OWNER} AND job_id=:id AND version=:version"""),
                {"id": job_id, "version": version},
            )
            .mappings()
            .first()
        )
        if not row:
            raise HTTPException(404, "Versão indisponível")
        return dict(row)


@router.put("/{job_id}")
def save(job_id: UUID, edit: Edit) -> Row:
    if not any(edit.content.model_dump().values()):
        raise HTTPException(422, "Preencha pelo menos um campo")
    current = draft(job_id)
    if current["version"] != edit.version:
        raise HTTPException(409, "Existe uma versão mais recente")
    if edit.base and edit.version == 0:
        read_version(edit.base.job_id, edit.base.version)
        current["snapshot"]["base"] = edit.base.model_dump(mode="json")
    params = dict(
        id=job_id,
        version=edit.version + 1,
        snapshot=json.dumps(current["snapshot"]),
        content=edit.content.model_dump_json(),
    )
    try:
        with engine().begin() as db:
            db.execute(
                text(f"""INSERT INTO resume_versions(owner_id,job_id,version,snapshot,content)
                VALUES({OWNER},:id,:version,CAST(:snapshot AS jsonb),CAST(:content AS jsonb))"""),
                params,
            )
    except IntegrityError as exc:
        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise HTTPException(409, "Existe uma versão mais recente") from exc
        raise
    return {"version": params["version"]}
