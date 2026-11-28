# Corrigir achados

## 1. Partir do relatório

Leia `docs/leis/relatorio-conformidade.md`. Se não existir, faça a análise primeiro
(`analisar.md`). Se o relatório for de outro commit, confirme que cada achado ainda existe.

Argumentos podem ser IDs (`LEI-002 LEI-005`), severidade (`criticas`, `altas`) ou vazio. Vazio
significa críticos e altos do tipo **código**, em ordem de severidade.

Reabra o artigo de cada achado antes de mudar o código. Um achado com citação errada deve ser
corrigido no relatório, não implementado.

## 2. Separar o que é seu e o que é do usuário

| Tipo | Ação |
| --- | --- |
| código | Implementar |
| documento | Redigir minuta (`documentos.md`), marcada para revisão jurídica |
| processo | Descrever o procedimento; não há código que resolva |
| decisão do negócio | Perguntar: base legal, prazo de retenção, público mínimo, preço, reembolso |

Pare e pergunte antes de: apagar ou anonimizar dados existentes, rodar migração destrutiva, desligar
funcionalidade, mudar cobrança, publicar documento legal ou fazer deploy. Explique o efeito e se é
reversível.

## 3. Implementar

- Um achado por vez, com a menor mudança que cumpre a obrigação, seguindo o padrão do projeto.
- Privacidade por padrão: opção protetora ligada, consentimento desmarcado, coleta mínima.
- Retenção tem prazo mínimo e máximo. Guardar registro de acesso por obrigação legal
  (Marco Civil, art. 15) convive com eliminar o restante: não resolva uma regra violando outra.
- Escreva o teste que falharia sem a correção.
- Nunca transforme a conformidade em fachada (banner que não bloqueia nada, botão de exclusão que só
  esconde). Se a correção completa não couber, marque como Parcial.

## 4. Verificar e registrar

Rode testes e build. Atualize o achado no relatório com status, arquivos alterados e como foi
verificado. Marque **Conforme** só com verificação executada. Não faça commit nem push sem pedido do
usuário.

No chat: o que foi corrigido, o que falhou, o que depende do usuário.
