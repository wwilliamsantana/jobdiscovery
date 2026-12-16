# Fontes consultadas em 16/12/2026

- [Lever Postings](https://github.com/lever/postings-api) documenta acesso de terceiros a anúncios publicados. [CI&T](https://jobs.lever.co/ciandt) usa ciandt. GET público por site, skip/limit, título, localização, texto simples, ID e link.
- [Greenhouse Job Board](https://docs.greenhouse.io/job-board.html) documenta GET público por quadro. [VTEX](https://job-boards.greenhouse.io/vtex) e [Na Prática](https://job-boards.greenhouse.io/napratica) usam vtex e napratica. Lista com content=true, ID, título, localização, HTML e link. Só verificamos presença do conteúdo.

## Decisão de 16/12/2026

Adzuna descartada a pedido do proprietário porque o cadastro solicitou cartão de crédito. Nenhum conector foi ativado. Priorizar fontes públicas sem essa exigência.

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

## Buscas pessoais sem chave em 16/12/2026

- [Vagas via Joonow](https://www.joonow.com/). [API](https://www.joonow.com/pt-br/desenvolvedores) e [termos](https://www.joonow.com/pt-br/termos-da-api). Limite publicado de 10 consultas por minuto por IP sem chave. Uma página de até 50 por termo, com intervalo de 7 segundos. Preservar url e applyUrl, atribuir junto aos resultados e atualizar em até 24 h se houver retenção. Proibidas cópia, revenda e criação de serviço concorrente. Uso limitado à avaliação pessoal.
- [Vagas via Himalayas](https://himalayas.app/). [API](https://himalayas.app/docs/remote-jobs-api) com cota pública compartilhada. Até quatro páginas de 20 para software remoto, nível de entrada, Brasil explícito. Manter atribuição e link.
- As duas consultas funcionaram sem cadastro ou cartão. Execução manual, sem agendamento ou retenção de anúncios. Em HTTP 429 interromper a fonte e aguardar o intervalo indicado antes de repetir.

## Auditoria de qualidade em 16/12/2026

- [Vagas via Joonow](https://www.joonow.com/). Detalhes pelo GET /api/v1/jobs/{id} documentado na [API](https://www.joonow.com/pt-br/desenvolvedores). O [robots.txt](https://www.joonow.com/robots.txt) exclui /go/ da navegação automatizada. Não testar esse destino de candidatura.
- [Vagas via Himalayas](https://himalayas.app/). [Detalhes por empresa e vaga](https://himalayas.app/docs/remote-jobs-api). Conferir guid e applicationLink na listagem, sem abrir formulários.
- [Lever](https://github.com/lever/postings-api) expõe o anúncio individual por site e ID. [Greenhouse](https://docs.greenhouse.io/job-board.html) expõe o conteúdo do quadro. Não usar a API como evidência de que a página pública abriu.
- As verificações de páginas e APIs são independentes e manuais pelo CLI. Não repetir quando houver restrição de acesso ao domínio. Sem cópia permanente dos anúncios, envio de dados pessoais ou submissão de candidatura.
