FROM python:3.9-slim

# 1. Instalar dependências do sistema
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

# 2. Criar um usuário sem privilégios (segurança extra)
RUN useradd -m appuser

# 3. Configurar diretório
WORKDIR /app

# 4. Copiar arquivos e ajustar permissões para o novo usuário
COPY requirements.txt .
COPY app.py .
RUN chown -R appuser:appuser /app

# 5. Mudar para o usuário seguro ANTES de rodar a aplicação
USER appuser

# 6. Atualizar o pip e instalar dependências Python
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# 7. Adicionar o diretório de binários locais do usuário ao PATH
ENV PATH="/home/appuser/.local/bin:${PATH}"

# 8. Expor porta
EXPOSE 8501

# 9. Rodar
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]