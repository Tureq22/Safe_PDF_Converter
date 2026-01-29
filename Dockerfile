FROM python:3.9-slim

# 1. Instalar dependências do sistema
# Adicionamos:
# - build-essential, python3-dev, pkg-config (Para compilar o pycairo/gcc)
# - libcairo2-dev (Cabeçalhos gráficos necessários)
# - libreoffice, java (Para conversão de documentos)
RUN apt-get update && apt-get install -y \
    build-essential \
    python3-dev \
    pkg-config \
    libcairo2-dev \
    libgl1 \
    libglib2.0-0 \
    libreoffice \
    default-jre \
    libreoffice-java-common \
    && rm -rf /var/lib/apt/lists/*

# 2. Configurar diretório
WORKDIR /app

# 3. Copiar arquivos
COPY requirements.txt .
COPY app.py .

# 4. Atualizar o pip antes de instalar (ajuda a encontrar binários pré-compilados)
RUN pip install --upgrade pip

# 5. Instalar dependências Python
RUN pip install --no-cache-dir -r requirements.txt

# 6. Expor porta
EXPOSE 8501

# 7. Rodar
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]