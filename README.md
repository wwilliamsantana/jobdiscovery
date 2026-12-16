# Job Discovery

Projeto pessoal para encontrar vagas de tecnologia no Brasil e preparar currículos específicos. Em P0, medimos a qualidade das fontes antes de construir a aplicação.

Python 3.13.7, versão local testada. A prova de conceito usa apenas a biblioteca padrão, sem dependências externas. A partir da raiz, execute

```powershell
Set-Location apps/api
python -m unittest discover -s tests -v
```

Consulte o [roadmap](docs/product/roadmap.md).

Ainda em apps/api, execute `python -m discovery --pages 10 --review --export` para consultar os três quadros. Para limitar a um quadro, acrescente `--board ciandt`, `--board vtex` ou `--board napratica`. A revisão imprime amostras no terminal. A exportação substitui apenas output/metrics.json e output/metrics.csv com contagens e diagnósticos. Código 1 indica coleta parcial ou falha. Não há banco, expiração ou agendamento nesta fase.

[Relatório da primeira coleta](docs/integrations/poc-report.md)
