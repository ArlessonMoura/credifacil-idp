# 🏦 CrediFácil - Esteira de Análise de Documentos

Sistema automatizado de extração multimodal de dados para concessão de crédito imobiliário, powered by AWS AI Services.

## 📋 Visão Geral

O CrediFácil é uma solução que automatiza o processo de análise de documentos (CNH, Holerites, Extratos, Matrícula de Imóveis) utilizando IA Generativa da AWS. A interface do operador é construída com Python + Streamlit e hospedada no AWS App Runner.

### 🎯 Objetivo

Reduzir o tempo operacional de 4 horas para menos de 3 minutos por proposta, mantendo acurácia de extração acima de 95%.

## 🏗️ Arquitetura

- **Front-End:** Python + Streamlit (este repositório)
- **Back-End:** AWS Step Functions + Amazon Bedrock Data Automation + Amazon Nova
- **Persistência:** Amazon DynamoDB + Amazon S3
- **Hospedagem:** AWS App Runner (Serverless)

## 📁 Estrutura do Projeto

```
refactor/
├── app.py                      # Aplicação Streamlit principal
├── requirements.txt            # Dependências Python
├── data/
│   └── mock_clients.json      # Dados mock para desenvolvimento
├── doc/
│   └── context.md             # Contexto de engenharia e diretrizes
└── README.md                  # Este arquivo
```

## 🚀 Instalação e Execução

### Pré-requisitos

- Python 3.10 ou superior
- pip (gerenciador de pacotes Python)
- AWS API Gateway configurado com a Lambda de geração de Pre-signed URLs

### Passo 1: Instalar Dependências

```bash
pip install -r requirements.txt
```

### Passo 2: Configurar Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto baseado no `.env.example`:

```bash
cp .env.example .env
```

Edite o arquivo `.env` e configure a URL do API Gateway:

```env
API_GATEWAY_URL=https://seu-api-gateway-url.execute-api.region.amazonaws.com/prod/generate-presigned-url
```

### Passo 3: Atualizar a Lambda (Opcional)

Se você ainda não atualizou a Lambda, use o arquivo `lambda/generate_presigned_url.py` como referência. A estrutura atual do S3 é:

```
site/{cpf}/{nome_arquivo}
```

Exemplo: `site/12345678900/CNH_Cliente.pdf`

### Passo 4: Executar a Aplicação

```bash
streamlit run app.py
```

A aplicação estará disponível em `http://localhost:8501`

## 📑 Funcionalidades

### Aba 1: Criar Proposta
- Ingestão inicial de documentos
- Input de CPF do proponente
- Upload de lote de PDFs (via Pre-signed URL)
- Inicia o pipeline de processamento AWS

### Aba 2: Consultar Proposta
- Visualização de propostas processadas
- Filtros por status, CPF e Transaction ID
- Exibição de dados extraídos (OCR)
- Visualização do JSON completo retornado da AWS

### Aba 3: Retificar Documentação
- Human-in-the-loop para controle de qualidade
- Adicionar documentos complementares (Update)
- Remover documento específico (Delete parcial)
- Excluir proposta completa (Delete total com Soft Delete)

### Aba 4: Métricas
- Dashboard analítico com gráficos
- Distribuição por status
- Limite de crédito por proposta
- Série histórica de propostas
- Performance por operador
- Score interno médio
- Anomalias identificadas

## 🛡️ Segurança

### Upload de Arquivos
- Utiliza **Pre-signed URLs** para upload direto ao S3
- Bypass de payload no contêiner Streamlit
- Evita travamento de buffer e estouro de memória

### Operações de Banco
- Utiliza **AWS App Runner Instance Role** nativa
- Credenciais automáticas via ambiente
- **NUNCA** expõe chaves de acesso (AWS_ACCESS_KEY_ID ou SECRET_ACCESS_KEY)

### Data Governance
- Operações de exclusão seguem padrão **Soft Delete**
- Atualização do campo `status_esteira` para `EXCLUDED`
- Movimentação física de arquivos para pasta de expurgo no S3
- Preserva trilha imutável de auditoria

## 📊 Contrato de Dados

O sistema segue estritamente o contrato de dados JSON definido no contexto. Cada proposta contém:

- `transaction_id`: UUID-v4
- `cpf_proponente`: Apenas números
- `status_esteira`: PROCESSING | COMPLETED | ERROR | EXCLUDED
- `data_criacao`: ISO 8601
- `operador_responsavel`: ID do usuário
- `package_summary`: Resumo do pacote de documentos
- `documentos_ocr`: Dados extraídos de cada tipo de documento
- `motor_regras_pre_analise`: Análise de risco e score

## 🎨 Estilização

A interface utiliza tema escuro/corporativo alinhado com a identidade visual da AWS:
- Cores principais: AWS Orange (#FF9900), AWS Dark Blue (#232F3E)
- CSS customizado injetado via `st.markdown(..., unsafe_allow_html=True)`

## 🔧 Desenvolvimento

### Dados Mock

Para desenvolvimento local, utilize o arquivo `data/mock_clients.json` que contém 10 propostas de exemplo com diversos estados e tipos de documentos.

### Permissões IAM Necessárias

Para produção, o App Runner Instance Role precisa de:
- `s3:PutObject` - Para gerar Pre-signed URLs
- `s3:DeleteObject` - Para remoção de arquivos
- `states:StartExecution` - Para acionar Step Functions
- `dynamodb:UpdateItem` - Para atualizar registros
- `dynamodb:GetItem` - Para consultar registros

## 📦 Dependências

- **streamlit==1.39.0** - Framework de interface web
- **plotly==5.24.1** - Gráficos interativos
- **pandas==2.2.3** - Manipulação de dados
- **boto3==1.35.36** - SDK da AWS

## 🚨 Notas Importantes

1. **Nunca faça upload de arquivos binários pesados diretamente através da memória do contêiner Streamlit**
2. **Nunca exponha chaves de acesso AWS em variáveis de ambiente ou strings**
3. **Sempre utilize Soft Delete para exclusão de propostas**
4. **Separe funções de interface das funções de backend/chamadas de API da AWS**

## 📞 Suporte

Para dúvidas ou problemas, consulte o arquivo `doc/context.md` para diretrizes completas de engenharia e arquitetura.

---

**Powered by AWS AI Services**  
Amazon Bedrock Data Automation • Amazon Nova • Step Functions • DynamoDB • S3
