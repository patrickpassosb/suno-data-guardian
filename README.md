# Suno Data Guardian

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.0+-red.svg)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**Plataforma de validação de dados financeiros utilizando Inteligência Artificial e múltiplas fontes de dados abertos.**

🚀 **[Acesse a aplicação online](https://suno-data-guardian.streamlit.app/)**

---

## 📋 Sobre o Projeto

O **Suno Data Guardian** é uma solução desenvolvida para o **Suno AI Challenge** que automatiza e valida dados financeiros de empresas brasileiras através de múltiplas fontes confiáveis. O sistema utiliza IA para detectar divergências e garantir a confiabilidade dos dados extraídos.

### 🎯 Problema Resolvido

- ❌ Download manual de PDFs de balanços financeiros
- ❌ Validação manual de dados entre diferentes fontes
- ❌ Inconsistências entre fontes de dados
- ❌ Processo lento e sujeito a erros humanos

### ✅ Solução

- ✅ **Validação Multi-Fonte Automática**: Fundamentus → FNET → Yahoo Finance → PDF (fallback)
- ✅ **Detecção Inteligente de Divergências**: Compara automaticamente as fontes e aciona fallback quando detecta diferenças >5%
- ✅ **Análise com IA**: Validação semântica usando GPT-4o-mini e embeddings
- ✅ **Interface Profissional**: Streamlit com identidade visual Suno
- ✅ **Pipeline Completo em Segundos**: Da extração à validação

---

## 🚀 Funcionalidades

### 🔍 Validação Multi-Fonte
O sistema consulta múltiplas fontes em ordem de prioridade:

1. **Fundamentus** (Primária) - Web scraping de dados estáticos HTML
2. **FNET** (Secundária) - Dados oficiais da CVM
3. **Yahoo Finance** (Terciária) - Dados internacionais
4. **PDF** (Fallback) - Extração via IA quando há divergências

### 🤖 Inteligência Artificial

- **Embeddings**: `text-embedding-3-large` para busca semântica
- **Validação**: `gpt-4o-mini` para análise e validação de dados
- **RAG (Retrieval-Augmented Generation)**: Busca contextual em documentos PDF

### 📊 Dados Extraídos

- Receita Líquida
- Lucro Líquido
- EBITDA
- Patrimônio Líquido
- Ativo Total
- Margem Líquida
- Dívida Líquida
- ROE, ROIC

### 🎨 Interface Streamlit

- Design profissional com identidade visual Suno (#D92525)
- Comparação visual entre fontes
- Relatório de confiança por campo
- Análise detalhada da IA

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────┐
│                    Interface Streamlit                  │
│                  (Identidade Visual Suno)               │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                   Source Manager                        │
│          (Orquestração de Fontes de Dados)              │
└─────────────────────────────────────────────────────────┘
          │              │              │              │
          ▼              ▼              ▼              ▼
    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
    │Fundamentus│    │  FNET   │    │  Yahoo  │    │   PDF   │
    │(Primária) │    │(Secund.)│    │(Terciar)│    │(Fallback)│
    └─────────┘    └─────────┘    └─────────┘    └─────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│              Validador com IA (GPT-4o-mini)             │
│        Detecção de Divergências + Análise Semântica    │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                   Relatório Final                       │
│     Dados Consolidados + Confiança + Recomendações     │
└─────────────────────────────────────────────────────────┘
```

---

## 🛠️ Instalação

### Pré-requisitos

- **Python 3.10+**
- **UV** (gerenciador de pacotes moderno)
- **Chave de API da OpenAI**

### 1. Instalar UV

```bash
# Windows (PowerShell)
irm https://astral.sh/uv/install.ps1 | iex

# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Clonar o Repositório

```bash
git clone https://github.com/patrickpassosb/suno-data-guardian.git
cd suno-data-guardian
```

### 3. Instalar Dependências

```bash
# UV cria o ambiente virtual automaticamente
uv sync
```

### 4. Configurar Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
OPENAI_API_KEY=sk-...
```

---

## 🖥️ Como Usar

### Interface Gráfica (Recomendado)

```bash
uv run streamlit run src/ui_app.py
```

**Passo a passo:**

1. Acesse `http://localhost:8501`
2. Insira o **Ticker** (ex: `WEGE3`)
3. Insira o **CNPJ** (ex: `84.429.695/0001-11`)
4. Selecione o **Ano** do balanço
5. Clique em **"Buscar e Validar Dados"**
6. Visualize a comparação entre fontes e a análise da IA

### Linha de Comando (CLI)

```bash
uv run python src/main.py --company "Klabin" --year 2023
```

**Opções:**
- `--company`: Nome da empresa
- `--year`: Ano do balanço
- `--pdf`: Caminho para PDF local (opcional)

---

## 📁 Estrutura do Projeto

```
suno-data-guardian/
├── src/
│   ├── data_sources/          # Fontes de dados
│   │   ├── fundamentus_source.py   # Web scraping Fundamentus
│   │   ├── fnet_source.py          # API FNET (CVM)
│   │   ├── yahoo_source.py         # Yahoo Finance
│   │   ├── pdf_source.py           # Extração PDF com IA
│   │   └── source_manager.py       # Orquestração de fontes
│   ├── ui_app.py              # Interface Streamlit
│   ├── validator.py           # Validação com IA
│   ├── cvm_downloader.py      # Download de PDFs da CVM
│   ├── embeddings.py          # Geração de embeddings
│   ├── vectorstore.py         # Armazenamento vetorial
│   ├── pdf_loader.py          # Carregamento de PDFs
│   ├── chunker.py             # Divisão de textos
│   └── main.py                # CLI principal
├── docs/                      # Documentação
├── data/balancos/             # PDFs baixados
├── pyproject.toml             # Dependências
├── .env.example               # Exemplo de variáveis de ambiente
└── README.md
```

---

## 🔧 Tecnologias Utilizadas

| Tecnologia | Uso |
|------------|-----|
| **Python 3.10+** | Linguagem principal |
| **Streamlit** | Interface web interativa |
| **OpenAI API** | GPT-4o-mini + Embeddings |
| **BeautifulSoup4 + lxml** | Web scraping (Fundamentus) |
| **yfinance** | Dados do Yahoo Finance |
| **pdfplumber** | Extração de texto de PDFs |
| **pandas + numpy** | Processamento de dados |
| **scikit-learn** | Busca vetorial (cosine similarity) |
| **python-dotenv** | Gerenciamento de variáveis de ambiente |

---

## 🎯 Impacto para Suno

### Antes
- ⏱️ Horas de trabalho manual
- 📄 Download manual de PDFs
- ❌ Validação manual sujeita a erros
- 🔍 Difícil detectar inconsistências

### Depois
- ⚡ Pipeline completo em **segundos**
- 🤖 Automação total do processo
- ✅ Validação multi-fonte com IA
- 🎯 Detecção automática de divergências
- 📊 Relatórios de confiança por campo

---

## 🗺️ Roadmap

- [ ] Suporte a mais tickers e empresas internacionais
- [ ] Cache de dados para reduzir chamadas às APIs
- [ ] Exportação de relatórios em PDF/Excel
- [ ] Dashboard de histórico de validações
- [ ] API REST para integração com outros sistemas
- [ ] Suporte a análise de múltiplos períodos (trimestral/anual)

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Para contribuir:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

---

## 📄 Licença

Este projeto foi desenvolvido para o **Suno AI Challenge**.

---

## 👤 Autor

**Patrick Passos**

- GitHub: [@patrickpassosb](https://github.com/patrickpassosb)
- LinkedIn: [Patrick Passos](https://www.linkedin.com/in/patrickpassosb/)

---

## 🙏 Agradecimentos

- **Suno Research** pelo desafio e oportunidade
- **Comunidade Python** pelas bibliotecas open-source

---

<div align="center">
  <strong>Desenvolvido para o Suno AI Challenge</strong>
</div>
