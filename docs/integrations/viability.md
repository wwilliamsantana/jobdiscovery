# Viabilidade do Job Discovery · 16/12/2026

**Recomendação de piloto pessoal condicionado.** A coleta gratuita consegue oferecer volume para uso pessoal. A P0 continua em aberto pelo critério de 100% dos links e pela validação de frequência sustentável. Nenhuma fase de aplicação iniciada. Não há autorização para transformar os resultados em catálogo público.

## Evidência de abertura

Foram 277 URLs em 275 grupos após deduplicação. A Greenhouse confirmou 113 de 113 URLs. No navegador foram cinco confirmações, uma já contada na Greenhouse. Há pelo menos uma página confirmada em 117 de 275 grupos (42,5%). Dos 93 grupos de entrada, oito têm página confirmada (um estágio, um trainee e seis júnior). Os outros 158 grupos, incluindo 85 de entrada, permanecem sem comprovação. O recorte não é aleatório. Não interpretar a cobertura como taxa de funcionamento dos portais.

[Registro por URL](links-2026-12-16.csv). Cada linha guarda o SHA-256 da URL original em UTF-8, a fonte, o grupo e o nível. O hash permite confrontar um endereço conhecido sem guardar o conteúdo e não constitui prova independente de HTTP. O campo page registra a verificação automática. O campo browser registra a inspeção visual da amostra. O horário é o de encerramento da coleta. matched exige HTTP 200 e título compatível no HTML para o teste automatizado. No navegador, confirmei o cargo e a ação de candidatura. unchecked indica ausência de teste. challenge indica uma tela intermediária. Nenhum formulário foi enviado. Não se verificou o fluxo após clicar em candidatar.

### Amostra reproduzível no navegador

- [Vagas via Joonow](https://www.joonow.com/). [Trainee em desenvolvimento](https://www.joonow.com/pt-br/vaga/desenvolvedor-de-software-trainee-belo-horizonte-mg-9zczkr3wvd) e [engenharia de software júnior](https://www.joonow.com/pt-br/vaga/engenheiro-de-software-junior-sao-jose-dos-campos-sp-5k14bt7hpc) abriram com opção de candidatura. O primeiro anúncio indicava conta gratuita para seguir até a empresa.
- [Zippi](https://jobs.lever.co/zippi/e687c43a-e6ee-4369-92b4-abe2c599a514) e [Coderio](https://jobs.lever.co/coderio/5105033f-d0b9-4190-8ab1-a9ee07d10475) mostraram cargo e ação de candidatura na Lever.
- [Estágio em dados e BI](https://job-boards.greenhouse.io/napratica/jobs/6098153004) abriu na Greenhouse. A checagem visual complementa o teste HTTP da mesma URL.
- [Vagas via Himalayas](https://himalayas.app/). A [vaga da Canonical](https://himalayas.app/companies/canonical/jobs/junior-software-developer-observability-9517049738) ficou na verificação intermediária e não foi considerada confirmada.

## Decisão operacional

1. Manter Greenhouse como fonte de páginas verificáveis. Separar links confirmados dos disponíveis apenas por API. Um erro de acesso não encerra uma vaga.
2. Manter Lever, Himalayas e Joonow como fontes auxiliares de descoberta pessoal. Para o piloto, propor que a pessoa abra o anúncio original e registre se ele abriu corretamente. Medir falhas por portal. Essa mudança no critério de aceite depende de decisão do proprietário.
3. A [Joonow](https://www.joonow.com/pt-br/desenvolvedores) admite 10 chamadas por minuto por IP sem chave. Uma carga de 4 buscas e 102 detalhes exige pelo menos 10 minutos a esse ritmo. Buscar detalhes sob demanda e respeitar os [termos de atualização, atribuição e concorrência](https://www.joonow.com/pt-br/termos-da-api). Não replicar a base.
4. Na [Himalayas](https://himalayas.app/docs/remote-jobs-api), a busca pode ter cache de uma hora. Propor intervalo mínimo de uma hora e suspender em caso de limitação. Antes de automatizar qualquer fonte, medir variação de disponibilidade e confirmar políticas de retenção e frequência.
5. Não houve contratação ou cobrança de API durante a avaliação. O custo de operação contínua e eventual hospedagem permanece sem validação.

A [auditoria anterior](quality.md) mede descrições em outra rodada. Não transferir os percentuais daquela rodada para estes endereços. O registro atual é uma amostra limitada e não uma garantia futura de disponibilidade.
