# NIM Console

A lightweight desktop chat client for NVIDIA NIM APIs, built entirely with Python's standard library.

NIM Console provides a simple, dependency-free interface for chatting with NVIDIA NIM models without needing a web frontend, database, Docker, or additional Python packages.

## Features

* 💬 Multi-turn conversations
* 🤖 NVIDIA NIM model selection
* 🔄 Automatically fetch available models from the NIM API
* 🌡️ Adjustable temperature
* 🎯 Configurable maximum output tokens
* 📎 Text and code file attachments
* 🖼️ Image attachments for compatible multimodal models
* 🔑 NVIDIA API key support through the UI or `NVIDIA_API_KEY`
* ⚡ Background API requests to keep the interface responsive
* 🖥️ Simple Tkinter desktop interface
* 📦 Python standard library only

## Supported Attachments

### Text & Code

Supports common formats including:

`.txt` `.md` `.csv` `.json` `.py` `.js` `.ts` `.html` `.css` `.xml` `.yaml` `.yml` `.toml` `.log` `.sql` `.java` `.c` `.cpp` `.h` `.rs` `.go` `.sh`

### Images

* PNG
* JPEG
* WEBP
* GIF

Attachments are limited to **180 KB** per file.

## Requirements

* Python 3
* An NVIDIA API key
* Internet connection

No external Python packages are required.

## Getting Started

Clone the repository:

```bash
git clone https://github.com/MrMamamia/nim-console.git
cd nim-console
```

Run the application:

```bash
python nim_console.py
```

Enter your NVIDIA API key in the sidebar and select a model.

You can also provide your API key through an environment variable:

```bash
NVIDIA_API_KEY=your_api_key
```

On Windows PowerShell:

```powershell
$env:NVIDIA_API_KEY="your_api_key"
python nim_console.py
```

## Configuration

The sidebar provides controls for:

* **Model** — Select or enter an NVIDIA NIM model.
* **Temperature** — Adjust response randomness from 0 to 1.
* **Max tokens** — Set the maximum number of generated tokens.

Use **Refresh available models** to retrieve the models available to your API key.

## How It Works

NIM Console communicates directly with NVIDIA's NIM API using Python's built-in HTTP libraries.

API requests run in a background thread, while a thread-safe queue passes results back to the Tkinter interface. This keeps the application responsive while waiting for model responses.

## Project Goals

NIM Console is intentionally small.

The goal is to provide a straightforward desktop interface for NVIDIA NIM without the overhead of a large AI frontend or a collection of external dependencies.

## License

This project is licensed under the **MIT License**.

See [`LICENSE`](LICENSE) for details.
