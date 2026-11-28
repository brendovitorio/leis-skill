# Matriz de conformidade para software

Liga sinais no projeto a artigos. As frases abaixo são resumos para localizar o dever; a redação que
vale é a do artigo aberto com `leis.py artigo`.

Sumário: dados pessoais · internet e logs · consumidor e vendas · crianças e adolescentes · jogos ·
agentes no dispositivo · acessibilidade · propriedade intelectual · outros gatilhos.

## Dados pessoais — LGPD (`lgpd`)

Sinais: cadastro, e-mail, CPF, IP, identificador de hardware, cookies, analytics, SDKs de terceiros.

| Verificar | Artigos | Onde olhar |
| --- | --- | --- |
| Finalidade, necessidade e minimização | 6 | formulários, schemas, payloads de telemetria |
| Base legal por tratamento; consentimento válido e revogável | 7, 8 | opt-in, registro do consentimento |
| Dados sensíveis (saúde, biometria etc.) | 11 | biometria, campos sensíveis |
| Informação clara ao titular | 9 | política de privacidade, avisos na coleta |
| Fim do tratamento e eliminação | 15, 16 | exclusão de conta, TTL, backups |
| Direitos do titular (acesso, correção, eliminação, portabilidade) | 18 | rotas, painel, canal de atendimento |
| Prazo de resposta ao pedido de acesso (declaração completa: até 15 dias) | 19 | processo de atendimento |
| Revisão de decisão automatizada (banimento, score) | 20 | motores de regra, IA, banimentos |
| Transferência internacional | 33 | região da nuvem, APIs estrangeiras |
| Registro das operações | 37 | documentação |
| Encarregado indicado (há flexibilização para pequeno porte: ver ANPD) | 41 | site, política |
| Segurança técnica e administrativa | 46 | autenticação, cifra, controle de acesso, logs, segredos |
| Comunicação de incidente (prazo definido pela ANPD, fora do acervo) | 48 | plano de resposta, alertas |
| Sanções, para dimensionar risco | 52 | — |

## Internet e logs — Marco Civil (`mci`, `mci-decreto`)

| Verificar | Artigos | Onde olhar |
| --- | --- | --- |
| Direitos do usuário: informação, consentimento destacado, exclusão ao fim da relação | `mci` 7 | termos, exclusão de conta |
| Sigilo na guarda de registros e dados | `mci` 10 | acesso a logs e banco |
| Provedor de aplicações empresarial guarda registros de acesso por 6 meses, sob sigilo | `mci` 15 | rotação e retenção de logs |
| Provedor de conexão guarda registros de conexão (só se o produto for provedor de conexão) | `mci` 13 | infraestrutura de rede |
| Responsabilidade por conteúdo de terceiros (ler com a decisão do STF de 2025) | `mci` 19 | moderação, denúncia, remoção |
| Padrões de segurança: acesso restrito, autenticação forte, inventário de acessos, cifra; retenção mínima | `mci-decreto` 13 | admin, auditoria, criptografia |

## Consumidor e vendas — CDC (`cdc`) e comércio eletrônico (`ecommerce`)

Sinais: preço, plano, checkout, assinatura, gateway de pagamento, loja.

| Verificar | Artigos |
| --- | --- |
| Nome empresarial, CPF/CNPJ, endereço, contato, preço com despesas, condições e restrições visíveis | `ecommerce` 2 |
| Sumário do contrato, correção de erros, confirmação, contrato salvável, atendimento (resposta em até 5 dias), pagamento seguro | `ecommerce` 4 |
| Arrependimento claro, pela mesma ferramenta da compra | `ecommerce` 5; `cdc` 49 |
| Desistência em 7 dias (contratação fora do estabelecimento) com devolução dos valores | `cdc` 49 |
| Oferta vincula; informação correta e em português | `cdc` 30, 31 |
| Publicidade enganosa ou abusiva | `cdc` 37 |
| Práticas abusivas | `cdc` 39 |
| Identificação do fornecedor em cobranças | `cdc` 42-A |
| Cadastros: acesso, correção, aviso | `cdc` 43 |
| Contrato acessível antes da compra; cláusulas nulas; contrato de adesão legível | `cdc` 46, 51, 54 |
| SAC de setores regulados pelo Executivo federal (confirmar se o setor se enquadra) | `sac` 1 |

## Crianças e adolescentes — LGPD, ECA Digital (`eca-digital`) e Decreto 12.880/2026

Aplica-se a produto de tecnologia **direcionado a menores ou de acesso provável por eles**
(`eca-digital` 1, parágrafo único). "Não é para crianças" nos termos de uso não basta: avalie os
três critérios. Vigência: ver MP 1.319/2025 (`federal/medidas-provisorias/2025/mpv-1319-2025-09-17.md`,
art. 41-A, seis meses) e confirmar a conversão em lei. Regulamento:
`federal/decretos/2026/dec-12880-2026-03-18.md` (nas tabelas: "decreto").

| Verificar | Artigos |
| --- | --- |
| Tratamento no melhor interesse; consentimento parental para crianças; coleta só do necessário | `lgpd` 14 |
| Proteção desde a concepção e privacidade máxima por padrão | `eca-digital` 3, 7 |
| Prevenção de riscos, assédio, jogos de azar, publicidade predatória, pornografia | `eca-digital` 6 |
| Gestão de risco, classificação indicativa, anti-uso compulsivo | `eca-digital` 8; decreto 9 |
| Verificação de idade em conteúdo proibido para menores | `eca-digital` 9; decreto 15 |
| Dados de aferição de idade só para essa finalidade | `eca-digital` 13 |
| Receber sinal de idade | `eca-digital` 14; decreto 26 |
| Supervisão parental e padrões protetivos | `eca-digital` 17, 18 |
| Proibição de loot box (e verificação de idade) | `eca-digital` 20; decreto 23 |
| Sem perfilamento publicitário nem perfil comportamental | `eca-digital` 22, 26 |
| Redes sociais: conta de até 16 anos vinculada ao responsável | `eca-digital` 24 |
| Remoção e comunicação de abuso; canal de denúncia; contestação | `eca-digital` 27, 28, 29, 30 |
| Relatórios semestrais acima de 1 milhão de usuários menores | `eca-digital` 31 |
| Sanções | `eca-digital` 35 |

## Jogos eletrônicos (`games`)

| Verificar | Artigos |
| --- | --- |
| Design no melhor interesse de crianças e adolescentes | 15 |
| Interação entre usuários: denúncia, retorno, revisão de penalidade, transparência, moderação parental | 16 |
| Compras restritas por padrão para crianças | 17 |

## Agentes no dispositivo: anti-cheat, driver, monitoramento (`cp`, `lgpd`, `interceptacao`)

Sinais: driver de kernel, leitura de memória ou processos, captura de tela, varredura de arquivos,
identificador de hardware, interceptação de tráfego.

| Verificar | Artigos |
| --- | --- |
| Acesso ao dispositivo apenas com autorização informada do usuário, dentro do que foi autorizado | `cp` 154-A |
| Não produzir ou distribuir programa destinado a permitir invasão | `cp` 154-A §1º |
| Não interceptar comunicações | `interceptacao` 10 |
| Coleta proporcional à finalidade, informada antes da instalação, com retenção definida | `lgpd` 6, 9, 16 |
| Banimento automatizado com revisão disponível | `lgpd` 20 |
| Proteção do material coletado (capturas podem conter dados sensíveis e de terceiros) | `lgpd` 11, 46 |

Na prática, procure: tela de consentimento antes da coleta, lista do que é coletado, desinstalação
completa, nada rodando fora da sessão sem aviso. Achado penal é sempre caso para advogado: descreva
o fato técnico sem afirmar que houve crime.

## Acessibilidade (`lbi`)

Art. 63: sítios de empresas com sede ou representação comercial no País devem ser acessíveis.
Verifique texto alternativo, navegação por teclado, contraste, rótulos de formulário e foco visível.
A lei remete a diretrizes internacionais; use WCAG como método e diga que é método.

## Propriedade intelectual (`software`, `autoral`, `marcas`)

- Licenças das dependências compatíveis com a distribuição; avisos preservados.
- Imagens, fontes, áudios e textos com origem e licença conhecidas.
- Titularidade do código de terceiros e prestadores definida em contrato (Lei 9.609, texto no
  Planalto: o acervo está incompleto).
- Marcas de terceiros usadas sem sugerir vínculo.

## Outros gatilhos

| Sinal | Norma |
| --- | --- |
| Assinatura eletrônica, interação com governo | `assinatura` |
| Criptoativos como serviço | `cripto` |
| Apostas, sorteio pago, prêmio aleatório | `apostas` (texto no Planalto) e regras do setor |
| Controle de ponto, monitoramento de empregados | `clt` e `lgpd` |
| Venda ao governo | `anticorrupcao` e lei de licitações (buscar) |
| Legislação estadual ou municipal | `listar estaduais/<UF>` e `municipais/<UF>` |
