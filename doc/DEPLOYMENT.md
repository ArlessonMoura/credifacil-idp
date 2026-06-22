# 🚀 Guia de Deploy no AWS App Runner

Este guia explica como fazer o deploy da aplicação Streamlit no AWS App Runner.

---

## 📋 Pré-requisitos

- Conta AWS com permissões para criar recursos
- AWS CLI configurado
- Docker instalado (opcional, para testes locais)
- Repositório de código (GitHub, GitLab, ou AWS CodeCommit)

---

## 🏗️ Arquitetura de Deploy

A aplicação será deployada como um contêiner Docker no AWS App Runner com as seguintes características:

- **Runtime:** Python 3.11
- **Porta:** 8080 (App Runner padrão)
- **Autenticação:** IAM Instance Role (sem chaves de acesso)
- **Variáveis de Ambiente:** Configuradas via App Runner

---

## 📦 Arquivos Necessários

### 1. Dockerfile
```dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y gcc && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY data/ ./data/
EXPOSE 8501
ENV PYTHONUNBUFFERED=1
ENV STREAMLIT_SERVER_PORT=8501
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### 2. apprunner.yaml
```yaml
version: 1.0
runtime: python 3.11
build:
  commands:
    build:
      - pip install -r requirements.txt
run:
  runtime-version: 3.11
  command: streamlit run app.py --server.port=8080 --server.address=0.0.0.0
  env:
    - name: STREAMLIT_SERVER_PORT
      value: "8080"
    - name: API_GATEWAY_URL
      value: "https://7c20f195o3.execute-api.us-east-1.amazonaws.com/dev/upload"
    - name: API_GATEWAY_API_KEY
      value: "ylMAkqX0lY4904e6p7QIU6mWowk80dEB5fzc69dQ"
```

### 3. requirements.txt
```
streamlit
pandas
plotly
requests
```

---

## 🚀 Métodos de Deploy

### Método 1: Via Console AWS (Recomendado para Primeiro Deploy)

1. **Acessar o Console do App Runner**
   - Vá para: https://console.aws.amazon.com/apprunner/
   - Clique em "Create service"

2. **Configurar Source**
   - Source: "Source code repository"
   - Provider: GitHub (ou GitLab/CodeCommit)
   - Conecte sua conta se necessário
   - Selecione o repositório e branch

3. **Configurar Build Settings**
   - Build configuration: "Managed runtime"
   - Runtime: "Python 3.11"
   - Build command: `pip install -r requirements.txt`
   - Start command: `streamlit run app.py --server.port=8080 --server.address=0.0.0.0`

4. **Configurar Environment Variables (OBRIGATÓRIO)**
   - Adicione as variáveis de ambiente (obrigatórias, sem valores padrão):
     ```
     API_GATEWAY_URL=https://7c20f195o3.execute-api.us-east-1.amazonaws.com/dev/upload
     API_GATEWAY_API_KEY=ylMAkqX0lY4904e6p7QIU6mWowk80dEB5fzc69dQ
     ```
   - A aplicação não funcionará sem estas variáveis configuradas

5. **Configurar Service**
   - Service name: `credifacil-streamlit-app`
   - CPU: 1 vCPU (ou 2 vCPU para produção)
   - Memory: 2 GB (ou 4 GB para produção)
   - Instance role: Criar nova role com permissões necessárias

6. **Review e Create**
   - Revise todas as configurações
   - Clique em "Create service"

7. **Aguardar Deploy**
   - O App Runner fará o build automaticamente
   - Aguarde o status mudar para "Running"
   - A URL da aplicação estará disponível na página do serviço

---

### Método 2: Via AWS CLI

```bash
# Criar serviço App Runner
aws apprunner create-service \
  --service-name credifacil-streamlit-app \
  --source-configuration '{
    "CodeRepository": {
      "RepositoryUrl": "https://github.com/seu-usuario/refactor.git",
      "SourceCodeVersion": {
        "Type": "BRANCH",
        "Value": "main"
      },
      "CodeConfiguration": {
        "ConfigurationSource": "REPOSITORY",
        "CodeConfigurationValues": {
          "Runtime": "PYTHON_3_11",
          "BuildCommand": "pip install -r requirements.txt",
          "StartCommand": "streamlit run app.py --server.port=8080 --server.address=0.0.0.0",
          "RuntimeEnvironmentVariables": [
            {
              "Name": "STREAMLIT_SERVER_PORT",
              "Value": "8080"
            },
            {
              "Name": "API_GATEWAY_URL",
              "Value": "https://7c20f195o3.execute-api.us-east-1.amazonaws.com/dev/upload"
            },
            {
              "Name": "API_GATEWAY_API_KEY",
              "Value": "ylMAkqX0lY4904e6p7QIU6mWowk80dEB5fzc69dQ"
            }
          ]
        }
      }
    }
  }' \
  --instance-configuration '{
    "Cpu": 1024,
    "Memory": 2048
  }' \
  --auto-deployments-enabled
```

---

### Método 3: Via Docker Image (ECR)

1. **Build da Imagem Docker**
```bash
docker build -t credifacil-streamlit:latest .
```

2. **Tag para ECR**
```bash
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker tag credifacil-streamlit:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/credifacil-streamlit:latest
```

3. **Push para ECR**
```bash
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/credifacil-streamlit:latest
```

4. **Criar Serviço App Runner**
   - No console, selecione "Container image" como source
   - Selecione a imagem do ECR
   - Configure as variáveis de ambiente
   - Deploy

---

## 🔐 Configuração de IAM Role

A Instance Role do App Runner precisa das seguintes permissões:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:*:*:*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::credifacil-*/*"
    }
  ]
}
```

---

## 🧪 Teste Local com Docker

Antes do deploy, teste localmente:

```bash
# Build da imagem
docker build -t credifacil-streamlit .

# Rodar o container
docker run -p 8501:8501 \
  -e API_GATEWAY_URL="https://7c20f195o3.execute-api.us-east-1.amazonaws.com/dev/upload" \
  -e API_GATEWAY_API_KEY="ylMAkqX0lY4904e6p7QIU6mWowk80dEB5fzc69dQ" \
  credifacil-streamlit

# Acesse: http://localhost:8501
```

---

## 📊 Monitoramento

### CloudWatch Logs
- Os logs do App Runner são enviados automaticamente para CloudWatch
- Acesse: CloudWatch > Log groups > /aws/apprunner/credifacil-streamlit-app

### Métricas
- CPU, Memory, Request count, Response time
- Acesse: CloudWatch > Metrics > AppRunner

---

## 🔄 Auto-Deploy

O App Runner suporta auto-deploy quando há push no branch configurado:

- Ative "Auto deployments" nas configurações do serviço
- Configure o branch (ex: main)
- A cada push, o App Runner fará deploy automático

---

## 🌐 Domínio Personalizado (Opcional)

1. **Adicionar Domínio Customizado**
   - No serviço App Runner, vá para "Configuration"
   - Clique em "Add custom domain"
   - Adicione seu domínio (ex: credifacil.suaempresa.com)

2. **Configurar DNS**
   - O App Runner fornecerá um registro CNAME
   - Adicione o registro no seu provedor de DNS

---

## 🛡️ Security Best Practices

1. **Variáveis de Ambiente**
   - Nunca commitar chaves de acesso no código
   - Use AWS Secrets Manager para secrets sensíveis
   - Use variáveis de ambiente do App Runner

2. **VPC**
   - Configure o App Runner dentro de uma VPC para produção
   - Use Security Groups para restringir acesso

3. **HTTPS**
   - O App Runner fornece HTTPS automaticamente
   - Certificados SSL são gerenciados pela AWS

---

## 📝 Troubleshooting

### Erro: Build Failed
- Verifique o requirements.txt
- Verifique se todas as dependências estão disponíveis
- Verifique os logs de build no CloudWatch

### Erro: Health Check Failed
- Verifique se a porta está correta (8080)
- Verifique se o comando de start está correto
- Verifique se a aplicação está respondendo na porta configurada

### Erro: 502 Bad Gateway
- Verifique se a aplicação está rodando
- Verifique os logs do container
- Verifique as variáveis de ambiente

---

## 💰 Custos Estimados

- **App Runner:** ~$40-60/mês (1 vCPU, 2GB, 24/7)
- **CloudWatch Logs:** ~$1-5/mês (dependendo do volume)
- **Total estimado:** ~$50-70/mês

---

## 📚 Referências

- [AWS App Runner Documentation](https://docs.aws.amazon.com/apprunner/latest/dg/)
- [Streamlit Deployment Guide](https://docs.streamlit.io/deploy)
- [AWS Pricing Calculator](https://calculator.aws/)
