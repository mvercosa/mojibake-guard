# Mojibake Guard

Uma trava para Python 3.10+ que detecta sinais comuns de texto com codificação quebrada antes de enviá-lo a uma API ou gravá-lo em um arquivo. Usa só a biblioteca padrão.

No Windows, um programa pode usar a página de código do sistema, muitas vezes Windows-1252 (cp1252), quando sua saída é redirecionada. Ler esses bytes como UTF-8 pode trocar acentos pelo caractere de substituição, como em `promo��o`. No sentido inverso, ler bytes UTF-8 como Windows-1252 pode gerar `cafÃ©`. A trava pode sinalizar esse texto mesmo depois de ele ser salvo novamente em UTF-8.

## Como usar em Python

Copie `mojibake_guard.py` para a pasta do seu script e valide os dados antes de convertê-los em JSON ou enviá-los.

```python
import json
from mojibake_guard import ensure_clean

dados = {"mensagens": [{"texto": "Promoção até amanhã"}]}
ensure_clean(dados)
corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
```

A função verifica textos, chaves e valores de dicionários e itens de listas e tuplas. Ela gera `ValueError` no primeiro problema encontrado. A posição começa em zero no texto afetado, e a mensagem de erro omite o conteúdo.

## Como usar no terminal

```text
python mojibake_guard.py mensagem.txt
python -m unittest -v
```

Omita o nome do arquivo ou passe `-` para ler bytes UTF-8 da entrada padrão. O comando lê o texto como está no arquivo. Use a função Python sobre o JSON já interpretado para verificar caracteres armazenados com escapes. O código de saída é 0 para texto aprovado, 1 para problema de codificação e 2 para erro ao ler a entrada.

Ao abrir arquivos de texto, informe `encoding="utf-8"` na leitura e na escrita. Para pipes do Python, defina `PYTHONIOENCODING=utf-8` antes de iniciar o programa que gera o texto, se você controla o ambiente dele. A busca identifica caracteres de substituição e sequências típicas de UTF-8 lido como Windows-1252. Ela pode sinalizar combinações válidas e deixar passar outros tipos de erro. Confira o texto sinalizado e corrija a codificação na origem.

[Read in English](README.md) · [Licença MIT](LICENSE)
