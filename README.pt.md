# Serial Alice para o Claude

**Mostram-lhe uma poupança de energia em IA. Consegue confirmá-la em dez segundos?**

[![Licença: Apache 2.0](https://img.shields.io/badge/licen%C3%A7a-Apache%202.0-blue)](LICENSE)
[![Plugin do Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-8a63ff)](https://code.claude.com/docs/en/plugins)
[![MCP: remoto, só leitura](https://img.shields.io/badge/MCP-remoto%2C%20s%C3%B3%20leitura-0a7)](#dados-e-rede)
[![Sem chave de API](https://img.shields.io/badge/chave%20de%20API-n%C3%A3o%20precisa-informational)](#dados-e-rede)

[English](README.md) · Português

A Serial Alice emite certificados assinados da energia gasta por cargas de IA em GPUs: medições (energia, potência, energia por token) e experiências pré-registadas ("este limite de potência poupa pelo menos 3% de energia por token?"). Este plugin deixa qualquer pessoa pedir ao Claude que verifique um certificado e receber uma resposta clara sobre o que ele prova e o que não prova.

```
/plugin install serial-alice --marketplace nelsonvicente-art/serial-alice-claude-plugin
```

Depois pergunte: *"Verifica o certificado da Serial Alice sa-3876e944848e46619273269a5577f7b9 e diz-me o que prova."*

## O que recebe

<img src="docs/assets/example.png" width="720" alt="O Claude a verificar um certificado real da Serial Alice: todas as verificações passam, -5,4% de energia por token, e o que não prova">

Para cada certificado, o Claude indica:

- **Integridade.** Hash, assinatura Ed25519, assinatura pós-quântica ML-DSA-65, lote Merkle, âncora na Polygon e inclusão no registo público de transparência, cada um com o seu resultado.
- **Quem o podia ter assinado.** Onde estão as chaves de assinatura (por exemplo, dentro de um ambiente de execução confiável) e se o emissor as podia forjar.
- **O que afirma.** A energia e a potência medidas, ou o veredicto de uma experiência pré-registada com os limiares e os intervalos de confiança a 95%.
- **O que não prova.** O tipo de afirmação e a sua ressalva, citados tal como foram assinados. Uma medição autorreportada não aparece como independente, e um veredicto inconclusivo não aparece como poupança.
- **Onde confirmar por conta própria.** A página do certificado e a transação na Polygon.

## Porque interessa

| | Uma afirmação de eficiência típica | Um certificado Serial Alice, verificado com este plugin |
|---|---|---|
| Evidência | Um diapositivo ou um artigo | Um registo assinado da medição ou da experiência |
| Quando foram definidas as regras | Normalmente depois do teste | Limiares assinados antes da primeira corrida (experiências) |
| Alterações | Difíceis de detetar | Qualquer alteração quebra as assinaturas; a raiz do lote está na Polygon |
| Limites | Raramente declarados | A ressalva acompanha o certificado e o Claude repete-a |
| Quem pode verificar | Quem confia no fornecedor | Qualquer pessoa, numa conversa |

## O que tem o plugin

| Componente | O que faz |
|---|---|
| Servidor MCP `serial-alice` | Remoto, em `https://api.serialalice.pt/mcp`. Uma ferramenta só de leitura, `verify_certificate`. |
| Skill `verify-energy-certificate` | Diz ao Claude como apresentar o resultado sem o exagerar. |

O plugin em si não tem código: só o skill, o endereço do servidor e esta documentação.

## Dados e rede

- O Claude envia apenas o número do certificado que pediu para `https://api.serialalice.pt/mcp`.
- Não é preciso chave de API, conta ou dados pessoais, e nada disso é enviado. O servidor é só de leitura: não escreve nada e não guarda sessões.
- As verificações são feitas pelo serviço público de verificação da Serial Alice, o mesmo de `/v2/certificates/<id>/verify`. Para confirmar sem depender da Serial Alice, abra a transação na Polygon que a ferramenta devolve.

Política de privacidade: https://serialalice.pt/privacy

## Limites

- Verifica apenas certificados da Serial Alice. Não mede nada no seu computador.
- Um certificado válido prova que o registo não foi alterado depois de emitido. A força da medição em si depende do nível de confiança e da ressalva, que o plugin mostra sempre.

## Licença

Apache License 2.0. Ver [LICENSE](LICENSE).

Produzido pela Serial Alice.
