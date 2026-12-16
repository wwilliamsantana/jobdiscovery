"""Painel pessoal. Todas as leituras usam o catálogo local."""

import html
import json
import re
from typing import Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator
from sqlalchemy import text

from discovery.classify import FAMILIES, LEVELS, match
from .database import engine

Row = dict[str, Any]


def local(request: Request) -> None:
    if request.headers.get("x-job-discovery") != "local" or request.headers.get(
        "origin"
    ) not in (None, "http://127.0.0.1:3000", "http://localhost:3000"):
        raise HTTPException(403, "Acesso local necessário")


router = APIRouter(prefix="/api/v1", dependencies=[Depends(local)])
OWNER = "(SELECT id FROM users WHERE local_owner)"
CATALOG = f"""
WITH listings AS (
 SELECT job_id AS id, title, company, location, level, family, description,
        published_at, last_seen_at, url, apply_url, source
 FROM current_origins
 UNION ALL
 SELECT id,title,company,location,level,family,description,NULL,created_at,url,url,'manual'
 FROM manual_jobs WHERE owner_id={OWNER}
), ranked AS (
 SELECT *,row_number() OVER (PARTITION BY id ORDER BY
    description IS NULL,source='himalayas',source,url) AS priority
 FROM listings
), links AS (
 SELECT id,jsonb_agg(jsonb_build_object('source',source,'url',url,'apply',apply_url)
    ORDER BY priority) AS origins FROM ranked GROUP BY id
)
SELECT r.id,r.title,r.company,r.location,r.level,r.family,r.description,
r.published_at,r.last_seen_at,l.origins,
coalesce(s.saved,false) AS saved,coalesce(s.hidden,false) AS hidden
FROM ranked r JOIN links l ON r.id=l.id
LEFT JOIN job_preferences s ON s.job_id=r.id AND s.owner_id={OWNER}
WHERE priority=1
"""
SKILLS = [
    "Python",
    "SQL",
    "BigQuery",
    "Power BI",
    "Looker Studio",
    "JavaScript",
    "TypeScript",
    "React",
    "Node.js",
    "Angular",
    "Vue",
    "Java",
    "Spring",
    "C#",
    ".NET",
    "PHP",
    "Go",
    "Kotlin",
    "Swift",
    "Azure",
    "AWS",
    "GCP",
    "Docker",
    "Kubernetes",
    "PostgreSQL",
    "Excel",
    "Git",
    "Linux",
    "Salesforce",
    "Figma",
    "Spark",
    "Databricks",
    "Tableau",
    "R",
    "Ruby",
    "SAP",
    "C++",
]
PATTERNS = [
    (
        s,
        re.compile(
            r"(?<!\w)" + re.escape(s) + r"(?!\w)", 0 if s in ("Go", "R") else re.I
        ),
    )
    for s in SKILLS
]


def present(row: Row) -> Row:
    desc = (
        html.unescape(row["description"] or "")
        .replace("\xa0", " ")
        .replace("\u200b", "")
    )
    row["description"] = re.sub(r"[ \t]+", " ", desc).strip()
    row["title"] = row["title"].strip()
    content = row["title"] + " " + desc
    row["skills"] = [s for s, p in PATTERNS if p.search(content)]
    return row


@router.get("/jobs")
def jobs(offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=100)) -> Row:
    with engine().connect() as db:
        rows = (
            db.execute(
                text(
                    CATALOG
                    + """
        ORDER BY r.published_at DESC NULLS LAST,r.last_seen_at DESC,r.id
        LIMIT :limit OFFSET :offset"""
                ),
                {"limit": limit + 1, "offset": offset},
            )
            .mappings()
            .all()
        )
        return {
            "items": [present(dict(r)) for r in rows[:limit]],
            "next": offset + limit if len(rows) > limit else None,
        }


@router.get("/jobs/{job_id}")
def detail(job_id: UUID) -> Row:
    with engine().connect() as db:
        row = (
            db.execute(text(CATALOG + " AND r.id=:id"), {"id": job_id})
            .mappings()
            .first()
        )
        if not row:
            raise HTTPException(404, "Vaga indisponível")
        return present(dict(row))


class Preference(BaseModel):
    field: Literal["saved", "hidden"]
    value: bool


@router.put("/jobs/{job_id}/preference")
def change(job_id: UUID, body: Preference) -> Row:
    with engine().begin() as db:
        if not db.scalar(
            text(f"""SELECT EXISTS(SELECT FROM current_origins WHERE job_id=:id)
            OR EXISTS(SELECT FROM manual_jobs WHERE id=:id AND owner_id={OWNER})"""),
            {"id": job_id},
        ):
            raise HTTPException(404, "Vaga indisponível")
        field = body.field
        db.execute(
            text(f"""INSERT INTO job_preferences(owner_id,job_id,{field})
            VALUES({OWNER},:id,:value) ON CONFLICT(owner_id,job_id)
            DO UPDATE SET {field}=excluded.{field}"""),
            {"id": job_id, "value": body.value},
        )
        return body.model_dump()


class Search(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=70)
    filters: dict[str, str] = Field(max_length=16)

    @field_validator("filters")
    @classmethod
    def validate_filters(cls, v: dict[str, str]) -> dict[str, str]:
        if any(len(k) > 32 or len(val) > 200 for k, val in v.items()):
            raise ValueError("Filtro muito longo")
        return v


@router.get("/searches")
def searches() -> list[Row]:
    with engine().connect() as db:
        return [
            dict(r)
            for r in db.execute(
                text(f"""SELECT id,name,filters FROM saved_searches
           WHERE owner_id={OWNER} ORDER BY created_at DESC LIMIT 100""")
            ).mappings()
        ]


@router.post("/searches")
def store_search(body: Search) -> Row:
    with engine().begin() as db:
        row = (
            db.execute(
                text(f"""INSERT INTO saved_searches(owner_id,name,filters)
            VALUES({OWNER},:name,CAST(:filters AS jsonb))
            ON CONFLICT(owner_id,name) DO UPDATE SET filters=excluded.filters,created_at=now()
            RETURNING id,name,filters"""),
                {"name": body.name, "filters": json.dumps(body.filters)},
            )
            .mappings()
            .one()
        )
        return dict(row)


@router.delete("/searches/{search_id}")
def delete_search(search_id: UUID) -> Row:
    with engine().begin() as db:
        db.execute(
            text(f"DELETE FROM saved_searches WHERE owner_id={OWNER} AND id=:id"),
            {"id": search_id},
        )
    return {"ok": True}


class Manual(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=200)
    company: str = Field(min_length=1, max_length=150)
    location: str = Field(max_length=150, default="")
    description: str = Field(min_length=1, max_length=30000)
    url: HttpUrl | None = None


@router.post("/jobs/import")
def manual(body: Manual) -> Row:
    if body.url and (
        body.url.scheme != "https" or body.url.username or body.url.password
    ):
        raise HTTPException(422, "Informe um link HTTPS público sem credenciais")
    with engine().begin() as db:
        job_id = db.scalar(
            text(f"""INSERT INTO manual_jobs(owner_id,title,company,location,
            description,url,level,family) VALUES({OWNER},:title,:company,:location,
            :description,:url,:level,:family) RETURNING id"""),
            {
                **body.model_dump(mode="json"),
                "level": match(body.title, LEVELS),
                "family": match(body.title, FAMILIES),
            },
        )
    return {"id": job_id}
