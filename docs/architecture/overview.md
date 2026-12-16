# Arquitetura local

O navegador acessa Next.js na porta 3000. O servidor Next consulta GET /health no FastAPI na porta 8000 sem cache. SQLAlchemy e psycopg consultam PostgreSQL na porta 55432. A API responde 503 se a conexão, a revisão esperada ou o proprietário estiverem indisponíveis. Atualizar a revisão esperada junto com cada migração. Somente o processo Python e o banco precisam da senha.

A coleta da P0 permanece em comandos independentes. Não há worker, autenticação remota ou dados de currículos nesta entrega.
