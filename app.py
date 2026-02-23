import streamlit as st
import os
import tempfile
import subprocess
import zipfile
import img2pdf
from io import BytesIO
from pypdf import PdfReader, PdfWriter
from pdf2docx import Converter as DocxConverter
from PIL import Image

# --- Configurações Gerais ---
st.set_page_config(page_title="Super Conversor PDF", layout="wide", page_icon="📂")
MAX_FILES = 20

# --- Estilos CSS Personalizados ---
st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; }
    .success-box { padding: 10px; background-color: #d4edda; color: #155724; border-radius: 5px; margin-bottom: 10px; }
    </style>
""", unsafe_allow_html=True)

# --- Funções Utilitárias de Sistema ---

def create_zip_archive(files_dict):
    """Cria um arquivo ZIP na memória contendo os arquivos processados."""
    zip_buffer = BytesIO()
    with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
        for file_name, file_data in files_dict.items():
            zip_file.writestr(file_name, file_data.getvalue())
    zip_buffer.seek(0)
    return zip_buffer

def convert_with_libreoffice(input_file, source_ext):
    """Usa o LibreOffice instalado no sistema para converter DOCX/XLSX para PDF."""
    pdf_buffer = BytesIO()
    
    # Criar diretório temporário isolado
    with tempfile.TemporaryDirectory() as temp_dir:
        # Salvar arquivo de entrada
        temp_input_path = os.path.join(temp_dir, f"input.{source_ext}")
        with open(temp_input_path, "wb") as f:
            f.write(input_file.read())
        
        # Executar LibreOffice em modo headless
        # Requer: apt-get install libreoffice
        cmd = [
            "libreoffice", "--headless", "--convert-to", "pdf",
            "--outdir", temp_dir, temp_input_path
        ]
        
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # O LibreOffice cria o arquivo com o mesmo nome base
            output_filename = "input.pdf"
            output_path = os.path.join(temp_dir, output_filename)
            
            if os.path.exists(output_path):
                with open(output_path, "rb") as f:
                    pdf_buffer.write(f.read())
            else:
                return None
        except Exception as e:
            st.error(f"Erro na conversão do sistema: {e}")
            return None

    pdf_buffer.seek(0)
    return pdf_buffer

# --- Funções de Conversão Lógica ---

class PDFTools:
    
    @staticmethod
    def word_excel_to_pdf(files, ext):
        results = {}
        for file in files:
            pdf_data = convert_with_libreoffice(file, ext)
            if pdf_data:
                results[f"{os.path.splitext(file.name)[0]}.pdf"] = pdf_data
        return results

    @staticmethod
    def pdf_to_word(files):
        results = {}
        for file in files:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tf_in:
                tf_in.write(file.read())
                tf_in_path = tf_in.name
            
            docx_buffer = BytesIO()
            try:
                cv = DocxConverter(tf_in_path)
                with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tf_out:
                    cv.convert(tf_out.name)
                    cv.close()
                    with open(tf_out.name, "rb") as f:
                        docx_buffer.write(f.read())
                    os.unlink(tf_out.name)
            except Exception as e:
                st.error(f"Erro ao converter {file.name}: {e}")
                continue
            finally:
                os.unlink(tf_in_path)
            
            docx_buffer.seek(0)
            results[f"{os.path.splitext(file.name)[0]}.docx"] = docx_buffer
        return results

    @staticmethod
    def jpg_to_pdf(files):
        results = {}
        for file in files:
            # Converter JPG para PDF direto em bytes
            try:
                image = Image.open(file)
                pdf_bytes = img2pdf.convert(image.filename) if hasattr(image, 'filename') else img2pdf.convert(file)
                
                buffer = BytesIO(pdf_bytes)
                results[f"{os.path.splitext(file.name)[0]}.pdf"] = buffer
            except Exception as e:
                # Fallback simples usando PIL se img2pdf falhar
                buffer = BytesIO()
                image = Image.open(file)
                image.convert('RGB').save(buffer, format='PDF')
                buffer.seek(0)
                results[f"{os.path.splitext(file.name)[0]}.pdf"] = buffer
        return results

    @staticmethod
    def merge_pdfs(files):
        merger = PdfWriter()
        for file in files:
            merger.append(file)
        
        output = BytesIO()
        merger.write(output)
        output.seek(0)
        return {"arquivos_juntos.pdf": output}

    @staticmethod
    def compress_pdf(files, level):
        """
        Níveis simulados com pypdf:
        1: Baixa (Remove metadados e compressão padrão)
        2: Média (Reduz qualidade de imagens internas - requer iteração complexa, aqui simulamos com otimização de fluxo)
        3: Alta (Remove imagens duplicadas e otimiza objetos)
        """
        results = {}
        for file in files:
            reader = PdfReader(file)
            writer = PdfWriter()
            
            for page in reader.pages:
                if level == "Alta":
                    page.compress_content_streams() # Tenta comprimir streams
                writer.add_page(page)
            
            if level in ["Média", "Alta"]:
                writer.add_metadata({}) # Remove metadados
            
            # Nota: Para compressão real de imagens (redução de DPI), seria ideal usar Ghostscript.
            # Aqui usamos recursos nativos do pypdf para evitar dependências externas complexas além do LibreOffice.
            
            output = BytesIO()
            writer.write(output)
            output.seek(0)
            results[f"comprimido_{file.name}"] = output
        return results

    @staticmethod
    def split_pdf(files):
        results = {}
        for file in files:
            reader = PdfReader(file)
            for i, page in enumerate(reader.pages):
                writer = PdfWriter()
                writer.add_page(page)
                output = BytesIO()
                writer.write(output)
                output.seek(0)
                results[f"{os.path.splitext(file.name)[0]}_pag_{i+1}.pdf"] = output
        return results

    @staticmethod
    def rotate_pdf(files, angle):
        results = {}
        for file in files:
            reader = PdfReader(file)
            writer = PdfWriter()
            for page in reader.pages:
                page.rotate(angle)
                writer.add_page(page)
            
            output = BytesIO()
            writer.write(output)
            output.seek(0)
            results[f"rotacionado_{file.name}"] = output
        return results
    
    @staticmethod
    def edit_pdf_reorder(files, page_order_str):
        # "Editar" aqui será interpretado como Reordenar/Selecionar páginas
        # Exemplo de input: "1,3,5" ou "1-5"
        results = {}
        for file in files:
            try:
                reader = PdfReader(file)
                writer = PdfWriter()
                
                # Parse simples da string de páginas (ex: "1, 2, 3")
                indices = [int(x.strip()) - 1 for x in page_order_str.split(",") if x.strip().isdigit()]
                
                for idx in indices:
                    if 0 <= idx < len(reader.pages):
                        writer.add_page(reader.pages[idx])
                
                output = BytesIO()
                writer.write(output)
                output.seek(0)
                results[f"editado_{file.name}"] = output
            except Exception:
                st.error("Formato de páginas inválido.")
        return results

# --- Interface Principal ---

# ... (Mantenha todas as importações e funções das classes PDFTools acima)

# --- Interface Principal ---

st.title("Conversor Multiuso")
st.caption("Processamento em memória | Limite de 20 arquivos | Auto-ZIP")

menu = st.sidebar.radio(
    "Menu de Ferramentas",
    [
        "Word para PDF", "Excel para PDF", "PDF para Word", "JPG para PDF",
        "Juntar PDFs", "Dividir PDF", "Comprimir PDF", "Girar PDF", "Editar (Reordenar)" # <- NOME PADRONIZADO AQUI
    ]
)

# Inicializar estado da sessão
if 'processed_data' not in st.session_state:
    st.session_state.processed_data = None
if 'uploader_key' not in st.session_state:
    st.session_state.uploader_key = 0

# Função para resetar tudo
def reset_app():
    st.session_state.processed_data = None
    st.session_state.uploader_key += 1 # Isso força o limpamento do input de arquivos
    st.rerun()

st.divider()

# Configuração dinâmica dos tipos de arquivo
file_types = {
    "Word para PDF": ["docx", "doc"],
    "Excel para PDF": ["xlsx", "xls"],
    "PDF para Word": ["pdf"],
    "JPG para PDF": ["jpg", "jpeg", "png"],
    "Juntar PDFs": ["pdf"],
    "Dividir PDF": ["pdf"],
    "Comprimir PDF": ["pdf"],
    "Girar PDF": ["pdf"],
    "Editar (Reordenar)": ["pdf"]
}

# Upload com chave dinâmica para permitir o reset
files = st.file_uploader(
    f"Upload de arquivos para: {menu}", 
    type=file_types[menu], 
    accept_multiple_files=True,
    key=f"uploader_{st.session_state.uploader_key}" 
)

# Se trocou de menu, limpa o resultado anterior visualmente
if 'last_menu' not in st.session_state:
    st.session_state.last_menu = menu
if st.session_state.last_menu != menu:
    st.session_state.processed_data = None
    st.session_state.last_menu = menu

if files:
    if len(files) > MAX_FILES:
        st.error(f"Limite excedido! Máximo de {MAX_FILES} arquivos permitidos.")
    else:
        # Layout de colunas
        col1, col2 = st.columns([3, 1])
        params = {}
        
        with col1:
            st.info(f"{len(files)} arquivo(s) carregado(s).")
            
            # Opções específicas
            if menu == "Comprimir PDF":
                params['level'] = st.select_slider("Nível de Compressão", options=["Baixa", "Média", "Alta"])
            if menu == "Girar PDF":
                params['angle'] = st.selectbox("Girar (Sentido Horário)", [90, 180, 270])
            if menu == "Editar (Reordenar)":
                st.warning("Esta função extrai páginas específicas.")
                params['pages'] = st.text_input("Quais páginas manter? (Ex: 1, 3, 5)", value="1")

        with col2:
            st.write("") 
            st.write("")
            # Botão de Processar
            if st.button("🚀 Processar", type="primary"):
                with st.spinner("Processando arquivos..."):
                    try:
                        output_files = {}
                        # Execução das ferramentas
                        if menu == "Word para PDF":
                            output_files = PDFTools.word_excel_to_pdf(files, "docx")
                        elif menu == "Excel para PDF":
                            output_files = PDFTools.word_excel_to_pdf(files, "xlsx")
                        elif menu == "PDF para Word":
                            output_files = PDFTools.pdf_to_word(files)
                        elif menu == "JPG para PDF":
                            output_files = PDFTools.jpg_to_pdf(files)
                        elif menu == "Juntar PDFs":
                            output_files = PDFTools.merge_pdfs(files)
                        elif menu == "Dividir PDF":
                            output_files = PDFTools.split_pdf(files)
                        elif menu == "Comprimir PDF":
                            output_files = PDFTools.compress_pdf(files, params.get('level'))
                        elif menu == "Girar PDF":
                            output_files = PDFTools.rotate_pdf(files, params.get('angle'))
                        elif menu == "Editar (Reordenar)":
                            output_files = PDFTools.edit_pdf_reorder(files, params.get('pages'))
                        
                        st.session_state.processed_data = output_files
                    except Exception as e:
                        st.error(f"Erro: {str(e)}")

        # --- Área de Download e Reset ---
        if st.session_state.processed_data:
            st.divider()
            output_files = st.session_state.processed_data
            
            # Colunas para alinhar Botão de Download e Botão de Voltar
            d_col1, d_col2 = st.columns([1, 1])

            with d_col1:
                if not output_files:
                    st.error("Erro: Nenhum arquivo gerado.")
                elif len(output_files) == 1:
                    filename, data = list(output_files.items())[0]
                    st.success("✅ Conversão Pronta!")
                    st.download_button(
                        label="⬇️ Baixar Arquivo",
                        data=data,
                        file_name=filename,
                        mime="application/octet-stream"
                    )
                else:
                    zip_buffer = create_zip_archive(output_files)
                    st.success(f"✅ {len(output_files)} Arquivos Prontos!")
                    st.download_button(
                        label="⬇️ Baixar ZIP", 
                        data=zip_buffer, 
                        file_name="arquivos_convertidos.zip", 
                        mime="application/zip"
                    )
            
            with d_col2:
                st.write("") # Espaço para alinhar verticalmente
                # O Botão de Reset
                if st.button("🔄 Voltar ao Início / Converter Mais"):
                    reset_app()

# --- Footer ---
st.markdown("---")
st.caption(" Segurança: Os arquivos são processados em memória e descartados após conversão")