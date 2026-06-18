# Revisao de Seguranca

Escopo: codigo Python do prototipo MoneyConvert.

## Resultado

Nenhuma vulnerabilidade critica ou alta foi identificada na revisao final.

## Checagens realizadas

- Busca por credenciais, tokens e secrets no repositorio.
- Busca por execucao dinamica (`eval`, `exec`) e comandos de sistema (`subprocess`, `os.system`, `shell=True`).
- Revisao dos pontos de escrita/leitura local.
- Revisao da chamada HTTP usada para taxas de cambio.
- Teste automatizado de fallback quando a API falha.
- Teste automatizado para rejeitar resposta de API maior que o limite configurado.

## Controles existentes

- O app nao usa credenciais nem chaves de API.
- A entrada de valor e validada antes da conversao.
- Moedas aceitas sao limitadas a uma lista fixa: BRL, USD, EUR, GBP, JPY e CAD.
- A API usa HTTPS, timeout e limite maximo de resposta.
- A API usa o endpoint publico Frankfurter v2 sem chave de acesso.
- Falhas de rede/API caem em fallback local em vez de quebrar o app.
- O historico e salvo em CSV local dentro de `data/`.
- Nao ha execucao de comandos do sistema a partir de entrada do usuario.

## Observacoes

`bandit` nao esta instalado no ambiente Python local, entao a revisao foi feita com busca estatica por padroes de risco, leitura manual dos pontos sensiveis e testes automatizados.
