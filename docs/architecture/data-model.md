# Banco na revisão 0001

users possui id UUID gerado pelo banco, local_owner booleano e created_at com fuso. A migração insere um proprietário. Um índice parcial impede outro registro com local_owner verdadeiro. alembic_version acompanha a revisão. A reversão que removeria identidades fica desabilitada. Faça backup antes de alterações.
