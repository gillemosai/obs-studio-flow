#!/usr/bin/env bash
# ============================================================================
#  Studio Flow Matting — instalador Linux (Ubuntu, Zorin, Mint e derivados)
#  Instala Python + PyTorch (CUDA), a câmera virtual (v4l2loopback) e o modelo.
#  Uso:  bash instalar-matting-linux.sh
# ============================================================================
set -e
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="$AQUI/.venv"
DEV_NUM=10

echo ""
echo "🧑‍💻 Studio Flow Matting — instalador Linux"
echo "--------------------------------------------"

# 1) Pacotes do sistema
echo "▶ Instalando pacotes do sistema (vai pedir sua senha)..."
sudo apt update -qq
sudo apt install -y python3 python3-venv python3-pip v4l2loopback-dkms v4l2loopback-utils

# 2) Câmera virtual permanente: /dev/video10 = Studio Flow Cam, /dev/video11 = OBS Virtual Camera
echo "▶ Configurando a câmera virtual..."
echo "options v4l2loopback devices=2 video_nr=${DEV_NUM},$((DEV_NUM+1)) card_label=\"Studio Flow Cam\",\"OBS Virtual Camera\" exclusive_caps=1,1" | \
  sudo tee /etc/modprobe.d/studio-flow-cam.conf >/dev/null
echo "v4l2loopback" | sudo tee /etc/modules-load.d/studio-flow-cam.conf >/dev/null
if lsmod | grep -q v4l2loopback; then
  sudo modprobe -r v4l2loopback 2>/dev/null || {
    echo "⚠ A câmera virtual está em uso. Feche o OBS e rode este instalador de novo."; exit 1; }
fi
if ! sudo modprobe v4l2loopback 2>/tmp/sf-modprobe.log; then
  if grep -qi "key was rejected\|required key" /tmp/sf-modprobe.log; then
    echo "❌ O Secure Boot bloqueou o módulo da câmera virtual."
    echo "   Rode: sudo mokutil --import /var/lib/shim-signed/mok/MOK.der"
    echo "   Crie uma senha, reinicie, escolha 'Enroll MOK' e rode este instalador de novo."
  else
    cat /tmp/sf-modprobe.log
  fi
  exit 1
fi
echo "✔ Câmera virtual pronta em /dev/video${DEV_NUM}"

# 3) Ambiente Python isolado
echo "▶ Criando ambiente Python (pode levar alguns minutos: o PyTorch tem ~2,5 GB)..."
python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q torch opencv-python numpy pyvirtualcam
"$VENV/bin/python" -c "import torch; print('✔ PyTorch', torch.__version__, '| GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'NÃO encontrada (vai usar o processador)')"

# 4) Modelos
"$VENV/bin/python" "$AQUI/studio_flow_matting.py" --baixar-modelos

# 5) Atalho no menu de aplicativos
chmod +x "$AQUI/iniciar-matting.sh"
mkdir -p "$HOME/.local/share/applications"
cat > "$HOME/.local/share/applications/studio-flow-matting.desktop" <<EOF
[Desktop Entry]
Name=Studio Flow Matting
Comment=Remoção de fundo da webcam para o OBS
Exec=bash "$AQUI/iniciar-matting.sh"
Icon=$(dirname "$AQUI")/assets/logo/studio-flow-256.png
Terminal=true
Type=Application
Categories=AudioVideo;Video;
EOF

# 6) Aponta a webcam do Studio Flow no OBS para a Studio Flow Cam (se o OBS estiver fechado)
if pgrep -x obs >/dev/null 2>&1 || pgrep -f com.obsproject.Studio >/dev/null 2>&1; then
  echo "ℹ OBS aberto: troque a webcam para 'Studio Flow Cam' manualmente (dois cliques na webcam)."
else
  python3 - "/dev/video${DEV_NUM}" <<'PY'
import json, glob, os, sys
dev = sys.argv[1]
for cfg in (os.path.expanduser("~/.config/obs-studio"), os.path.expanduser("~/.var/app/com.obsproject.Studio/config/obs-studio")):
    for f in glob.glob(os.path.join(cfg, "basic", "scenes", "*.json")):
        try: d = json.load(open(f, encoding="utf-8"))
        except Exception: continue
        if not isinstance(d, dict) or "sources" not in d: continue
        mudou = False
        for s in d["sources"]:
            if s.get("name") == "Studio Flow - Webcam" and s.get("id") == "v4l2_input":
                s.setdefault("settings", {})["device_id"] = dev; mudou = True
        for e in d.get("modules", {}).get("scripts-tool", []):
            if e.get("path", "").endswith("studio-flow.lua"):
                e.setdefault("settings", {})["webcam_device"] = dev; mudou = True
        if mudou:
            json.dump(d, open(f, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
            print(f"✔ OBS configurado para usar a Studio Flow Cam ({os.path.basename(f)})")
PY
fi

# 7) Atalho "Studio Flow Estúdio": abre o Matting + OBS na placa NVIDIA
RAIZ="$(dirname "$AQUI")"
chmod +x "$RAIZ/iniciar-estudio.sh" 2>/dev/null || true
cat > "$HOME/.local/share/applications/studio-flow-estudio.desktop" <<EOF2
[Desktop Entry]
Name=Studio Flow Estúdio
Comment=Abre o Studio Flow Matting e o OBS juntos
Exec=bash "$RAIZ/iniciar-estudio.sh"
Icon=$RAIZ/assets/logo/studio-flow-256.png
Terminal=false
Type=Application
Categories=AudioVideo;Video;
EOF2

echo ""
echo "🎉 Pronto!"
echo "   Abra 'Studio Flow Estúdio' no menu de aplicativos: ele liga o Matting e o OBS juntos."
echo "   (Ou abra só o 'Studio Flow Matting' e, no OBS, use a webcam 'Studio Flow Cam' /dev/video${DEV_NUM})"
echo ""
