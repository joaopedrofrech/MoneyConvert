# Matriz de Requisitos Funcionais

| Requisito | Status | Evidencia no projeto |
| --- | --- | --- |
| RF01 - Conversao de moedas | Cumprido | `CurrencyConverter.convert` e botao Converter |
| RF02 - Moeda de origem | Cumprido | Seletor Origem |
| RF03 - Moeda de destino | Cumprido | Seletor Destino |
| RF04 - Entrada de valor | Cumprido | Campo Valor |
| RF05 - Exibicao do resultado | Cumprido | Area de resultado da conversao |
| RF06 - Atualizacao automatica das taxas | Cumprido | Consulta API online e atualizacao periodica do grafico |
| RF07 - Multiplas moedas | Cumprido | BRL, USD, EUR, GBP, JPY, CAD e lista ampliada da API |
| RF08 - Interface grafica | Cumprido | Interface desktop Tkinter |
| RF09 - Validacao de dados | Cumprido | `parse_amount` e `validate_currency_pair` |
| RF10 - Mensagens de erro | Cumprido | `messagebox.showerror` e fallback local |
| RF11 - Historico de conversoes | Cumprido | `ConversionHistory.append` |
| RF12 - Exibicao do historico | Cumprido | Painel Historico |
| RF13 - Conversao bidirecional | Cumprido | Qualquer par de moedas suportadas + botao Inverter |
| RF14 - Graficos cambiais | Cumprido | Grafico em Tkinter Canvas |
| RF15 - Altas e baixas | Cumprido | Linha de estatisticas do grafico |
| RF16 - Historico cambial | Cumprido | `ExchangeRateClient.get_history` |
| RF17 - Periodo do grafico | Cumprido | Diario, Semanal, Mensal e Anual |
| RF18 - Atualizacao automatica dos graficos | Cumprido | `AUTO_REFRESH_MS` e agendamento Tkinter |
| RF19 - Armazenamento de dados | Cumprido | CSV local em `data/historico_conversoes.csv` |
| RF20 - Encerramento seguro | Cumprido | Cancelamento do agendamento e historico salvo antes de fechar |
