# Fontes consultadas em 16/12/2026

- [Lever Postings](https://github.com/lever/postings-api) documenta acesso de terceiros a anúncios publicados. [CI&T](https://jobs.lever.co/ciandt) usa ciandt. GET público por site, skip/limit, título, localização, texto simples, ID e link.
- [Greenhouse Job Board](https://docs.greenhouse.io/job-board.html) documenta GET público por quadro. [VTEX](https://job-boards.greenhouse.io/vtex) e [Na Prática](https://job-boards.greenhouse.io/napratica) usam vtex e napratica. Lista com content=true, ID, título, localização, HTML e link. Só verificamos presença do conteúdo.
- [Adzuna](https://developer.adzuna.com/docs/terms_of_service) permite busca pessoal com cadastro e chave. Inativa. Conferir cota da conta, atribuição, cobertura brasileira e condições de retenção antes de integrar.

Para Lever e Greenhouse, fizemos consultas manuais via CLI sem chave ou contratação. Não identificamos cota GET garantida nem autorização ampla para arquivar ou redistribuir anúncios. Uso restrito à medição pontual em memória. Sem agendamento. Intervalo de uma hora ainda depende de validação. HTTP 429 interrompe o quadro. Sem requisições de candidatura.
