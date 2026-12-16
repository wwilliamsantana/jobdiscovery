# P0 em 16/12/2026

Consultar a [avaliação de viabilidade](viability.md) e a [auditoria de qualidade](quality.md). P0 em aberto.

## Rodada ampliada

[Resultados por quadro](metrics-2026-12-16.csv). 20 quadros completos em duas plataformas. Dos 1.000 anúncios, 144 passaram pelos filtros de TI e Brasil. Houve 143 descrições presentes e 144 links com estrutura válida. Sem IDs repetidos ou pares de título e localização idênticos dentro de um quadro. A contagem não elimina republicações entre quadros ou variações de título.

Cinco anúncios júnior, um estágio e nenhum trainee identificado. Nível desconhecido em 41. A revisão das exclusões recuperou Analytics e Projetos em Tecnologia. Mantivemos bancos genéricos e títulos ambíguos de marketing fora da contagem.

As seis páginas de entrada abriram na verificação manual. Nenhuma candidatura enviada. A XP restringe a vaga a pessoas com deficiência. Uma das vagas da Sezzle exige experiência contábil. A meta de 30 vagas iniciais segue pendente, assim como a validação de todos os links, retenção, custos e frequência. Priorizar fontes específicas de estágio e trainee sem exigência de cartão de crédito. Não avançar para P1.

## Primeira rodada

**Decisão de manter a P0 em aberto.** Execução real às 13h05 UTC, uma página por quadro, sem erros. Cada quadro representa uma empresa distinta.

| Quadro | Brutas | TI Brasil por ID | Iniciais | Nível desconhecido | Segundos |
|---|---:|---:|---:|---:|---:|
| Lever · CI&T | 74 | 27 | 0 | 8 | 6,87 |
| Greenhouse · VTEX | 25 | 6 | 0 | 2 | 0,72 |
| Greenhouse · Na Prática | 5 | 1 | 1 | 0 | 0,56 |

34 IDs de 104 anúncios, frente às metas de 100 oportunidades únicas e 30 iniciais. Nenhuma localização ausente. 34 campos de descrição preenchidos e 34 URLs com HTTPS, domínio esperado e ID. O [estágio em São Paulo](https://job-boards.greenhouse.io/napratica/jobs/6098153004) abriu. Duas páginas da CI&T ficaram inacessíveis na ferramenta de pesquisa. As demais não foram abertas. Usabilidade integral e permissão de reutilizar 80% das descrições pendentes.

Amostra de revisão de seis títulos e links de CI&T e VTEX. Zero fusões por ID ou URL e zero pares de título e local idênticos. Dois IDs da CI&T trazem a referência 32666 em títulos diferentes de dados AWS. Possível duplicidade residual mantida até confirmar equivalência. Sem fusões para avaliar falso positivo.

Classificação por título e local, com lista parcial de cidades e cargos. Pode perder vagas ou incluir falsos positivos. Não infere experiência pela descrição. Não houve cobrança observada. Ver [condições](sources.md) e [comandos](../../README.md).

Priorizar programas de entrada e mais quadros com vagas brasileiras. Repetir a medição e revisar links, duplicatas, retenção e frequência antes da P1.

## Amostra de entrada em 16/12/2026

[Métricas](entry-2026-12-16.json). Consulta separada dos 20 quadros, sem somar os resultados históricos.

| Fonte | Brutas | TI | Estágio | Trainee | Júnior | Descrições de entrada |
|---|---:|---:|---:|---:|---:|---:|
| [Vagas via Joonow](https://www.joonow.com/) | 192 | 102 | 38 | 4 | 25 | 0 |
| [Vagas via Himalayas](https://himalayas.app/) | 75 | 33 | 3 | 1 | 18 | 22 |

Joonow retornou mais páginas em três das quatro buscas (software, dados, desenvolvedor e trainee). Sete IDs repetidos removidos. A listagem não inclui descrição. Himalayas retornou quatro páginas. Sem erros nas duas consultas. Ver [condições](sources.md).

89 anúncios com sinal de entrada no título e URLs em formato esperado. Não houve abertura individual de todos os links. A revisão revelou sobreposição provável entre fontes, inclusive na Sezzle, e títulos ambíguos de dados. Não presumir 89 vagas únicas. P0 em aberto até verificar pertinência, duplicidade, links, descrições e frequência. Priorizar consultas simples sem cartão.
