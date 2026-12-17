# Banco na revisão 0001

users possui id UUID gerado pelo banco, local_owner booleano e created_at com fuso. A migração insere um proprietário. Um índice parcial impede outro registro com local_owner verdadeiro. alembic_version acompanha a revisão. A reversão que removeria identidades fica desabilitada. Faça backup antes de alterações.

## Catálogo na revisão 0002

jobs identifica o grupo deduplicado. job_sources possui uma chave por fonte e identificador externo, incluindo o quadro nas APIs corporativas. A tabela guarda conteúdo atual, origem, link, datas e estado. job_versions registra o hash a cada mudança. current_origins expõe registros ativos dentro da janela de validade. Uma ausência em quadro completo gera estado desconhecido e a segunda encerra a origem. Falhas e buscas parciais não incrementam as ausências. Um grupo permanece disponível enquanto tiver uma origem ativa.

sources controla ativação, intervalo e próxima tentativa após erros. Os quadros permitidos ficam em discovery/sources.py. sync_runs e sync_source_results registram o ciclo e os resultados por fonte. worker_state armazena o último sinal e o horário previsto.

## Currículos manuais

`resume_versions` guarda uma linha por proprietário, vaga e número de versão. Cada linha contém as seções do documento e o snapshot da vaga obtido do catálogo na primeira gravação. Quando há base, o snapshot identifica a vaga e a versão de origem. A chave primária impede gravações concorrentes com a mesma versão. O currículo pode ser reaberto pelo índice pessoal quando a vaga expira.
