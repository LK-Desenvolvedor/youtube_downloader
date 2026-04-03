## Visão geral

O projeto é dividido em duas classes principais:

- **`DownloadManager`** – gerencia a fila de downloads, concorrência e threading.
- **`YouTubeDownloaderApp`** – interface gráfica e interação com o usuário.

O fluxo de dados é unidirecional: UI → gerenciador → threads de download → callbacks → UI.

### `DownloadManager`

Responsável pela lógica de concorrência e fila.

 `add_download()` - Adiciona um download à fila e inicia workers se houver capacidade
 `_worker()` - Executado em cada thread. Pega um item da fila e chama yt-dlp
 `stop()` - Interrompe todas as threads em execução 

**Atributos importantes**:
- `queue.Queue` – fila thread-safe com URLs e callbacks
- `max_concurrent` – número máximo de downloads simultâneos (padrão 3)
- `active_threads` – lista de threads ativas

**Decisão de design**: Usamos `threading` em vez de `asyncio` porque o yt-dlp é síncrono e a interface Tkinter já tem seu próprio loop de eventos.

### `YouTubeDownloaderApp`

Gerencia a interface Tkinter.

 `add_url()` - Lê o campo de texto e insere um item na `Treeview`
 `start_downloads()` - Itera sobre itens pendentes e os adiciona ao `DownloadManager` 
 `_update_progress()` - Callback chamado pelo manager para atualizar o percentual na lista 
 `_on_complete()` - Callback chamado ao final de cada download

**Armazenamento de estado**: O dicionário `self.download_items` mapeia o ID do item da `Treeview` para seus dados (URL, status). Isso permite atualizações eficientes sem percorrer a lista toda.

## Fluxo de um download

1. Usuário seleciona o modo (Áudio/Vídeo) e adiciona uma URL → criado item na tabela com status "Aguardando" e o tipo correspondente.
2. Clica "Iniciar Downloads" → para cada item com status "Aguardando", chama `manager.add_download()` passando o modo.
3. `DownloadManager` coloca o item na fila e inicia uma thread (se houver slot livre).
4. A thread executa `_worker()`:
   - Pega o item da fila.
   - Configura `yt-dlp` com as opções adequadas ao modo e um `progress_hook`.
   - Chama `ydl.download([url])`.
   - O hook chama `progress_cb(percent)` a cada atualização.
   - Ao final, chama `complete_cb()`.
5. A UI recebe os callbacks e atualiza o status do item correspondente.

## Tratamento de erros

- Se `yt-dlp` lançar uma exceção, o status do item é alterado para "Erro: <mensagem>".
- O manager não interrompe os outros downloads em caso de erro individual.
- `stop_flag` é usada para sinalizar threads finalizarem suavemente.

## Dependências externas

- **yt-dlp** – responsável por extrair informações e baixar o stream de áudio.
- **FFmpeg** – convertido o formato baixado para MP3.