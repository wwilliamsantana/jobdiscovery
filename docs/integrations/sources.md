# Fontes consultadas em 16/12/2026

- [Lever Postings](https://github.com/lever/postings-api) documenta acesso de terceiros a anúncios publicados. [CI&T](https://jobs.lever.co/ciandt) usa ciandt. GET público por site, skip/limit, título, localização, texto simples, ID e link.
- [Greenhouse Job Board](https://docs.greenhouse.io/job-board.html) documenta GET público por quadro. [VTEX](https://job-boards.greenhouse.io/vtex) e [Na Prática](https://job-boards.greenhouse.io/napratica) usam vtex e napratica. Lista com content=true, ID, título, localização, HTML e link. Só verificamos presença do conteúdo.
- [Adzuna](https://developer.adzuna.com/docs/terms_of_service) permite busca pessoal com cadastro e chave. Inativa. Conferir cota da conta, atribuição, cobertura brasileira e condições de retenção antes de integrar.

## Quadros da rodada ampliada

- [inter](https://job-boards.greenhouse.io/inter)
- [gympass](https://job-boards.greenhouse.io/gympass)
- [quintoandar](https://job-boards.greenhouse.io/quintoandar)
- [marketdata](https://job-boards.greenhouse.io/marketdata)
- [pagarme](https://job-boards.greenhouse.io/pagarme)
- [zippi](https://jobs.lever.co/zippi)
- [sezzle](https://job-boards.greenhouse.io/sezzle)
- [sezzleinternships](https://job-boards.greenhouse.io/sezzleinternships)
- [c6bank](https://job-boards.greenhouse.io/c6bank)
- [xpinc](https://job-boards.greenhouse.io/xpinc)
- [rdstation](https://job-boards.greenhouse.io/rdstation)
- [arcoeducacao](https://job-boards.greenhouse.io/arcoeducacao)
- [elo](https://job-boards.greenhouse.io/elo)
- [ilia](https://job-boards.greenhouse.io/ilia)
- [estagio_agibank_2026](https://job-boards.greenhouse.io/estagio_agibank_2026)
- [vmlenterprisesolutions](https://job-boards.greenhouse.io/vmlenterprisesolutions)
- [coderio](https://jobs.lever.co/coderio)
- [napratica](https://job-boards.greenhouse.io/napratica)
- [ciandt](https://jobs.lever.co/ciandt)
- [vtex](https://job-boards.greenhouse.io/vtex)

Para Lever e Greenhouse, fizemos consultas manuais via CLI sem chave ou contratação. Não identificamos cota GET garantida nem autorização ampla para arquivar ou redistribuir anúncios. Uso restrito à medição pontual em memória. Sem agendamento. Intervalo de uma hora ainda depende de validação. HTTP 429 interrompe o quadro. Sem requisições de candidatura.
