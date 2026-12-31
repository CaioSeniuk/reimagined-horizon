# reimagined-horizon

[English](README.md)

> [!IMPORTANT]
> **SOMENTE PARA O HORIZON.** O pacote de textura que este script gera é para o [Horizon](https://playhorizon.dev), a reimplementação do Minecraft: Java Edition em
> Rust. **Não** é para o Minecraft original, Fabric, Forge, NeoForge ou Bedrock, e não foi testado neles.
>
> **Versão do jogo:** Minecraft **26.4.1**, no Horizon `nightly-2026-12-30-66610a2`.

Converte o pacote de textura [Reimagined](https://modrinth.com/resourcepack/reimagined) v1.63.7 para o [Horizon](https://playhorizon.dev), a reimplementação do
Minecraft: Java Edition em Rust. Ele repete as mudanças que o [Horizon Translator](https://github.com/merenotnoonereal/Horizon-Translator) 1.0.10 fez neste pacote.

**Este repositório não contém o Reimagined.** O pacote tem todos os direitos reservados, então o script baixa o arquivo oficial
da página do autor no Modrinth, confere o SHA-512 e o converte no seu computador. Não redistribua o resultado.

## Como usar

Requisito: Python 3.10 ou mais novo.

```bash
curl -fsSL https://raw.githubusercontent.com/CaioSeniuk/reimagined-horizon/v1.0.0/convert.py | python3 -
horizon-launcher packs add Reimagined_v1.63.7-horizon.zip
```

No jogo, abra **Opções → Pacotes de recursos** e ative-o. Para converter um arquivo que você já tem:

```bash
python3 convert.py meu-pacote.zip -o convertido.zip
```

O script nunca altera o arquivo original nem sobrescreve um que já existe.

## O que a conversão muda

De 14.928 arquivos:

- 58 são renomeados: 55 perdem espaços e maiúsculas, que o jogo recusa, e três texturas de bloco ganham outro nome
- 3 texturas de armadura são copiadas para a pasta usada pelas versões mais novas
- 20 modelos de grama apontam para a textura renomeada
- 11 arquivos de idioma perdem as linhas de comentário, porque o Horizon lê JSON estrito
- o `pack.mcmeta` declara os formatos de 15 a 999

O resultado é igual ao do Horizon Translator, menos um ícone, o `air_empty.png` (a bolha de ar vazia), que não existe no pacote
oficial. O jogo usa o padrão.

## Conflitos conhecidos

- **Baús quebrados:** com este pacote, a tampa do baú flutua e o corpo some. Corrija o arquivo convertido com o
  [reimagined-horizon-chest-fix](https://github.com/CaioSeniuk/reimagined-horizon-chest-fix):
  `python3 fix_chests.py Reimagined_v1.63.7-horizon.zip`
- **Fresh Animations:** com o Reimagined acima dele, vacas, porcos, galinhas e outros mobs podem perder as animações
- **Distant Panoramas:** com o Reimagined acima dele, o fundo do menu não muda

## Compatibilidade

Reimagined 1.63.7, Horizon `nightly-2026-12-30-66610a2`, Minecraft 26.4.1. Outras versões não foram testadas.

## É seguro?

[![Verify](https://github.com/CaioSeniuk/reimagined-horizon/actions/workflows/verify.yml/badge.svg)](https://github.com/CaioSeniuk/reimagined-horizon/actions/workflows/verify.yml)

Não acredite só na nossa palavra. O [SECURITY.pt-BR.md](SECURITY.pt-BR.md) mostra como ler o script antes e como comparar o
resultado com o pacote oficial.

## Testes

```bash
python3 -m unittest
```

## Créditos

O Reimagined é de **Reijvi**. Baixe e apoie o pacote na [página oficial](https://modrinth.com/resourcepack/reimagined). Este projeto não tem ligação com o autor,
com o Horizon nem com o Horizon Translator.

## Licença

O código deste repositório está sob a [licença MIT](LICENSE). Ela não cobre o jogo, os mods, os pacotes nem os shaders, que
pertencem aos seus autores.
