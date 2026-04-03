# YouTube Desktop Downloader

Um aplicativo desktop com interface gráfica para baixar áudio ou vídeos do YouTube no formato MP3 e mp4, com suporte a fila de downloads concorrentes.

![Tela principal](interface-1.jpeg) 

## Funcionalidades

- Download de áudio em MP3 (192kbps) ou vídeo completo em mp4.
- Interface com lista de downloads, e tipo de mídia.
- Fila de até 3 downloads simultâneos.
- Escolha da pasta de destino.
- Progresso por item.
- Botão para parar todos os downloads.

## Requisitos

- Python 3.6 ou superior
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [FFmpeg](https://ffmpeg.org/)

## Instalação

1. Clone o repositório:
   ```cmd
   git clone https://github.com/seu-usuario/youtube-audio-downloader.git
   cd youtube-audio-downloader
   pip install yt-dlp

2. Na tela:
   Baixe de ffmpeg.org e adicione ao PATH

3. Execute:   
   No cmd; python youtube_downloader.py
