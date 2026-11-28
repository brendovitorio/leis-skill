# Analisar conformidade

Somente leitura: o único arquivo criado é o relatório. Não altere código, não rode migrações e não
execute o projeto contra dados reais.

## 1. Entender o projeto

Antes de escolher leis, descubra no código e na documentação:

- o que o produto faz e quem usa (consumidor, empresa, governo, crianças ou adolescentes);
- se vende ou assina algo (checkout, gateway, planos, renovação);
- quais dados pessoais coleta, onde guarda, com quem compartilha e em que país;
- se tem contas, conteúdo de usuários, chat, jogos, publicidade, perfilamento ou decisão automatizada;
- se coleta algo do dispositivo (agente, driver, anti-cheat, captura de tela, identificadores de hardware).

Se houver `graphify-out/`, consulte o grafo antes de varrer arquivos. Pergunte ao usuário só o que o
código não responde e muda o resultado (público-alvo, país, porte da empresa). Sem resposta, registre
a premissa.

## 2. Selecionar as normas

Use `matriz.md` para ligar sinais do projeto a normas e artigos. A matriz é ponto de partida: se o
produto atuar em setor regulado (saúde, financeiro, educação, apostas, transporte), busque também as
normas do setor com `buscar` e `listar reguladores/<orgao>`.

Registre as normas descartadas e o motivo.

## 3. Verificar cada obrigação

Para cada item aplicável:

1. Abra o artigo com `leis.py artigo`. Leia os parágrafos, não só o caput.
2. Procure a implementação no projeto. Busque também o lado que costuma faltar: exclusão,
   revogação, expiração, cancelamento, exportação.
3. Confira que o código é alcançável. Função de exclusão sem rota que a chame não cumpre nada.
4. Classifique: **Não conforme**, **Parcial**, **Conforme**, **Não verificável no código**
   (depende de processo, contrato ou configuração externa) ou **Não se aplica**.

Evidência é `arquivo:linha` ou a busca feita que não achou nada. Sem evidência, o status é
"Não verificável no código".

Segredos encontrados no repositório: cite arquivo e linha, nunca o valor.

## 4. Severidade

| Severidade | Critério |
| --- | --- |
| Crítica | Possível crime, exposição de dados pessoais, ou coleta invasiva sem transparência |
| Alta | Obrigação legal expressa não cumprida, afetando usuários hoje |
| Média | Cumprimento parcial, falta de registro ou de prova de cumprimento |
| Baixa | Boa prática ligada a um princípio legal, sem dever expresso |

Não infle: severidade alta sem artigo que imponha o dever desvia atenção do que importa.

## 5. Relatório

Grave em `docs/leis/relatorio-conformidade.md` no projeto (se já existir, preserve os IDs e atualize
os status). O relatório descreve fraquezas do sistema: se o repositório for público, avise antes de o
usuário versioná-lo.

```markdown
# Conformidade legal — <projeto>

Data: AAAA-MM-DD · Commit: <hash> · Escopo: <pastas analisadas>
Triagem técnica; não substitui parecer jurídico.

## Resumo
<contagem por severidade e os três riscos principais>

## Premissas
<público, país, porte e o que foi assumido>

## Normas consultadas
| Norma | Versão do texto | Baixada em | Por que se aplica |

## Achados

### LEI-001 · Alta · Não conforme
- **Obrigação:** <em uma frase>
- **Base legal:** <norma, art., inciso> · trecho curto · fonte
- **Evidência:** `caminho:linha`
- **Risco:** <o que pode acontecer>
- **Correção:** <mudança concreta>
- **Tipo:** código | documento | processo | decisão do negócio

## Conformes
## Não verificado
<o que ficou de fora e por quê, incluindo fontes externas ao acervo>
```

No chat, responda com o resumo, os achados críticos e altos e o caminho do relatório.
