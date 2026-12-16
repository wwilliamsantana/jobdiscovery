# Job Discovery

Projeto pessoal para encontrar vagas de tecnologia no Brasil e preparar currículos específicos. Em P0, medimos a qualidade das fontes antes de construir a aplicação.

Python 3.13.7, versão local testada. A prova de conceito usa apenas a biblioteca padrão, sem dependências externas. A partir da raiz, execute

```powershell
Set-Location apps/api
python -m unittest discover -s tests -v
```

Consulte o [roadmap](docs/product/roadmap.md).

Ainda em apps/api, execute `python -m discovery --pages 10 --review --export` para consultar os 20 quadros. Para limitar a um quadro, acrescente `--board ciandt` ou consulte as opções com `python -m discovery --help`. A revisão imprime amostras no terminal. A exportação substitui apenas output/metrics.json e output/metrics.csv com contagens e diagnósticos. Código 1 indica coleta parcial ou falha. Não há banco, expiração ou agendamento nesta fase.

A coleta atual funciona sem credenciais. Na P0, selecionar fontes que dispensem cartão de crédito.

[Relatório das coletas](docs/integrations/poc-report.md)

## Busca simples de estágio, trainee e júnior

Em apps/api, execute `python -m discovery.entry --review`. Sem cadastro, cartão ou instalação adicional. Para uma única fonte, acrescente `--source joonow` ou `--source himalayas`. A revisão exibe nível, empresa, título e links de anúncio e candidatura. A opção `--export` grava somente métricas em output/entry.json. A amostra tem limite de páginas. Erros ou registros inválidos retornam código 1.

## Auditoria das quatro fontes

Execute em apps/api, uma vez por vez, com acesso à internet.

```powershell
python -m discovery.quality
python -m discovery.details
```

O primeiro comando mede anúncios de TI no Brasil e o subconjunto de entrada. Consulta as descrições da Joonow com espaçamento de 6,4 s e pode levar mais de 12 minutos. Após a recusa de acesso direto em três portais, apenas a Greenhouse tem verificação de página habilitada. Os demais usam as APIs. São verificados apenas endereços HTTPS de anúncios em caminhos conhecidos. Redirecionamentos ficam bloqueados, exceto a migração exata entre os dois domínios da Greenhouse. HTTP 403, 429 ou 503 suspende as verificações de páginas desse portal. O segundo comando confere anúncios nas APIs oficiais da Himalayas e da Lever de forma independente.

Os arquivos output/quality.json e output/details.json são substituídos a cada execução. O código de saída indica erros técnicos de coleta, não aprovação da P0. Confira também partial_queries, pages e as descrições. Não some rodadas diferentes. Para uma conferência rápida da deduplicação, use `python -m discovery.quality --listings-only`. A saída output/listings.json cobre apenas listagens. Campos ausentes nessa modalidade não indicam falha da página ou da descrição detalhada. A opção --remaining-joonow serve somente para complementar uma amostra anterior restrita a descrições de nível inicial. A execução padrão já consulta todos os níveis.

A atribuição e os limites estão no [registro de fontes](docs/integrations/sources.md).

## Viabilidade e conferência de links

Em apps/api, execute `python -m discovery.links` para gerar output/links.csv com hashes por URL. O comando verifica as páginas da Greenhouse e consulta apenas as listagens nas outras três fontes. A coluna browser do [registro de viabilidade](docs/integrations/viability.md) foi acrescentada após a revisão visual. Nenhum resultado de navegador é inferido pelo comando.
