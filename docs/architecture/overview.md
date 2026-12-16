# Arquitetura local

O navegador acessa Next.js na porta 3000. O servidor Next consulta GET /health no FastAPI na porta 8000 sem cache. SQLAlchemy e psycopg consultam PostgreSQL na porta 55432. A API responde 503 se a conexão, a revisão esperada ou o proprietário estiverem indisponíveis. Atualizar a revisão esperada junto com cada migração. Somente o processo Python e o banco precisam da senha.

A P2 reutiliza os conectores da P0 no [worker local](../decisions/0002-ingestion.md). O painel lê /api/v1/sources. Não há autenticação remota ou dados de currículos nesta entrega.
