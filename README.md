# Job Discovery

Piloto local em português para encontrar vagas de tecnologia no Brasil. A P2 mantém o catálogo no PostgreSQL e mostra a situação da coleta de quatro fontes. O feed com filtros fica para a P3. Consulte o [roadmap](docs/product/roadmap.md), a [arquitetura](docs/architecture/overview.md) e a [decisão sobre o piloto](docs/decisions/0001-local.md).

## Instalação em ambiente novo

Use Python 3.13.7, Node 24 e Docker Compose v2. Execute na raiz em PowerShell. Para o primeiro uso gere a senha uma vez, sem sobrescrever um arquivo existente. Conserve a senha para o volume criado.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r apps/api/requirements.lock
npm.cmd ci --prefix apps/web
python -c "import secrets;open('.env','x').write('POSTGRES_PASSWORD='+secrets.token_hex(32))"
$env:POSTGRES_PASSWORD = (Get-Content .env | Where-Object { $_ -match '^POSTGRES_PASSWORD=' }) -replace '^POSTGRES_PASSWORD=', ''
docker compose up -d --wait db
```

## Banco já preparado neste computador

Sem Docker no ambiente de teste, usei PostgreSQL 17.12 do pacote @embedded-postgres/windows-x64@17.12.0-beta.19 em .local, fora do Git. Não inicie o Compose junto. Para reutilizar a instalação de teste na raiz, use o bloco abaixo em vez do anterior. O banco não inicia automaticamente com o Windows.

```powershell
$pg = '.local/node_modules/@embedded-postgres/windows-x64/native/bin/pg_ctl.exe'
& $pg -D .local/data status
if ($LASTEXITCODE -eq 3) { & $pg -D .local/data -l .local/postgres.log -o "-h 127.0.0.1 -p 55432" -w start }
$env:POSTGRES_PASSWORD = Get-Content .local/pgpass -Raw
```

## API e testes

No mesmo terminal, com a senha carregada, execute a partir da raiz.

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
Set-Location apps/api
& $py -m alembic upgrade head
& $py -m pytest -q
& $py -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Em outro terminal a partir da raiz, execute a interface sem carregar a senha.

```powershell
Set-Location apps/web
npm.cmd run build
npm.cmd run check
npm.cmd start
```

Abra [o painel](http://127.0.0.1:3000) e [a API](http://127.0.0.1:8000/health). Para encerrar, use Ctrl+C nos terminais. Na raiz, execute `docker compose stop db` com a configuração do Compose ou `& $pg -D .local/data -w stop` no terminal do banco local. Não exponha esses serviços à rede.

## Motor de coleta da P2

Em um terceiro terminal, na raiz, carregue a mesma variável POSTGRES_PASSWORD do terminal da API. Para o PostgreSQL já preparado neste computador, execute

```powershell
$env:POSTGRES_PASSWORD = Get-Content .local/pgpass -Raw
$py = (Resolve-Path .venv/Scripts/python.exe).Path
Set-Location apps/api
& $py -m app.worker
```

Com Compose, substitua a primeira linha pelo comando que carrega a senha do .env. O worker inicia uma coleta quando a agenda vence. Deixe o processo e o banco ligados. Ctrl+C encerra o processo. A opção --once solicita uma única execução respeitando as travas. Os valores opcionais INGESTION_INTERVAL_MINUTES (60) e MANUAL_REFRESH_COOLDOWN_SECONDS (300) são variáveis de ambiente do worker e da API.

Use **Atualizar vagas** em [Job Discovery](http://127.0.0.1:3000). A interface acompanha a fila. Sem worker os pedidos ficam pendentes. [GET /api/v1/sources](http://127.0.0.1:8000/api/v1/sources) informa totais, agendamento e métricas. POST /api/v1/sync-runs usa o cabeçalho X-Job-Discovery com valor local e devolve 202 com o identificador ou 429 com Retry-After. GET /api/v1/sync-runs/{id} acompanha a execução.

[Resultados medidos](docs/integrations/p2.md) e [decisões de coleta](docs/decisions/0002-ingestion.md).

## Consultas da P0

A partir de apps/api, com a instalação acima, use o Python do ambiente virtual. Os comandos de coleta em si usam a biblioteca padrão.

Execute `python -m discovery --pages 10 --review --export` para consultar os 20 quadros. Para limitar a um quadro, acrescente `--board ciandt` ou consulte as opções com `python -m discovery --help`. A revisão imprime amostras no terminal. A exportação substitui apenas output/metrics.json e output/metrics.csv com contagens e diagnósticos. Código 1 indica coleta parcial ou falha. Os comandos da PoC não gravam no banco.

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

## Painel da P3

Abra [Explorar vagas](http://127.0.0.1:3000/) para consultar todo o catálogo ativo. A API entrega até 100 itens por página e o painel reúne as páginas antes de aplicar filtros. Selecione uma vaga para consultar as origens e abrir a candidatura. Favoritos, ocultação, importações por descrição e buscas salvas usam o proprietário local no PostgreSQL. O filtro de remuneração procura valores no texto disponível. A ausência de descrição é sinalizada nos detalhes.
Revisão móvel: em apps/web, execute `node tests/mobile.mjs` com o painel e a API ativos. Configure CHROMIUM_PATH para o executável local do Chromium. O teste compara os filtros com o catálogo, abre a vaga e verifica o retorno à lista em 320 e 390 px.

## Editor de currículos

No painel, abra os detalhes da vaga e selecione **Preparar currículo**. Comece em branco ou use uma versão de outro currículo já salvo como base. Edite as seções e confira a prévia. **Salvar versão** grava o texto no PostgreSQL local. **Meus currículos** permite retomar a edição, inclusive após a saída da vaga do catálogo.

Use **Imprimir / PDF** e escolha o destino PDF no navegador. Desative cabeçalhos e rodapés na impressão se o navegador acrescentar a URL. A página imprime apenas as seções preenchidas. A importação de arquivos, a exportação DOCX e as sugestões de IA continuam no backlog. Após atualizar o projeto, aplique a migration com o comando Alembic da seção de instalação e reinicie a API e o painel.
