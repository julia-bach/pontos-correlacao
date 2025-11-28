# Image Matcher – Comparação de Imagens com ORB

Este projeto faz a comparação entre duas imagens usando detecção de pontos de interesse e descritores ORB, calculando *matches* entre elas para estimar se são (ou não) visões do mesmo local.

O script:

- Lista automaticamente as imagens da pasta `img/`
- Permite escolher duas imagens pelo número no terminal
- Gera:
  - Uma imagem com os *matches* (`output/matches.png`)
  - Uma imagem com os keypoints da primeira imagem (`output/pontos_img1.png`)
  - Uma imagem com os keypoints da segunda imagem (`output/pontos_img2.png`)
- Exibe no terminal uma análise básica da quantidade de *matches* e uma conclusão (“provavelmente são / não são o mesmo local”).

---

## Requisitos

- Python 3.8+
- OpenCV com suporte a Python
- NumPy

Instalação dos pacotes principais:

```bash
pip install opencv-python numpy
```

Se você tiver problemas com a instalação ou precisar de recursos extras do OpenCV:

```bash
pip install opencv-contrib-python
```

---

## Como usar

### 1. Modo interativo (recomendado)

Basta rodar o script sem parâmetros:

```bash
python main.py
```

O programa irá:

1. Listar todos os arquivos de imagem encontrados na pasta `img/`
2. Pedir para você escolher **duas imagens** pelo número
3. Comparar essas duas imagens
4. Salvar os resultados na pasta `output/`:
   - `output/matches.png`
   - `output/pontos_img1.png`
   - `output/pontos_img2.png`

> Se os arquivos já existirem, serão **sobrescritos** automaticamente.

---

### 2. Modo linha de comando

Também é possível informar os caminhos das imagens diretamente:

```bash
python main.py img/foto1.jpg img/foto2.jpg
```

Nesse modo, o script compara as duas imagens diretamente, sem pedir interação.

Os resultados também são salvos em:

- `output/matches.png`
- `output/pontos_img1.png`
- `output/pontos_img2.png`

---

## Lógica da decisão

Depois de calcular os *matches*, o script:

1. Conta os keypoints em cada imagem
2. Aplica o teste de razão de Lowe para filtrar *good matches*
3. Avalia regras simples para decidir se as imagens representam o mesmo local

Parâmetros ajustáveis:

```python
MIN_GOOD_STRONG = 15
MIN_RATIO_STRONG = 0.005

MIN_GOOD_WEAK = 7
MIN_RATIO_WEAK = 0.0055
```

A **regra forte** é usada quando há muitos matches;
a **regra fraca** cobre casos com menos pontos, mas ainda relevantes.

---

## Exemplo de saída no terminal

```text
Total de keypoints img1: 1234
Total de keypoints img2: 987
Boas correspondências (teste de razão): 42
Razão good_matches / min_keypoints = 0.03400
Conclusão: provavelmente SÃO duas visões do MESMO local.
```

ou

```text
Conclusão: provavelmente NÃO são visões do mesmo local.
```

---

## Notas finais

- Imagens nítidas e com textura geram resultados melhores.
- Imagens borradas ou com poucos detalhes podem produzir poucos keypoints.
- ORB é rápido e open-source, ideal para comparação simples sem dependências pesadas.
