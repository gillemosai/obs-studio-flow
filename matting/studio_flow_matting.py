#!/usr/bin/env python3
"""
Studio Flow Matting — remoção de fundo de alta qualidade para o OBS
====================================================================
Usa o modelo Robust Video Matting (RVM) na placa de vídeo para recortar você
da webcam com bordas suaves e cabelo bem definido, coloca o fundo que você
escolher e entrega o resultado numa câmera virtual que o OBS enxerga.

Funciona em Windows e Linux. Autor: Gil Lemos (@gillemosai) — Licença MIT.
Modelo RVM: Shanchuan Lin et al. (GPL-3.0) — https://github.com/PeterL1n/RobustVideoMatting

Teclas na janela de prévia:
  F  troca a imagem de fundo        M  troca o modo (fundo / verde / desfoque / cor / original)
  E  espelha a imagem               B  liga/desliga a prévia ampliada
  D  desfoque do fundo (efeito de câmera profissional)
  S  escurece o fundo (você fica em destaque)
  + / -  borda mais firme / mais suave
  Q ou ESC  fecha

Modo "original": a câmera passa direto, sem remover o fundo e sem usar o modelo
(não gasta placa de vídeo, é o mais rápido). Use: --modo original
"""
import argparse
import glob
import json
import os
import platform
import sys
import threading
import time
import urllib.request
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)

import cv2
import numpy as np
import torch
import torch.nn.functional as F

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
PASTA_MODELOS = os.path.join(AQUI, "modelos")
CONFIG = os.path.join(AQUI, "config.json")
IS_WIN = platform.system() == "Windows"
IS_LINUX = platform.system() == "Linux"

URL_BASE = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/"
MODELOS = {"rapido": "mobilenetv3", "maximo": "resnet50"}
MODOS = ["fundo", "verde", "desfoque", "cor", "original"]

PADRAO = {
    "camera": "auto",
    "largura": 1920,
    "altura": 1080,
    "fps": 30,
    "modelo": "rapido",
    "modo": "fundo",
    "fundo": "",
    "cor": "#0A1430",
    "qualidade": 0,          # 0 = automático
    "borda": 1.0,            # >1 deixa a borda mais firme, <1 mais suave
    "espelhar": False,
    "dispositivo_virtual": "/dev/video10" if IS_LINUX else "",
    "preview": True,
    "desfoque_fundo": 0,     # 0 = nítido; 4 a 10 deixa o fundo com cara de câmera profissional
    "escurecer_fundo": 0,    # 0 a 80 (%): escurece o fundo para você ficar em destaque
}

# O Studio Flow (script do OBS) escreve aqui a imagem escolhida para trás da pessoa
ARQ_FUNDO_OBS = os.path.join(os.path.expanduser("~"), ".studio-flow-fundo-camera.txt")


def log(msg):
    print(f"[Studio Flow Matting] {msg}", flush=True)


# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------
def carregar_config():
    cfg = dict(PADRAO)
    if os.path.exists(CONFIG):
        try:
            with open(CONFIG, encoding="utf-8") as f:
                cfg.update(json.load(f))
        except Exception as e:
            log(f"Aviso: config.json inválido ({e}), usando padrões.")
    return cfg


CHAVES_DA_PREVIA = ("modo", "fundo", "borda", "espelhar", "desfoque_fundo", "escurecer_fundo")


def salvar_config(cfg):
    """Salva só o que pode ser mudado na janela de prévia, sem apagar edições feitas no arquivo."""
    atual = {}
    if os.path.exists(CONFIG):
        try:
            with open(CONFIG, encoding="utf-8") as f:
                atual = json.load(f)
        except Exception:
            atual = {}
    for k in PADRAO:
        atual.setdefault(k, PADRAO[k])
    for k in CHAVES_DA_PREVIA:
        atual[k] = cfg.get(k, atual.get(k))
    try:
        with open(CONFIG, "w", encoding="utf-8") as f:
            json.dump(atual, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def listar_fundos():
    exts = ("*.png", "*.jpg", "*.jpeg", "*.webp", "*.bmp")
    arquivos = []
    for pasta in (os.path.join(RAIZ, "assets"), os.path.join(AQUI, "fundos")):
        for e in exts:
            arquivos += glob.glob(os.path.join(pasta, e))
    return sorted(set(arquivos))


# ---------------------------------------------------------------------------
# Modelo
# ---------------------------------------------------------------------------
def caminho_modelo(nome, precisao):
    return os.path.join(PASTA_MODELOS, f"rvm_{MODELOS[nome]}_{precisao}.torchscript")


def baixar_modelo(nome, precisao):
    os.makedirs(PASTA_MODELOS, exist_ok=True)
    destino = caminho_modelo(nome, precisao)
    if os.path.exists(destino) and os.path.getsize(destino) > 1_000_000:
        return destino
    url = URL_BASE + os.path.basename(destino)
    log(f"Baixando modelo {os.path.basename(destino)} (só na primeira vez)...")
    tmp = destino + ".part"
    urllib.request.urlretrieve(url, tmp)
    os.replace(tmp, destino)
    return destino


def carregar_modelo(nome, dispositivo):
    precisao = "fp16" if dispositivo.type == "cuda" else "fp32"
    arquivo = baixar_modelo(nome, precisao)
    modelo = torch.jit.load(arquivo, map_location=dispositivo)
    modelo.eval()
    try:
        modelo = torch.jit.freeze(modelo)
    except Exception:
        pass
    dtype = torch.float16 if precisao == "fp16" else torch.float32
    return modelo, dtype


# ---------------------------------------------------------------------------
# Câmera (lê em uma thread para nunca atrasar)
# ---------------------------------------------------------------------------
class Camera:
    def __init__(self, origem, largura, altura, fps):
        backend = cv2.CAP_DSHOW if IS_WIN else (cv2.CAP_V4L2 if IS_LINUX else cv2.CAP_ANY)
        if isinstance(origem, str) and origem.isdigit():
            origem = int(origem)
        self.cap = cv2.VideoCapture(origem, backend)
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(origem)
        if not self.cap.isOpened():
            raise RuntimeError(f"Não consegui abrir a câmera '{origem}'. Use --listar-cameras.")
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, largura)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, altura)
        self.cap.set(cv2.CAP_PROP_FPS, fps)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.frame = None
        self.novo = threading.Event()
        self.rodando = True
        self.t = threading.Thread(target=self._loop, daemon=True)
        self.t.start()

    def _loop(self):
        while self.rodando:
            ok, f = self.cap.read()
            if ok:
                self.frame = f
                self.novo.set()
            else:
                time.sleep(0.01)

    def ler(self, timeout=1.0):
        if not self.novo.wait(timeout):
            return None
        self.novo.clear()
        return self.frame

    def fechar(self):
        self.rodando = False
        self.t.join(timeout=1)
        self.cap.release()


def listar_cameras():
    achadas = []
    if IS_LINUX:
        for dev in sorted(glob.glob("/dev/video*"), key=lambda d: int(d.replace("/dev/video", "") or 0)):
            nome = ""
            try:
                with open(f"/sys/class/video4linux/{os.path.basename(dev)}/name") as f:
                    nome = f.read().strip()
            except Exception:
                pass
            cap = cv2.VideoCapture(dev, cv2.CAP_V4L2)
            ok = cap.isOpened() and cap.read()[0]
            cap.release()
            if ok:
                achadas.append((dev, nome))
    else:
        for i in range(8):
            cap = cv2.VideoCapture(i, cv2.CAP_DSHOW if IS_WIN else cv2.CAP_ANY)
            ok = cap.isOpened() and cap.read()[0]
            cap.release()
            if ok:
                achadas.append((str(i), f"Câmera {i}"))
    return achadas


def escolher_camera_auto(dispositivo_virtual):
    """Prefere uma webcam USB externa; a câmera embutida do notebook fica como reserva."""
    reais = []
    for dev, nome in listar_cameras():
        low = nome.lower()
        if dev == dispositivo_virtual or any(x in low for x in ("loopback", "virtual", "studio flow", "dummy")):
            continue
        reais.append((dev, low))
    for dev, low in reais:
        if not any(x in low for x in ("integrated", "integrada", "built-in", "internal")):
            return dev
    return reais[0][0] if reais else "0"


# ---------------------------------------------------------------------------
# Composição
# ---------------------------------------------------------------------------
def cor_hex(h):
    h = h.lstrip("#")
    if len(h) != 6:
        h = "0A1430"
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def imagem_cobrindo(caminho, w, h):
    img = cv2.imread(caminho, cv2.IMREAD_COLOR)
    if img is None:
        return None
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    nw, nh = int(round(iw * s)), int(round(ih * s))
    img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    x, y = (nw - w) // 2, (nh - h) // 2
    return cv2.cvtColor(img[y:y + h, x:x + w], cv2.COLOR_BGR2RGB)


def para_tensor(rgb, dispositivo, dtype):
    return torch.from_numpy(rgb).to(dispositivo, non_blocking=True).permute(2, 0, 1).unsqueeze(0).to(dtype).div_(255)


def desfocar(src):
    _, _, h, w = src.shape
    p = F.interpolate(src, size=(max(1, h // 16), max(1, w // 16)), mode="area")
    p = F.avg_pool2d(F.pad(p, (2, 2, 2, 2), mode="replicate"), 5, stride=1)
    return F.interpolate(p, size=(h, w), mode="bilinear", align_corners=False)


class Compositor:
    def __init__(self, cfg, dispositivo, dtype, w, h):
        self.cfg, self.dev, self.dtype, self.w, self.h = cfg, dispositivo, dtype, w, h
        self.fundos = listar_fundos()
        self.idx = 0
        if cfg["fundo"] and os.path.exists(cfg["fundo"]):
            if cfg["fundo"] not in self.fundos:
                self.fundos.insert(0, cfg["fundo"])
            self.idx = self.fundos.index(cfg["fundo"])
        self.bg = None
        self.carregar_fundo()

    def carregar_fundo(self):
        self.bg = None
        if self.fundos:
            img = imagem_cobrindo(self.fundos[self.idx], self.w, self.h)
            if img is not None:
                blur = int(self.cfg.get("desfoque_fundo", 0) or 0)
                if blur > 0:
                    k = blur * 4 + 1
                    img = cv2.GaussianBlur(img, (k, k), 0)
                esc = max(0, min(90, int(self.cfg.get("escurecer_fundo", 0) or 0)))
                if esc > 0:
                    img = (img.astype(np.float32) * (1 - esc / 100.0)).clip(0, 255).astype(np.uint8)
                self.bg = para_tensor(np.ascontiguousarray(img), self.dev, self.dtype)
                self.cfg["fundo"] = self.fundos[self.idx]

    def usar_fundo(self, caminho):
        if not caminho or not os.path.exists(caminho):
            return
        if caminho not in self.fundos:
            self.fundos.insert(0, caminho)
        self.idx = self.fundos.index(caminho)
        if self.cfg["modo"] != "original":  # no modo original o fundo escolhido só fica guardado
            self.cfg["modo"] = "fundo"
        self.carregar_fundo()
        log(f"Fundo escolhido no OBS: {os.path.basename(caminho)}")

    def proximo_fundo(self):
        if self.fundos:
            self.idx = (self.idx + 1) % len(self.fundos)
            self.carregar_fundo()
            log(f"Fundo: {os.path.basename(self.fundos[self.idx])}")

    def fundo_para(self, src):
        modo = self.cfg["modo"]
        if modo == "fundo" and self.bg is not None:
            return self.bg
        if modo == "desfoque":
            return desfocar(src)
        if modo == "verde":
            c = [0.0, 1.0, 0.0]
        else:
            c = cor_hex(self.cfg["cor"])
        return torch.tensor(c, device=self.dev, dtype=self.dtype).view(1, 3, 1, 1)

    def compor(self, src, fgr, pha):
        g = float(self.cfg.get("borda", 1.0))
        if abs(g - 1.0) > 1e-3:
            pha = pha.clamp(0, 1).pow(g)
        bg = self.fundo_para(src)
        return fgr * pha + bg * (1 - pha)


# ---------------------------------------------------------------------------
# Loop principal
# ---------------------------------------------------------------------------
def qualidade_auto(w, h):
    return float(min(1.0, max(0.125, 480.0 / max(w, h))))


def processar_quadro(modelo, rec, rgb, cfg, comp, dev, dtype, ratio):
    if cfg["modo"] == "original":  # sem recorte: devolve a câmera como veio (mais rápido)
        return rgb, rec
    src = para_tensor(rgb, dev, dtype)
    with torch.inference_mode():
        fgr, pha, *rec = modelo(src, *rec, ratio)
        out = comp.compor(src, fgr, pha)
        out = out.clamp_(0, 1).mul_(255).byte()[0].permute(1, 2, 0).contiguous().cpu().numpy()
    return out, rec


def ajustar_quadro(frame_bgr, w, h, espelhar):
    fh, fw = frame_bgr.shape[:2]
    if (fw, fh) != (w, h):
        s = max(w / fw, h / fh)
        nw, nh = int(round(fw * s)), int(round(fh * s))
        frame_bgr = cv2.resize(frame_bgr, (nw, nh), interpolation=cv2.INTER_LINEAR)
        x, y = (nw - w) // 2, (nh - h) // 2
        frame_bgr = frame_bgr[y:y + h, x:x + w]
    if espelhar:
        frame_bgr = cv2.flip(frame_bgr, 1)
    return np.ascontiguousarray(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB))


def abrir_camera_virtual(cfg, w, h):
    try:
        import pyvirtualcam
    except ImportError:
        log("pyvirtualcam não instalado — rodando só com a prévia.")
        return None
    kw = {}
    if IS_LINUX and cfg.get("dispositivo_virtual"):
        kw["device"] = cfg["dispositivo_virtual"]
    try:
        cam = pyvirtualcam.Camera(width=w, height=h, fps=cfg["fps"], fmt=pyvirtualcam.PixelFormat.RGB, **kw)
        log(f"Câmera virtual ativa: {cam.device}  →  no OBS escolha este dispositivo na webcam.")
        return cam
    except Exception as e:
        log(f"ERRO ao abrir a câmera virtual: {e}")
        if IS_LINUX:
            log("Rode de novo o instalar-matting-linux.sh (ele configura o v4l2loopback).")
        else:
            log("No Windows a câmera virtual usa a 'OBS Virtual Camera'. Não inicie a câmera virtual do próprio OBS.")
        return None


def rodar(cfg):
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if dev.type == "cuda":
        log(f"Placa de vídeo: {torch.cuda.get_device_name(0)}")
        torch.backends.cudnn.benchmark = True
    else:
        log("AVISO: rodando no processador (sem CUDA). Vai funcionar, mas devagar.")

    w, h = int(cfg["largura"]), int(cfg["altura"])
    modelo, dtype = carregar_modelo(cfg["modelo"], dev)
    ratio = float(cfg["qualidade"]) or qualidade_auto(w, h)
    log(f"Modelo: {cfg['modelo']} · {w}x{h} · qualidade {ratio:.3f}")

    origem = cfg["camera"]
    if origem == "auto":
        origem = escolher_camera_auto(cfg.get("dispositivo_virtual", ""))
    log(f"Webcam: {origem}")
    cam = Camera(origem, w, h, cfg["fps"])
    vcam = abrir_camera_virtual(cfg, w, h)
    comp = Compositor(cfg, dev, dtype, w, h)
    rec = [None] * 4

    janela = "Studio Flow Matting (Q para sair)"
    if cfg["preview"]:
        cv2.namedWindow(janela, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(janela, 640, 360)
    grande = False
    t0, n, fps_txt = time.time(), 0, 0.0
    obs_mtime, prox_checagem = 0.0, 0.0

    def checar_fundo_obs():
        nonlocal obs_mtime
        try:
            m = os.path.getmtime(ARQ_FUNDO_OBS)
        except OSError:
            return
        if m != obs_mtime:
            obs_mtime = m
            try:
                with open(ARQ_FUNDO_OBS, encoding="utf-8") as f:
                    linhas = [l.strip() for l in f.read().splitlines()]
                if len(linhas) >= 3:
                    cfg["desfoque_fundo"] = int(float(linhas[1] or 0))
                    cfg["escurecer_fundo"] = int(float(linhas[2] or 0))
                if linhas and linhas[0]:
                    comp.usar_fundo(linhas[0])
            except Exception as e:
                log(f"Aviso: não consegui ler o fundo escolhido no OBS ({e})")

    checar_fundo_obs()
    try:
        while True:
            frame = cam.ler()
            if time.time() >= prox_checagem:
                prox_checagem = time.time() + 1.0
                checar_fundo_obs()
            if frame is None:
                continue
            rgb = ajustar_quadro(frame, w, h, cfg["espelhar"])
            out, rec = processar_quadro(modelo, rec, rgb, cfg, comp, dev, dtype, ratio)
            if vcam is not None:
                vcam.send(out)
            n += 1
            if time.time() - t0 >= 1.0:
                fps_txt, n, t0 = n / (time.time() - t0), 0, time.time()
            if cfg["preview"]:
                pw = 1280 if grande else 640
                prev = cv2.resize(cv2.cvtColor(out, cv2.COLOR_RGB2BGR), (pw, int(pw * h / w)))
                info = f"{fps_txt:4.1f} fps | {cfg['modo']} | F fundo  D desfoque  S escurecer  M modo  E espelhar  +/- borda  Q sair"
                cv2.putText(prev, info, (10, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3, cv2.LINE_AA)
                cv2.putText(prev, info, (10, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
                cv2.imshow(janela, prev)
                k = cv2.waitKey(1) & 0xFF
                if k in (ord("q"), ord("Q"), 27):
                    break
                if cv2.getWindowProperty(janela, cv2.WND_PROP_VISIBLE) < 1:
                    break
                if k in (ord("f"), ord("F")):
                    comp.proximo_fundo()
                elif k in (ord("m"), ord("M")):
                    cfg["modo"] = MODOS[(MODOS.index(cfg["modo"]) + 1) % len(MODOS)]
                    log(f"Modo: {cfg['modo']}")
                elif k in (ord("e"), ord("E")):
                    cfg["espelhar"] = not cfg["espelhar"]
                elif k in (ord("d"), ord("D")):
                    cfg["desfoque_fundo"] = (int(cfg.get("desfoque_fundo", 0)) + 3) % 12
                    comp.carregar_fundo(); log(f"Desfoque do fundo: {cfg['desfoque_fundo']}")
                elif k in (ord("s"), ord("S")):
                    cfg["escurecer_fundo"] = (int(cfg.get("escurecer_fundo", 0)) + 15) % 75
                    comp.carregar_fundo(); log(f"Escurecer fundo: {cfg['escurecer_fundo']}%")
                elif k in (ord("b"), ord("B")):
                    grande = not grande
                elif k in (ord("+"), ord("=")):
                    cfg["borda"] = round(min(3.0, cfg["borda"] + 0.1), 2); log(f"Borda: {cfg['borda']}")
                elif k in (ord("-"), ord("_")):
                    cfg["borda"] = round(max(0.3, cfg["borda"] - 0.1), 2); log(f"Borda: {cfg['borda']}")
    except KeyboardInterrupt:
        pass
    finally:
        cam.fechar()
        if vcam is not None:
            vcam.close()
        cv2.destroyAllWindows()
        salvar_config(cfg)
        log("Encerrado. Suas escolhas foram salvas em config.json.")


def teste_imagem(cfg, entrada, saida):
    """Processa uma foto (para testar sem webcam)."""
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    img = cv2.imread(entrada)
    if img is None:
        raise SystemExit(f"Não consegui abrir {entrada}")
    h, w = img.shape[:2]
    modelo, dtype = carregar_modelo(cfg["modelo"], dev)
    comp = Compositor(cfg, dev, dtype, w, h)
    rgb = np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    rec = [None] * 4
    ratio = float(cfg["qualidade"]) or qualidade_auto(w, h)
    for _ in range(3):  # o RVM melhora com alguns quadros (memória temporal)
        out, rec = processar_quadro(modelo, rec, rgb, cfg, comp, dev, dtype, ratio)
    cv2.imwrite(saida, cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
    log(f"Imagem salva em {saida}")


def main():
    cfg = carregar_config()
    ap = argparse.ArgumentParser(description="Studio Flow Matting — remoção de fundo de alta qualidade para o OBS")
    ap.add_argument("--camera", help="índice (0, 1...) ou caminho (/dev/video2). Padrão: auto")
    ap.add_argument("--largura", type=int)
    ap.add_argument("--altura", type=int)
    ap.add_argument("--fps", type=int)
    ap.add_argument("--modelo", choices=list(MODELOS), help="rapido (leve) ou maximo (melhor cabelo, mais pesado)")
    ap.add_argument("--modo", choices=MODOS)
    ap.add_argument("--fundo", help="imagem de fundo")
    ap.add_argument("--cor", help="cor de fundo no modo 'cor', ex.: #0A1430")
    ap.add_argument("--qualidade", type=float, help="0 = automático; maior = mais detalhe e mais pesado")
    ap.add_argument("--borda", type=float, help="1.0 normal; >1 mais firme; <1 mais suave")
    ap.add_argument("--desfoque-fundo", dest="desfoque_fundo", type=int, help="0 nítido; 4 a 10 efeito de lente")
    ap.add_argument("--escurecer-fundo", dest="escurecer_fundo", type=int, help="0 a 80 (%%)")
    ap.add_argument("--espelhar", action="store_true", default=None)
    ap.add_argument("--dispositivo-virtual", dest="dispositivo_virtual", help="Linux: /dev/video10")
    ap.add_argument("--sem-preview", dest="preview", action="store_false", default=None)
    ap.add_argument("--listar-cameras", action="store_true")
    ap.add_argument("--baixar-modelos", action="store_true", help="só baixa os modelos e sai")
    ap.add_argument("--teste-imagem", nargs=2, metavar=("ENTRADA", "SAIDA"))
    a = ap.parse_args()

    for k, v in vars(a).items():
        if k in cfg and v is not None:
            cfg[k] = v

    if a.listar_cameras:
        for dev, nome in listar_cameras():
            print(f"  {dev}   {nome}")
        return
    if a.baixar_modelos:
        prec = "fp16" if torch.cuda.is_available() else "fp32"
        for m in MODELOS:
            baixar_modelo(m, prec)
        log("Modelos prontos.")
        return
    if a.teste_imagem:
        teste_imagem(cfg, *a.teste_imagem)
        return
    rodar(cfg)


if __name__ == "__main__":
    main()
