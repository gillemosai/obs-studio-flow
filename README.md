<div align="center">

<img src="assets/logo/studio-flow-logo.png" alt="Studio Flow" width="560">

# 🎬 obs-studio-flow

**Deixe o OBS com cara de estúdio: câmera que desliza entre layouts, formato circular, quadrado ou retangular, zoom que segue o mouse e fundo trocado com IA, tudo no teclado numérico.**

[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue.svg)](LICENSE)
[![OBS Studio](https://img.shields.io/badge/OBS_Studio-28%2B-302E31?logo=obsstudio&logoColor=white)](#-instalação)
[![Linux](https://img.shields.io/badge/Linux-FCC624?logo=linux&logoColor=black)](#-linux)
[![Windows](https://img.shields.io/badge/Windows-0078D4)](#-windows)
[![Lua](https://img.shields.io/badge/Lua-2C2D72?logo=lua&logoColor=white)](studio-flow.lua)
[![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)](#-studio-flow-matting-fundo-com-ia)
[![NVIDIA CUDA](https://img.shields.io/badge/NVIDIA-CUDA-76B900?logo=nvidia&logoColor=white)](#-studio-flow-matting-fundo-com-ia)
[![PRs bem-vindos](https://img.shields.io/badge/PRs-bem--vindos-brightgreen.svg)](#-como-contribuir)
[![Stars](https://img.shields.io/github/stars/gillemosai/obs-studio-flow?style=social)](https://github.com/gillemosai/obs-studio-flow/stargazers)
[![Último commit](https://img.shields.io/github/last-commit/gillemosai/obs-studio-flow)](https://github.com/gillemosai/obs-studio-flow/commits)

[Veja funcionando](#-veja-funcionando) · [Instalação](#-instalação) · [Atalhos](#️-atalhos) · [Fundo com IA](#-studio-flow-matting-fundo-com-ia) · [Problemas](#-solução-de-problemas) · [English](#-english)

© 2026 **Gil Lemos** · [gillemosai.com](https://gillemosai.com)

<img src="docs/demo-layouts.gif" alt="Animação: a câmera desliza entre os cantos, troca de formato, vai para o lado a lado, tela cheia e o zoom segue o mouse" width="800">

<sub>Prévia dos layouts gerada com a mesma geometria e a mesma animação do script (pessoa ilustrativa no lugar da webcam).</sub>

</div>

---

## 🤔 O problema

Programas de gravação como o Meld Studio têm a câmera que desliza com suavidade de um canto para o outro, formatos arredondados e zoom que acompanha o mouse. No OBS, para fazer isso você precisa montar várias cenas e trocar entre elas com cortes secos. E os removedores de fundo gratuitos deixam a borda serrilhada e somem com o cabelo.

O **Studio Flow** resolve isso dentro do próprio OBS, que é gratuito e de código aberto: tudo acontece numa cena só, com animações suaves comandadas pelo teclado numérico. Ele vem com um removedor de fundo próprio, com IA, que recorta você com qualidade profissional.

## ✨ O que ele faz

| Recurso | Como funciona |
|---|---|
| 🎥 **Layouts animados** | Câmera nos 4 cantos, embaixo no centro, tela cheia, lado a lado ou escondida, sempre com uma animação suave em vez de corte seco. |
| ⚪ **Formato da câmera** | Círculo, quadrado ou retângulo, com cantos arredondados e borda colorida. A troca também é animada. |
| 🔍 **Zoom no mouse** | Aproxima a tela onde está o cursor e acompanha o mouse com suavidade. Ideal para tutoriais. |
| 🧑‍💻 **Fundo com IA** | O **Studio Flow Matting** recorta você com o modelo Robust Video Matting na placa de vídeo, com cabelo e bordas bem definidos, e coloca o fundo que você escolher. |
| 🖼️ **Fundos à sua escolha** | Um fundo para o cenário e outro para trás de você, com desfoque e escurecimento ajustáveis. Cinco fundos de tecnologia já vêm prontos. |
| ⌨️ **Teclado numérico** | Todos os comandos já vêm configurados, e você pode trocar qualquer tecla. |
| 🎙️ **Voz profissional** | Um clique aplica redução de ruído, compressor e limitador no microfone. |
| 🪄 **Montagem automática** | O instalador cria as cenas, o fundo e os filtros sozinho. |

## 👀 Veja funcionando

| Câmera no canto (`3`) | Lado a lado (`6`) |
|---|---|
| <img src="docs/layout-canto.png" alt="Tela do tutorial com a câmera em círculo no canto inferior direito" width="420"> | <img src="docs/layout-lado-a-lado.png" alt="Tela à esquerda e câmera à direita, com fundo de tecnologia azul" width="420"> |
| **Embaixo, no centro, formato quadrado (`2` e `/`)** | **Zoom que segue o mouse (`0`)** |
| <img src="docs/layout-centro.png" alt="Câmera quadrada com cantos arredondados embaixo, no centro" width="420"> | <img src="docs/layout-zoom.png" alt="Tela ampliada 2x no ponto onde está o cursor" width="420"> |

Todas as trocas são animadas (0,6 s por padrão, com os estilos *Suave*, *Elegante* ou *Com mola*). O mapa completo do teclado:

<div align="center">
<img src="docs/teclado-numerico.png" alt="Mapa do teclado numérico: cada tecla coloca a câmera em um layout diferente" width="640">
</div>

## 📥 Instalação

**Requisitos:** OBS Studio 28 ou mais novo (recomendado 30+). Para o fundo com IA: placa NVIDIA. No Linux, use a sessão **X11** (no Wayland o OBS não lê o mouse nem os atalhos globais).

### 🐧 Linux

Testado no **Zorin OS 18** com **OBS 32**. Funciona em Ubuntu, Mint e derivados.

**1.** Instale o OBS oficial (recomendado em vez do Flatpak). Depois abra o OBS uma vez e feche:
```bash
sudo add-apt-repository -y ppa:obsproject/obs-studio
sudo apt update && sudo apt install -y obs-studio
```

**2.** Baixe e instale o Studio Flow com o OBS fechado:
```bash
git clone https://github.com/gillemosai/obs-studio-flow.git /tmp/obs-studio-flow && bash /tmp/obs-studio-flow/instalar-linux.sh
```
> Sem `git`? Baixe o ZIP (botão **Code > Download ZIP**), extraia e rode `bash instalar-linux.sh` dentro da pasta.

O instalador:
- copia o projeto para `~/obs-studio-flow`;
- instala e registra o script no OBS, sem precisar da janela de Scripts;
- encontra a sua webcam;
- deixa o cenário para ser **montado automaticamente** quando o OBS abrir;
- oferece instalar o **Studio Flow Matting** (fundo com IA, cerca de 2,5 GB).

**3.** Abra o **Studio Flow Estúdio** no menu de aplicativos. Ele liga o Matting e abre o OBS já usando a placa NVIDIA. Se você não instalou o Matting, abra o OBS normalmente.

**Atualizar:** rode o comando do passo 2 de novo, com o OBS fechado. Suas cenas e o Matting instalado são mantidos.

### 🪟 Windows

**1.** Instale o [OBS Studio](https://obsproject.com).

**2.** Baixe este repositório (botão **Code > Download ZIP**) e extraia para uma pasta fixa, por exemplo `C:\Users\SEU_USUARIO\Documents\obs-studio-flow`.

**3.** No OBS, abra **Ferramentas > Scripts**, clique em **`+`** e escolha `studio-flow.lua`.

**4.** Clique em **Montar cenário completo**.

**5.** *(Opcional, fundo com IA)* Instale o [Python 3](https://www.python.org/downloads/) marcando **Add python.exe to PATH**, dê dois cliques em `matting\instalar-matting-windows.bat` e depois abra `matting\iniciar-matting.bat`. No OBS, troque a webcam para **OBS Virtual Camera**.

## 🚀 Primeiro uso

Quando o cenário é montado, o script cria:

```
Studio Flow                 ← cena que você grava
   ├─ Studio Flow - Câmera  ← (cena) webcam + fundo atrás de você
   ├─ Captura de tela
   └─ Studio Flow - Fundo   ← fundo do cenário (aparece no lado a lado)
Studio Flow - Câmera
   ├─ Webcam  (ou a Studio Flow Cam, com o Matting)
   └─ Studio Flow - Fundo da Câmera
```

1. Se a webcam ou a tela não aparecerem, clique duas vezes nelas e escolha o dispositivo ou o monitor.
2. Ligue o **Num Lock** e aperte as teclas do teclado numérico.

## ⌨️ Atalhos

| Tecla | Ação |
|---|---|
| `7` `9` `1` `3` | Câmera nos cantos |
| `2` | Câmera embaixo, no centro |
| `5` | Câmera em tela cheia |
| `4` / `6` | Lado a lado (câmera à esquerda / direita) |
| `8` | Só a tela (a câmera desliza para fora) |
| `0` | Zoom no mouse, liga e desliga |
| `+` / `−` | Mais / menos zoom |
| `,` (Del) | Trava o zoom no lugar / volta a seguir o mouse |
| `/` | Troca o formato: círculo, quadrado, retângulo |
| `*` | Alterna para a cena extra (abertura, encerramento) |

Para trocar qualquer tecla, ou usar um botão lateral do mouse, abra **Arquivo > Configurações > Teclas de atalho** e procure por "Studio Flow".

> 💡 Os atalhos do OBS são **globais**: funcionam com o OBS minimizado, o que é ótimo para tutoriais. Mas, se você digitar no teclado numérico em outro programa com o OBS aberto, a câmera também se mexe. Se isso atrapalhar, troque por combinações com `Ctrl`.

## 🧑‍💻 Studio Flow Matting (fundo com IA)

Os removedores de fundo comuns usam modelos leves: a borda fica serrilhada, o cabelo some e o contorno treme. O **Studio Flow Matting** usa o modelo **Robust Video Matting** na placa de vídeo:

- **Cabelo e bordas bem definidos**, com transição suave.
- **Sem tremedeira:** o modelo usa os quadros anteriores para manter o contorno estável.
- **Sem borda colorida:** ele recalcula a cor da borda, tirando o reflexo do fundo antigo.
- **5 modos:** imagem de fundo, desfoque, cor sólida, verde (para Chroma Key) ou **original** (câmera sem remover o fundo e sem usar a placa de vídeo, o mais rápido).

Ele lê a webcam, recorta você, coloca o fundo e entrega tudo numa **câmera virtual** (`Studio Flow Cam` no Linux, `OBS Virtual Camera` no Windows) que o OBS enxerga como uma webcam comum.

**Escolha os fundos pelo próprio OBS:** no painel do Studio Flow (**Ferramentas > Scripts**) há duas opções separadas, **Fundo do cenário** e **Fundo atrás de você**, com os fundos prontos ou a sua própria imagem, além dos controles de **desfoque** e **escurecer**. O Matting troca na hora, sem reiniciar.

| Tecla na janela de prévia | Ação |
|---|---|
| `F` | Troca a imagem de fundo (coloque as suas em `matting/fundos/`) |
| `D` | Desfoque do fundo (efeito de lente de câmera) |
| `S` | Escurece o fundo para você ficar em destaque |
| `M` | Troca o modo: fundo, verde, desfoque, cor |
| `E` | Espelha a imagem |
| `+` / `−` | Borda mais firme / mais suave |
| `Q` | Fecha (as escolhas ficam salvas) |

Opções úteis: `--modelo maximo` (recorte ainda melhor de cabelo, mais pesado), `--camera /dev/video2`, `--listar-cameras`, `--largura 1280 --altura 720` (mais leve).

## ⚙️ Configurações do script

Todas aparecem no painel do Studio Flow e mudam **ao vivo**, com animação:

- **Cenário:** cena principal, câmera, tela e webcam do Linux.
- **Câmera e formato:** formato, layout inicial, tamanho no canto, margem, arredondamento, borda e cor, zoom e posição do rosto, proporção do lado a lado.
- **Movimento:** duração e estilo (*Suave*, *Elegante* ou *Com mola*).
- **Zoom no mouse:** zoom inicial, passo do `+`/`−`, velocidade, suavidade e posição do monitor (para quem usa mais de uma tela).
- **Extras:** fundos, desfoque e escurecimento, cena extra, voz profissional no microfone.

**Mais de um monitor?** Informe a posição do monitor gravado (por exemplo, `X = 1920` para um segundo monitor à direita de um Full HD). Se usar escala do Windows (125%, 150%), preencha a largura e a altura reais.

## 🎞️ Gravação recomendada (RTX 3060 ou similar)

| Opção | Valor |
|---|---|
| Formato | **MKV** (depois *Arquivo > Remuxar* para MP4) |
| Codificador | **NVIDIA NVENC H.264** ou HEVC |
| Controle de taxa | **CQP**, nível 18 a 20 |
| Resolução | 1920×1080, **60 FPS** para tutoriais de tela |

## 🩺 Solução de problemas

| Problema | Solução |
|---|---|
| As teclas não fazem nada | Ligue o **Num Lock** e confira em *Configurações > Teclas de atalho*. No Linux, use a sessão **X11**. |
| O zoom não segue o mouse | No Linux precisa ser **X11**. Com mais de um monitor, ajuste a posição X/Y. |
| O OBS fecha ao abrir *Ferramentas > Scripts* | Atualize o Studio Flow. A partir da v1.1.1 a interface não usa emojis, que travavam o Qt 6.4 no Linux. |
| O botão `+` dos Scripts não abre (OBS Flatpak) | Use o `instalar-linux.sh`, que registra o script sozinho. |
| O fundo de tecnologia não aparece atrás de mim | Abra o Studio Flow Matting e use a webcam *Studio Flow Cam* no OBS. Sem o Matting, o fundo aparece só no lado a lado (`4` e `6`). |
| A câmera aparece preta | Espere uns segundos: o OBS reconecta quando a câmera virtual do Matting fica pronta. |
| A webcam congela ou "desconecta" | Ligue a webcam numa porta USB direto no computador, sem hub ou extensão. |
| O Secure Boot bloqueou a câmera virtual | O `instalar-matting-linux.sh` mostra os passos para liberar o módulo. |
| Quero desfazer tudo | No painel, clique em **Remover filtros do Studio Flow** e remova o script. |

Mensagens de diagnóstico ficam em **Ferramentas > Scripts > Registro de scripts**.

## 🤝 Como contribuir

Toda ajuda é bem-vinda, principalmente **relatos de outras distribuições, webcams e placas de vídeo**:

1. Instale e teste no seu computador (Windows ou Linux)
2. Copie as mensagens de **Ferramentas > Scripts > Registro de scripts**
3. [Abra uma issue](https://github.com/gillemosai/obs-studio-flow/issues) dizendo se funcionou ou não

Pull requests com novos layouts, fundos, traduções ou suporte a macOS também são bem-vindos.

## 🙏 Créditos

**Fundo com IA:** o Studio Flow Matting usa o modelo [**Robust Video Matting**](https://github.com/PeterL1n/RobustVideoMatting), de Shanchuan Lin e colaboradores, distribuído sob a licença GPL-3.0. O modelo não vem neste repositório: ele é baixado do projeto original na primeira execução.

**OBS Studio:** [obsproject.com](https://obsproject.com). O Studio Flow é um projeto independente e não tem ligação com o OBS Project.

Este projeto adiciona os layouts animados, os formatos da câmera, o zoom no mouse, a integração do matting com câmera virtual, os fundos, os instaladores e a montagem automática do cenário.

## 🌎 English

**Studio Flow turns OBS into a smooth recording studio:** the camera glides between layouts, switches between circle, square and rectangle, the screen zooms where your mouse is, and the background behind you is replaced with AI. Everything runs from the numeric keypad.

**Linux** (tested on Zorin OS 18 with OBS 32, X11 session). With OBS closed:

```bash
git clone https://github.com/gillemosai/obs-studio-flow.git /tmp/obs-studio-flow && bash /tmp/obs-studio-flow/instalar-linux.sh
```

The installer registers the script, finds your webcam, builds the scene automatically on the next OBS launch and offers to install **Studio Flow Matting** (AI background removal with Robust Video Matting on NVIDIA GPUs, ~2.5 GB).

**Windows:** download the ZIP, then in OBS go to *Tools > Scripts > +* and pick `studio-flow.lua`, then click *Montar cenário completo*. For AI background removal, install Python 3 and run `matting\instalar-matting-windows.bat`.

**Keys** (Num Lock on): `7 9 1 3` corners · `2` bottom center · `5` full-screen camera · `4 6` side by side · `8` screen only · `0` mouse zoom · `+ −` zoom level · `/` camera shape · `*` extra scene.

## ⚠️ Aviso

O Studio Flow é um projeto independente, sem ligação com o OBS Project ou com o Meld Studio. Os fundos de tecnologia e a logo são originais, criados para o projeto.

## 📄 Licença

[MIT](LICENSE). Use, modifique e compartilhe, mantendo o crédito a **[Gil Lemos](https://gillemosai.com)**. O modelo Robust Video Matting, baixado pelo Matting, mantém a licença GPL-3.0 original.

---

<div align="center">

### Feito por Gil Lemos

Eu traduzo tecnologia e inteligência artificial em soluções práticas: automações, apps e ferramentas para quem quer usar tecnologia sem complicação.

**Conheça meus outros projetos ou fale comigo sobre o seu:**

[![gillemosai.com](https://img.shields.io/badge/🌐_gillemosai.com-Conheça_meus_projetos-6C3BFF?style=for-the-badge)](https://gillemosai.com)

Se este projeto te ajudou, deixe uma ⭐. Isso ajuda outras pessoas que gravam tutoriais a encontrá-lo.

</div>
