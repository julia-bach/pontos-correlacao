import cv2
import numpy as np
import sys
import os

MIN_GOOD_STRONG = 15
MIN_RATIO_STRONG = 0.005
MIN_GOOD_WEAK = 7
MIN_RATIO_WEAK = 0.0055

def decidir_mesmo_local(kp1, kp2, good_matches):
    n1 = len(kp1)
    n2 = len(kp2)
    good = len(good_matches)
    min_kp = max(1, min(n1, n2))
    ratio = good / min_kp

    print(f"Total de keypoints img1: {n1}")
    print(f"Total de keypoints img2: {n2}")
    print(f"Boas correspondências (teste de razão): {good}")
    print(f"Razão good_matches / min_keypoints = {ratio:.5f}")

    cond_strong = (good >= MIN_GOOD_STRONG) and (ratio >= MIN_RATIO_STRONG)
    cond_weak = (good >= MIN_GOOD_WEAK) and (ratio >= MIN_RATIO_WEAK)
    same_place = cond_strong or cond_weak

    if same_place:
        print("Conclusão: provavelmente SÃO duas visões do MESMO local.")
    else:
        print("Conclusão: provavelmente NÃO são visões do mesmo local.")


def processar_imagens(img1_path, img2_path, out_dir="output"):
    img1 = cv2.imread(img1_path)
    img2 = cv2.imread(img2_path)

    if img1 is None or img2 is None:
        print("Erro ao carregar as imagens.")
        return

    gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

    orb = cv2.ORB_create(nfeatures=2000)
    kp1, des1 = orb.detectAndCompute(gray1, None)
    kp2, des2 = orb.detectAndCompute(gray2, None)

    if des1 is None or des2 is None or len(kp1) == 0 or len(kp2) == 0:
        print("Não foi possível extrair descritores suficientes.")
        return

    os.makedirs(out_dir, exist_ok=True)

    img1_kp = cv2.drawKeypoints(
        img1, kp1, None, flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS
    )
    img2_kp = cv2.drawKeypoints(
        img2, kp2, None, flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS
    )
    pontos1_path = os.path.join(out_dir, "pontos_img1.png")
    pontos2_path = os.path.join(out_dir, "pontos_img2.png")
    cv2.imwrite(pontos1_path, img1_kp)
    cv2.imwrite(pontos2_path, img2_kp)
    print(f"Imagem com keypoints 1 salva em: {pontos1_path}")
    print(f"Imagem com keypoints 2 salva em: {pontos2_path}")

    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
    matches_knn = bf.knnMatch(des1, des2, k=2)

    good_matches = []
    ratio_lowe = 0.75 
    for m, n in matches_knn:
        if m.distance < ratio_lowe * n.distance:
            good_matches.append(m)

    good_matches = sorted(good_matches, key=lambda x: x.distance)
    num_to_draw = min(50, len(good_matches))
    img_matches = cv2.drawMatches(
        img1, kp1,
        img2, kp2,
        good_matches[:num_to_draw],
        None,
        flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS
    )

    out_matches_path = os.path.join(out_dir, "matches.png")
    cv2.imwrite(out_matches_path, img_matches)
    print(f"Imagem de correspondências salva em: {out_matches_path}")

    decidir_mesmo_local(kp1, kp2, good_matches)


def listar_imagens_pasta(pasta="img"):
    """Lista arquivos de imagem em uma pasta."""
    if not os.path.isdir(pasta):
        print(f"Pasta '{pasta}' não encontrada.")
        return []

    extensoes_validas = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
    arquivos = []

    for nome in os.listdir(pasta):
        caminho = os.path.join(pasta, nome)
        if os.path.isfile(caminho):
            ext = os.path.splitext(nome)[1].lower()
            if ext in extensoes_validas:
                arquivos.append(nome)

    arquivos.sort()
    return arquivos


def escolher_indice(qtd, mensagem):
    """Lê um índice do usuário (1..qtd)."""
    while True:
        try:
            valor = int(input(mensagem))
            if 1 <= valor <= qtd:
                return valor - 1  
            else:
                print(f"Digite um número entre 1 e {qtd}.")
        except ValueError:
            print("Entrada inválida. Digite um número inteiro.")


if __name__ == "__main__":
    output_dir = "output"

    if len(sys.argv) >= 3:
        img1_path = sys.argv[1]
        img2_path = sys.argv[2]
        processar_imagens(img1_path, img2_path, output_dir)
        sys.exit(0)

    imagens = listar_imagens_pasta("img")

    if not imagens:
        print("Nenhuma imagem encontrada na pasta 'img/'.")
        sys.exit(1)

    print("Imagens disponíveis na pasta 'img/':")
    for i, nome in enumerate(imagens, start=1):
        print(f"{i}: {nome}")

    print("\nEscolha duas imagens pelo número para comparar.")
    idx1 = escolher_indice(len(imagens), "Número da primeira imagem: ")
    idx2 = escolher_indice(len(imagens), "Número da segunda imagem: ")

    while idx2 == idx1:
        print("As duas imagens não podem ser a mesma. Escolha outra.")
        idx2 = escolher_indice(len(imagens), "Número da segunda imagem: ")

    img1_nome = imagens[idx1]
    img2_nome = imagens[idx2]

    img1_path = os.path.join("img", img1_nome)
    img2_path = os.path.join("img", img2_nome)

    print(f"\nComparando:\n - {img1_nome}\n - {img2_nome}")
    processar_imagens(img1_path, img2_path, output_dir)
