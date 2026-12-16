# Auditoria de qualidade em 16/12/2026

**P0 em aberto.** Há evidência de conteúdo suficiente em grande parte da amostra. A meta de 100% dos links utilizáveis permanece pendente. A consulta de um anúncio na API confirma dados do portal, sem garantir a abertura da página ou a disponibilidade do formulário de candidatura.

## Primeira medição

[Dados agregados antes de ajustar os pares da Sezzle e os endereços do Inter](quality-2026-12-16.json). A classificação usa título e localização. Descontamos repetições de ID dentro da fonte antes de contar os anúncios.

| Fonte | TI Brasil | Estágio | Trainee | Júnior | Descrição com conteúdo mínimo entre as iniciais | Página confirmada entre as iniciais |
|---|---:|---:|---:|---:|---:|---:|
| [Vagas via Joonow](https://www.joonow.com/) | 102 | 38 | 4 | 25 | 66 de 67 | 0 de 67 |
| [Vagas via Himalayas](https://himalayas.app/) | 33 | 3 | 1 | 18 | 22 de 22 | 0 de 22 |
| Greenhouse | 114 | 1 | 0 | 5 | 6 de 6 | 6 de 6 |
| Lever | 28 | 0 | 0 | 0 | — | — |
| Total | 277 | 42 | 5 | 48 | 94 de 95 | 6 de 95 |

A Joonow apresentou seis repetições de ID e três consultas com páginas adicionais. Os 95 anúncios de entrada tinham descrição. Uma ficou abaixo do mínimo. O teste exige pelo menos 200 caracteres e 30 palavras distintas após remover tags, scripts e estilos. Não atesta clareza, correspondência profissional ou licença de armazenamento.

## Links e consultas complementares

- 83 páginas Greenhouse retornaram HTML com título esperado. As 31 URLs inicialmente não verificadas incluíam o formato antigo do Inter. Na nova medição do Inter, 30 anúncios passaram no filtro e todos abriram com o título esperado. Não presumir que sejam exatamente os 31 registros anteriores.
- A primeira tentativa de página em cada uma das outras três fontes retornou 403. As demais ficaram sem teste de página. Isso não comprova expiração. A auditoria passou a desativar novas tentativas de navegação nesses três portais.
- [Detalhes em outra rodada](details-2026-12-16.json). Na Himalayas, os 33 detalhes conferiram, 22 de entrada. Na Lever, a nova busca encontrou 29 detalhes compatíveis, dos quais 28 passaram no critério de descrição. Não somar contagens de momentos distintos.
- Na primeira rodada, 35 anúncios da Joonow ficaram sem consulta de detalhe porque não tinham nível inicial explícito. Na [consulta complementar](remaining-2026-12-16.json), os 35 anúncios fora do nível inicial passaram no teste de conteúdo.

## Conferência de duplicatas

A primeira medição encontrou seis grupos de empresa e título semelhantes entre fontes. Em nova consulta à Greenhouse e à Himalayas, dois pares de engenharia júnior da Sezzle apresentaram o mesmo título, empresa e indicação de Brasil, com semelhança de 99,5% e 99,6% nos textos. A variante que exige contabilidade permaneceu separada da vaga geral, apesar de 88,4% de texto comum. A versão LATAM também permaneceu separada. Dois anúncios da CI&T com referência 32666 e títulos distintos foram mantidos para revisão.

O agrupamento conserva todas as origens em memória. Usa ID por fonte e quadro, URL canônica ou texto longo idêntico com empresa, título e local. A regra aproximada exige título e empresa iguais, quadro remoto brasileiro da Greenhouse e anúncio na Himalayas elegível ao Brasil, indicação explícita de Brasil no título, 250 a 3.000 palavras e semelhança mínima de 99% pela comparação de sequências. Trata-se de um critério conservador da amostra. Ainda pode haver duplicatas residuais ou fusões indevidas.

A [medição final das listagens](listings-2026-12-16.json) agrupou dois pares entre fontes e passou de 277 para 275 registros. Restaram 93 anúncios de entrada (42 estágios, 5 trainees, 46 júnior) e quatro grupos para revisão entre fontes. O modo de listagem não consulta páginas ou detalhes. Seus campos de descrição não substituem os resultados da auditoria.

[Comandos de execução](../../README.md) e [regras das fontes](sources.md). Nenhum currículo, anúncio integral ou formulário de candidatura foi gravado no projeto.
