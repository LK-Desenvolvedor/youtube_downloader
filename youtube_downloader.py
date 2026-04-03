import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import queue
import os
import yt_dlp

class DownloadManager:
    def __init__(self, max_concurrent=3):
        self.queue = queue.Queue()
        self.max_concurrent = max_concurrent
        self.active_threads = []
        self.stop_flag = False

    def add_download(self, url, output_dir, mode, callback_progress, callback_complete):
        """Adiciona um download à fila com o modo especificado ('audio' ou 'video')"""
        self.queue.put((url, output_dir, mode, callback_progress, callback_complete))
        self._start_if_needed()

    def _start_if_needed(self):
        while len(self.active_threads) < self.max_concurrent and not self.queue.empty():
            thread = threading.Thread(target=self._worker)
            thread.start()
            self.active_threads.append(thread)

    def _worker(self):
        while not self.stop_flag:
            try:
                url, output_dir, mode, progress_cb, complete_cb = self.queue.get(timeout=1)
            except queue.Empty:
                break

            def progress_hook(d):
                if d['status'] == 'downloading':
                    percent = d.get('_percent_str', '0%').strip()
                    progress_cb(percent)
                elif d['status'] == 'finished':
                    progress_cb("100%")
                    complete_cb()

            if mode == 'audio':
                ydl_opts = {
                    'format': 'bestaudio/best',
                    'noplaylist': True,
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                    'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
                    'progress_hooks': [progress_hook],
                    'quiet': True,
                    'no_warnings': True,
                }
            else:
                ydl_opts = {
                    'format': 'best[ext=mp4]',
                    'noplaylist': True,
                    'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
                    'progress_hooks': [progress_hook],
                    'quiet': True,
                    'no_warnings': True,
                }

            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
            except Exception as e:
                progress_cb(f"Erro: {str(e)}")
                complete_cb()

            self.queue.task_done()

        self.active_threads.remove(threading.current_thread())

    def stop(self):
        self.stop_flag = True
        for thread in self.active_threads:
            thread.join(timeout=1)

class YouTubeDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Downloader (Áudio ou Vídeo)")
        self.root.geometry("750x550")
        self.manager = DownloadManager(max_concurrent=3)
        self.download_folder = tk.StringVar(value=os.path.expanduser("~/Downloads"))
        self.urls_to_add = tk.StringVar()
        self.download_mode = tk.StringVar(value="audio")
        self._create_widgets()

    def _create_widgets(self):
        mode_frame = ttk.Frame(self.root, padding=10)
        mode_frame.pack(fill=tk.X)
        ttk.Label(mode_frame, text="Tipo de download:").pack(side=tk.LEFT, padx=(0,10))
        ttk.Radiobutton(mode_frame, text="Áudio (MP3)", variable=self.download_mode, value="audio").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(mode_frame, text="Vídeo (MP4/MKV)", variable=self.download_mode, value="video").pack(side=tk.LEFT, padx=5)
        top_frame = ttk.Frame(self.root, padding=10)
        top_frame.pack(fill=tk.X)
        ttk.Label(top_frame, text="URL do YouTube:").pack(side=tk.LEFT)
        self.url_entry = ttk.Entry(top_frame, textvariable=self.urls_to_add, width=50)
        self.url_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(top_frame, text="Adicionar à fila", command=self.add_url).pack(side=tk.LEFT, padx=5)
        folder_frame = ttk.Frame(self.root, padding=10)
        folder_frame.pack(fill=tk.X)
        ttk.Label(folder_frame, text="Pasta de destino:").pack(side=tk.LEFT)
        self.folder_label = ttk.Label(folder_frame, textvariable=self.download_folder, relief=tk.SUNKEN, width=50)
        self.folder_label.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(folder_frame, text="Escolher pasta", command=self.choose_folder).pack(side=tk.LEFT, padx=5)
        list_frame = ttk.Frame(self.root, padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True)
        self.tree = ttk.Treeview(list_frame, columns=("url", "tipo", "status"), show="headings", height=15)
        self.tree.heading("url", text="URL")
        self.tree.heading("tipo", text="Tipo")
        self.tree.heading("status", text="Status")
        self.tree.column("url", width=400)
        self.tree.column("tipo", width=80)
        self.tree.column("status", width=150)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)
        control_frame = ttk.Frame(self.root, padding=10)
        control_frame.pack(fill=tk.X)
        ttk.Button(control_frame, text="Iniciar Downloads", command=self.start_downloads).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Parar Todos", command=self.stop_downloads).pack(side=tk.LEFT, padx=5)
        self.progress_bar = ttk.Progressbar(self.root, mode='indeterminate')
        self.progress_bar.pack(fill=tk.X, padx=10, pady=5)
        self.download_items = {}

    def add_url(self):
        url = self.urls_to_add.get().strip()
        if not url:
            return
        modo = self.download_mode.get()
        tipo_texto = "Áudio" if modo == "audio" else "Vídeo"
        item_id = self.tree.insert("", tk.END, values=(url, tipo_texto, "Aguardando"))
        self.download_items[item_id] = {
            "url": url,
            "tipo": modo,
            "status": "Aguardando"
        }
        self.urls_to_add.set("")

    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.download_folder.get())
        if folder:
            self.download_folder.set(folder)

    def start_downloads(self):
        for item_id, info in list(self.download_items.items()):
            if info["status"] in ("Aguardando", "Erro"):
                self._update_item_status(item_id, "Baixando...")
                progress_cb = lambda percent, iid=item_id: self._update_progress(iid, percent)
                complete_cb = lambda iid=item_id: self._on_complete(iid)
                self.manager.add_download(
                    info["url"],
                    self.download_folder.get(),
                    info["tipo"],
                    progress_cb,
                    complete_cb
                )

    def _update_item_status(self, item_id, status):
        dados = self.download_items[item_id]
        tipo_texto = "Áudio" if dados["tipo"] == "audio" else "Vídeo"
        self.tree.item(item_id, values=(dados["url"], tipo_texto, status))
        dados["status"] = status

    def _update_progress(self, item_id, percent):
        dados = self.download_items[item_id]
        tipo_texto = "Áudio" if dados["tipo"] == "audio" else "Vídeo"
        self.tree.item(item_id, values=(dados["url"], tipo_texto, f"Baixando {percent}"))

    def _on_complete(self, item_id):
        current_status = self.download_items[item_id]["status"]
        if current_status.startswith("Baixando"):
            self._update_item_status(item_id, "Concluído")

    def stop_downloads(self):
        self.manager.stop()
        messagebox.showinfo("Parado", "Downloads interrompidos.")

    def on_closing(self):
        self.manager.stop()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeDownloaderApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()