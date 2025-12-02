import streamlit as st
import os
import json
import pandas as pd
from datetime import datetime
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.data_sources.source_manager import SourceManager
from src.validator import DataValidator

st.set_page_config(page_title="Suno Data Guardian", layout="wide")

# Suno Identity CSS
st.markdown("""
    <style>
    /* Main Background */
    .stApp {
        background-color: #FFFFFF;
        color: #1A1A1A;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #F8F9FA;
        border-right: 1px solid #E9ECEF;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #1A1A1A !important;
        font-family: 'Inter', sans-serif;
    }
    
    /* Custom Suno Red Button */
    div.stButton > button {
        background-color: #D92525;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    div.stButton > button:hover {
        background-color: #B01E1E;
        color: white;
        border: none;
    }
    
    /* Metrics/Cards */
    [data-testid="stMetricValue"] {
        color: #D92525;
    }
    
    /* Links */
    a {
        color: #D92525 !important;
        text-decoration: none;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #F8F9FA;
        color: #1A1A1A;
    }
    
    /* Status Box - Dark background with white text (Suno style) */
    [data-testid="stStatusWidget"] {
        background-color: #1A1A1A !important;
        border-radius: 4px;
        padding: 1rem;
    }
    [data-testid="stStatusWidget"] div,
    [data-testid="stStatusWidget"] p,
    [data-testid="stStatusWidget"] span {
        color: #FFFFFF !important;
    }
    
    /* File Uploader - Fix text visibility */
    [data-testid="stFileUploader"] label,
    [data-testid="stFileUploader"] label span {
        color: #FFFFFF !important;
    }
    [data-testid="stFileUploader"] section,
    [data-testid="stFileUploader"] section div,
    [data-testid="stFileUploader"] section span,
    [data-testid="stFileUploader"] section small {
        color: #FFFFFF !important;
    }
    
    /* Browse files button */
    [data-testid="stFileUploader"] button {
        background-color: transparent !important;
        border: 1px solid #FFFFFF !important;
        color: #FFFFFF !important;
        padding: 8px 16px !important;
    }
    
    /* Uploaded file name */
    [data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] p {
        color: #1A1A1A !important;
    }
    </style>
    
    <script>
    // Translate file uploader texts to Portuguese
    function translateFileUploader() {
        const uploader = document.querySelector('[data-testid="stFileUploader"]');
        if (!uploader) return;
        
        // Translate "Drag and drop file here" → "Arraste e solte o arquivo aqui"
        // Try multiple selectors to find the drag text element
        const dragSelectors = [
            '[data-testid="stFileUploader"] section > div',
            '[data-testid="stFileUploader"] section div',
            '[data-testid="stFileUploader"] section > div > span',
            '[data-testid="stFileUploader"] section span'
        ];
        
        for (const selector of dragSelectors) {
            const dragText = document.querySelector(selector);
            if (dragText) {
                const text = dragText.textContent || dragText.innerText || '';
                if (text.includes('Drag and drop') || text.includes('drag and drop')) {
                    // Replace text nodes
                    dragText.childNodes.forEach(node => {
                        if (node.nodeType === 3) { // Text node
                            const nodeText = node.textContent || '';
                            if (nodeText.includes('Drag and drop') || nodeText.includes('drag and drop')) {
                                node.textContent = nodeText.replace(/Drag and drop file here/gi, 'Arraste e solte o arquivo aqui');
                            }
                        }
                    });
                    // Also replace innerHTML/textContent directly
                    if (dragText.textContent && dragText.textContent.includes('Drag and drop')) {
                        dragText.textContent = dragText.textContent.replace(/Drag and drop file here/gi, 'Arraste e solte o arquivo aqui');
                    }
                    if (dragText.innerText && dragText.innerText.includes('Drag and drop')) {
                        dragText.innerText = dragText.innerText.replace(/Drag and drop file here/gi, 'Arraste e solte o arquivo aqui');
                    }
                    break;
                }
            }
        }
        
        // Translate "Limit 200MB per file • PDF" → "Limite de 200MB por arquivo • Apenas PDF"
        const limitSelectors = [
            '[data-testid="stFileUploader"] small',
            '[data-testid="stFileUploader"] section small',
            '[data-testid="stFileUploader"] section > small'
        ];
        
        for (const selector of limitSelectors) {
            const limitText = document.querySelector(selector);
            if (limitText) {
                const text = limitText.textContent || limitText.innerText || '';
                if (text.includes('Limit') || text.includes('limit') || text.includes('MB')) {
                    let newText = text
                        .replace(/Limit\s+\d+MB\s+per\s+file/gi, 'Limite de 200MB por arquivo')
                        .replace(/Limit\s+\d+\s*MB\s+per\s+file/gi, 'Limite de 200MB por arquivo')
                        .replace(/\d+\s*MB\s+per\s+file/gi, 'Limite de 200MB por arquivo');
                    
                    // Replace PDF text
                    if (newText.includes('PDF') && !newText.includes('Apenas PDF')) {
                        newText = newText.replace(/PDF/gi, 'Apenas PDF');
                    } else if (!newText.includes('Apenas PDF') && !newText.includes('Limite')) {
                        // If format is different, try to construct it
                        newText = 'Limite de 200MB por arquivo • Apenas PDF';
                    }
                    
                    limitText.textContent = newText;
                    limitText.innerText = newText;
                    break;
                }
            }
        }
        
        // Translate "Browse files" → "Selecionar arquivo"
        const buttonSelectors = [
            '[data-testid="stFileUploader"] button',
            '[data-testid="stFileUploader"] section button',
            '[data-testid="stFileUploader"] button[type="button"]'
        ];
        
        for (const selector of buttonSelectors) {
            const browseBtn = document.querySelector(selector);
            if (browseBtn) {
                const btnText = browseBtn.textContent || browseBtn.innerText || '';
                if (btnText.includes('Browse files') || btnText.includes('Browse') || btnText.trim() === 'Browse files') {
                    browseBtn.textContent = 'Selecionar arquivo';
                    browseBtn.innerText = 'Selecionar arquivo';
                    break;
                }
            }
        }
    }
    
    // Run on load and on mutations with debouncing
    let timeoutId = null;
    function debouncedTranslate() {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(translateFileUploader, 100);
    }
    
    translateFileUploader();
    
    // Observe DOM changes more comprehensively
    const observer = new MutationObserver((mutations) => {
        let shouldTranslate = false;
        mutations.forEach((mutation) => {
            if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
                mutation.addedNodes.forEach((node) => {
                    if (node.nodeType === 1 && (
                        node.querySelector && (
                            node.querySelector('[data-testid="stFileUploader"]') ||
                            node.getAttribute('data-testid') === 'stFileUploader'
                        )
                    )) {
                        shouldTranslate = true;
                    }
                });
            }
        });
        if (shouldTranslate) {
            debouncedTranslate();
        }
    });
    
    observer.observe(document.body, { 
        childList: true, 
        subtree: true,
        characterData: true
    });
    
    // Also run on DOMContentLoaded and after a short delay
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => {
            setTimeout(translateFileUploader, 500);
        });
    } else {
        setTimeout(translateFileUploader, 500);
    }
    </script>
""", unsafe_allow_html=True)

# Header with Logo/Brand feel
st.markdown("""
    <div style="display: flex; align-items: center; gap: 15px; margin-bottom: 20px;">
        <h1 style='font-family: "Inter", sans-serif; font-weight: 300; font-size: 40px; margin: 0; padding: 0; white-space: nowrap;'>
            <span style='color: #D92525; font-weight: 400;'>(</span><span style='color: #4A4A4A; letter-spacing: 2px;'>SUNO</span><span style='color: #D92525; font-weight: 400;'>)</span>
        </h1>
        <h1 style='font-family: "Inter", sans-serif; font-weight: 600; font-size: 40px; margin: 0; padding: 0; color: #1A1A1A;'>
            Data Guardian
        </h1>
    </div>
""", unsafe_allow_html=True)
    
st.markdown("### Validação Multi-Fonte: Fundamentus + FNET + Yahoo Finance + PDF Fallback")

# Sidebar
st.sidebar.header("Configurações")
ticker = st.sidebar.text_input("Ticker (Yahoo)", "WEGE3")
cnpj = st.sidebar.text_input("CNPJ (FNET)", "84.429.695/0001-11") # WEG CNPJ Example
year = st.sidebar.number_input("Ano do Balanço", min_value=2020, max_value=datetime.now().year, value=2023)

# Initialize modules
source_manager = SourceManager()
validator = DataValidator()

# Session state
if 'pdf_path' not in st.session_state:
    st.session_state.pdf_path = None
if 'multi_source_result' not in st.session_state:
    st.session_state.multi_source_result = None

# PDF Upload (Optional Fallback)
st.sidebar.markdown("---")
st.sidebar.subheader("PDF (Opcional)")
uploaded_file = st.sidebar.file_uploader("Upload Manual (Fallback)", type="pdf", label_visibility="collapsed")
if uploaded_file:
    save_path = os.path.join("data", "balancos", uploaded_file.name)
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    st.session_state.pdf_path = save_path
    st.sidebar.success("PDF Carregado!")

# Main Action
if st.button("Buscar e Validar Dados"):
    with st.status("Executando Pipeline...", expanded=True) as status:
        st.write("1. Consultando Fundamentus...")
        st.write("2. Consultando FNET...")
        st.write("3. Consultando Yahoo Finance...")
        
        # Execute Source Manager
        result = source_manager.get_financials(cnpj, ticker, year, st.session_state.pdf_path)
        st.session_state.multi_source_result = result
        
        st.write("4. Analisando Divergências...")
        if "PDF" in result["sources_used"]:
            st.warning("Divergências detectadas! PDF Fallback foi acionado.")
        else:
            st.success("Fontes primárias consistentes. PDF não foi necessário.")
            
        st.write("5. Gerando Relatório Final com IA...")
        try:
            validation_report = validator.validate_multi_source(result)
            st.session_state.validation_report = validation_report
        except Exception as e:
            st.error(f"Erro ao gerar relatório com IA: {str(e)}")
            st.session_state.validation_report = {"error": str(e)}
        
        status.update(label="Processo Concluído!", state="complete", expanded=False)

# Helper for formatting
def format_currency_br(value):
    if value is None:
        return "N/A"
    try:
        val = float(value)
        return f"R$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except:
        return str(value)

# Display Results
if st.session_state.multi_source_result:
    res = st.session_state.multi_source_result
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Comparação de Fontes")
        st.caption("Fundamentus | FNET | Yahoo | PDF")
        
        # Create comparison dataframe
        data = []
        fields = ["receita_liquida", "lucro_liquido", "ebitda", "patrimonio_liquido", "ativo_total"]
        for f in fields:
            row = {
                "Campo": f,
                "Fundamentus": format_currency_br(res["fundamentus"].get(f)),
                "FNET": format_currency_br(res["fnet"].get(f)),
                "Yahoo": format_currency_br(res["yahoo"].get(f)),
                "PDF": format_currency_br(res["pdf"].get(f)),
                "Consolidado": format_currency_br(res["merged"].get(f)),
                "Confiança": res["confidence"].get(f)
            }
            data.append(row)
        
        df_comp = pd.DataFrame(data)
        st.dataframe(df_comp, width="stretch")
        
    with col2:
        st.subheader("Análise da IA")
        if hasattr(st.session_state, 'validation_report') and st.session_state.validation_report:
            report = st.session_state.validation_report
            
            # Check if there's an error in the validation
            if "error" in report:
                st.error(f"❌ Erro na validação com IA: {report['error']}")
                st.warning("💡 Verifique se a variável OPENAI_API_KEY está configurada corretamente.")
            else:
                # Display each field analysis
                has_content = False
                for field, details in report.items():
                    if isinstance(details, dict) and field != "resumo_geral":
                        has_content = True
                        color = "green" if "Alta" in details.get("confianca", "") else "orange"
                        val_formatted = format_currency_br(details.get('valor_escolhido'))
                        st.markdown(f"**{field}**: :{color}[{val_formatted}]")
                        st.caption(f"Fonte: {details.get('fonte')} | Razão: {details.get('razao')}")
                
                # Display summary if available
                if "resumo_geral" in report:
                    st.info(report["resumo_geral"])
                
                # If no content was displayed, show a message
                if not has_content and "resumo_geral" not in report:
                    st.warning("⚠️ Nenhuma análise disponível. O relatório pode estar vazio.")
        else:
            st.info("ℹ️ Execute a validação para ver a análise da IA.")

    with st.expander("Ver JSON Bruto"):
        st.json(res)
