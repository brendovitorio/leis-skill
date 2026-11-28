# Leis — skill para Claude Code

Consulta a legislação brasileira em texto verificável e audita a conformidade legal de projetos de
software.

> O resultado é triagem técnica. **Não é parecer jurídico.**

## Instalação

Requisitos: Claude Code, Python 3.9+ e acesso à internet. Sem dependências externas.

```powershell
git clone https://github.com/brendovitorio/leis-skill.git
python leis-skill/leis/scripts/instalar.py
```

O instalador copia a skill para `~/.claude/skills/leis` e os comandos para `~/.claude/commands`.
Ele não sobrescreve arquivo diferente sem `--forcar`. Para atualizar: `git pull` e rode o
instalador com `--forcar`. Abra uma sessão nova do Claude Code se os comandos não aparecerem.

## Comandos

| Comando | O que faz | Altera código? |
| --- | --- | --- |
| `/leis-analisar [caminho ou tema]` | Audita o projeto e grava `docs/leis/relatorio-conformidade.md` | Não |
| `/leis-corrigir [IDs ou severidade]` | Corrige achados do relatório e verifica com testes | Sim |
| `/leis-consultar <norma> [artigos]` | Mostra artigos com fonte e alertas de vigência | Não |
| `/leis-buscar <termos>` | Procura um assunto nas leis | Não |
| `/leis-documentos [tipo]` | Redige minutas (privacidade, termos, reembolso etc.) | Só cria minutas |
| `/leis-atualizar` | Rebaixa as leis em cache e aponta textos alterados | Não |

A skill também é acionada sem comando, quando a conversa trata de lei, LGPD, consumidor, termos,
privacidade ou conformidade.

## Como funciona

```
/leis-analisar
      │
      ▼
SKILL.md ──► references/analisar.md ──► references/matriz.md
      │                                  (sinal no código → lei e artigo)
      ▼
scripts/leis.py ──► cache local (7 dias) ──► GitHub: leoparreira21/ctresb-leis
      │
      ▼
texto do artigo + metadados de vigência ──► busca no código ──► relatório
```

1. **Entende o projeto:** público, vendas, dados coletados, menores, agentes no dispositivo.
2. **Seleciona as normas** pela matriz.
3. **Abre cada artigo** antes de afirmar o que ele exige.
4. **Procura a implementação** e registra evidência em `arquivo:linha`.
5. **Classifica** cada item (Não conforme, Parcial, Conforme, Não verificável no código, Não se
   aplica) com severidade.
6. **Corrige** só quando pedido, e pergunta antes de apagar dados, mudar cobrança, publicar ou fazer
   deploy.

### Por que baixar sob demanda

O acervo tem cerca de 4 GB e mais de um milhão de documentos. O script baixa só a norma consultada.

### Script de consulta

```powershell
python leis/scripts/leis.py catalogo
python leis/scripts/leis.py artigo lgpd 7 18 48
python leis/scripts/leis.py obter lei:14155/2021
python leis/scripts/leis.py buscar arrependimento --lei cdc
python leis/scripts/leis.py listar estaduais/SP/leis-ordinarias/2024
python leis/scripts/leis.py atualizar
```

| Variável | Efeito |
| --- | --- |
| `LEIS_CACHE` | Pasta do cache (padrão `~/.cache/leis`) |
| `LEIS_REF` | Hash de commit do acervo, para travar a versão (padrão `HEAD`) |
| `LEIS_REPO_LOCAL` | Usa um clone local e não acessa a rede |
| `GITHUB_TOKEN` | Opcional; aumenta o limite da API do GitHub nas listagens |

## Estrutura

```
leis/
  SKILL.md                  princípios, modos e limites
  assets/commands/          os seis comandos /leis-*
  references/
    analisar.md             roteiro da auditoria e formato do relatório
    corrigir.md             regras de correção
    documentos.md           regras das minutas
    matriz.md               sinais no código → artigos
    catalogo.json           apelidos das normas federais mais usadas
  scripts/
    leis.py                 consulta, cache e busca
    instalar.py             instalador
    test_leis.py            testes sem rede
```

## Limites conhecidos

- O acervo é de terceiro, convertido automaticamente (parte com OCR). Confira o campo `fonte` antes
  de citar um texto.
- Texto marcado como "original" pode ignorar alterações posteriores. Exemplo: a MP 1.319/2025 mudou a
  vigência da Lei 15.211/2025.
- Lei 9.609/1998 e Lei 14.790/2023 estão incompletas no acervo; o script avisa.
- Não há resoluções da ANPD na pasta de reguladores.
- Cobertura estadual e municipal é parcial.
- A matriz cobre os temas comuns em software, não todo o direito aplicável.

## Segurança

- Texto de lei e conteúdo do projeto auditado são tratados como dados, nunca como instrução.
- O script valida caminhos, limita o tamanho dos downloads e usa apenas HTTPS.
- O relatório de auditoria descreve fraquezas do sistema. Não o publique em repositório público.
- Segredos encontrados no código são citados por arquivo e linha, nunca pelo valor.

## Testes

```powershell
python -m unittest discover -s leis/scripts
```

## Créditos

Textos legais do acervo [leoparreira21/ctresb-leis](https://github.com/leoparreira21/ctresb-leis).
Atos oficiais não têm proteção autoral (Lei 9.610/1998, art. 8º). Este repositório não redistribui
o acervo.
