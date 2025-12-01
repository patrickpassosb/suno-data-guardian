# Suno Data Guardian

Plataforma de validação de dados financeiros utilizando Inteligência Artificial e Dados Abertos da CVM.

## 🚀 Funcionalidades

- **Download Automático CVM**: Busca balanços (DFP/ITR) diretamente da fonte oficial.
- **Extração de Dados**: Processamento de PDFs com `pdfplumber`.
- **Inteligência Artificial**:
  - Embeddings: `text-embedding-3-large`
  - Validação: `gpt-4o-mini`
- **Interface Gráfica**: Streamlit para fácil interação.
- **Validação Cruzada**: Compara dados extraídos do PDF com valores esperados (JSON).

## 🛠️ Instalação

1. **Pré-requisitos**:
   - Python 3.10+
   - `uv` (gerenciador de pacotes)
   - Chave de API da OpenAI

2. **Instalar UV** (se ainda não tiver):
   ```bash
   # Windows (PowerShell)
   irm https://astral.sh/uv/install.ps1 | iex
   
   # macOS/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **Setup**:
   ```bash
   # Clonar repositório
   git clone ...
   cd suno-data-guardian

   # Instalar dependências (UV cria o ambiente virtual automaticamente)
   uv sync
   ```

3. **Configuração**:
   - Crie um arquivo `.env` na raiz:
     ```env
     OPENAI_API_KEY=sk-...
     ```

## 🖥️ Como Rodar

### Interface Gráfica (Recomendado)
```bash
uv run streamlit run src/ui_app.py
```
1. Digite o nome da empresa (ex: "Klabin").
2. Clique em "1. Buscar PDF na CVM".
3. Após o download, clique em "2. Validar Dados".

### Linha de Comando (CLI)
```bash
uv run python src/main.py --company "Klabin" --year 2023
```

## 🏗️ Estrutura do Projeto

- `src/cvm_downloader.py`: Integração com dados abertos da CVM.
- `src/ui_app.py`: Frontend em Streamlit.
- `src/validator.py`: Lógica de validação com LLM.
- `data/balancos/`: Armazenamento local de PDFs baixados.

## 🎯 Impacto para Suno
- **Automação**: Fim do download manual de PDFs.
- **Confiabilidade**: Validação semântica de dados financeiros.
- **Agilidade**: Pipeline completo em segundos.
