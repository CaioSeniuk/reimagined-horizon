# Segurança

[English](SECURITY.md)

Você não precisa confiar em nós. Confira o script antes de executá-lo:

1. **Baixe, leia e só então execute**, em vez de mandar direto para o Python:

   ```bash
   curl -fsSLO https://raw.githubusercontent.com/CaioSeniuk/reimagined-horizon/v1.0.0/convert.py
   less convert.py
   python3 convert.py
   ```

2. **Compare o resultado com o pacote oficial.** A partir de um clone, isto lista cada arquivo editado e nome novo, e
   falha se uma imagem, som ou outro conteúdo que não seja texto não vier do pacote oficial:

   ```bash
   python3 convert.py -o converted.zip
   python3 tests/compare_with_official.py converted.zip
   ```

3. **Veja as verificações públicas.** O [GitHub Actions](https://github.com/CaioSeniuk/reimagined-horizon/actions/workflows/verify.yml)
   roda os testes e essa comparação nas máquinas do GitHub a cada mudança e toda semana. Os registros são públicos.

## O que o script faz

- Baixa o Reimagined da página do autor no Modrinth e para se o SHA-512 não for o esperado
- Grava um único `.zip` novo e nunca sobrescreve um arquivo

Ele usa só a biblioteca padrão do Python. Não usa `sudo`, não executa outros programas, não lê outros arquivos, não envia
dados e não inicia com o sistema.

## O que isto não prova

Nenhuma verificação automática prova que um software não tem código malicioso. A comparação mostra que só
arquivos de texto foram editados; ela não analisa o Reimagined original.

## Relatar um problema

[Abra uma issue](https://github.com/CaioSeniuk/reimagined-horizon/issues).
