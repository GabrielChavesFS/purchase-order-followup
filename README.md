# Automação de Aprovação de Ordens de Compra

Uma ordem de compra pode permanecer sem autorização depois de passar por diferentes áreas. A situação geral da ordem nem sempre indica em qual etapa o processo parou ou quem está designado para a próxima ação.

## Objetivo

Desenvolvi uma automação para consolidar ordens e registros de aprovação, identificar pendências por etapa e encaminhar informações para acompanhamento. As decisões de aprovação continuam com as pessoas autorizadas.

## Principais funcionalidades

- Consolidar os dados da ordem e os eventos de aprovação para identificar a etapa que requer atenção.
- Calcular a antiguidade em dias úteis e preparar resumos e rankings por etapa.
- Distinguir responsável pelo contrato, autor de aprovação anterior e responsável pela ação atual quando há atribuição comprovada.
- Separar divergências para revisão e manter histórico para rastrear a classificação.

## Fluxo de funcionamento

```mermaid
flowchart TD
    A[Ordens e registros de aprovação] --> B[Consolidar eventos e validar sequência]
    B --> C[Identificar etapa e antiguidade]
    C --> D[Preparar acompanhamento por etapa]
    B --> E[Separar divergências para revisão]
```

## Exemplos de classificação

| Ordem fictícia | Evidência | Triagem |
| --- | --- | --- |
| 58361 | Revisão aberta com atribuição em Compras | Aguarda Compras |
| 58362 | Compras aprovou e a próxima ação foi atribuída à Gerência | Aguarda Gerência |
| 58363 | Compras e Gerência aprovaram e há atribuição à Diretoria | Aguarda Diretoria |
| 58364 | Nova revisão após aprovação anterior em Compras | Reaberta e novamente em Compras |
| 58365 | Aprovação gerencial sem evidência da etapa anterior | Em revisão |

## Prévia do acompanhamento

Prévia gerencial com resumos por período, quatro indicadores de tempo, comparativo semanal e rankings por etapa.

![Resumo gerencial fictício com indicadores de tempo, comparativo semanal e rankings por etapa](docs/acompanhamento.png)

## Resultado corporativo

**28% de redução nas ordens de compra não autorizadas.**

O resultado compara dois cortes do estoque de pendências elegíveis. Foi obtido com o apoio da automação e a atuação das áreas responsáveis.

## Tecnologias e aplicações

| Tecnologia | Aplicação na solução profissional |
| --- | --- |
| Python e pandas | Consolidação de ordens, etapas e indicadores |
| HTML e planilhas | Resumos de acompanhamento e relatórios detalhados |
| SQLite | Histórico das execuções e das etapas |
| Outlook e pywin32 | Comunicação de acompanhamento no ambiente corporativo |

## Implementação demonstrativa

A amostra usa apenas Python, CSV fictício e HTML local. Cada evento informa sua revisão. A revisão mais recente reinicia a classificação, e os eventos da revisão anterior são preservados na entrada. A primeira etapa sem aprovação é tratada como pendente quando existe uma atribuição inequívoca. A antiguidade conta de segunda a sexta, excluindo o dia de entrada na etapa, sem calendário de feriados. A execução não envia mensagens nem aprova ordens.

Com Python 3.10 ou superior, a partir da raiz do repositório:

```sh
python followup.py exemplos previa.html --referencia 2026-08-12
python -m unittest discover -s tests -v
```

Veja o [HTML de exemplo](exemplos/acompanhamento.html).

Os comandos anteriores executam ou testam a amostra simplificada. A evidência visual completa usa dados sintéticos próprios. Para regenerar o HTML da imagem, execute na raiz do repositório:

```sh
python evidencia_email.py
```
