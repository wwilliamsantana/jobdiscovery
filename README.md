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
