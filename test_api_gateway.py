#!/usr/bin/env python3
"""
Script de teste para validar a integração com AWS API Gateway
Testa a geração de Pre-signed URLs para upload de arquivos ZIP
"""

import base64
import json
import requests
import os
import zipfile
import io
from pathlib import Path
from datetime import datetime

# Configurações
URL_API_GATEWAY = os.getenv("API_GATEWAY_URL", "https://7c20f195o3.execute-api.us-east-1.amazonaws.com/dev/upload")
API_KEY = os.getenv("API_GATEWAY_API_KEY", "ylMAkqX0lY4904e6p7QIU6mWowk80dEB5fzc69dQ")

def criar_zip_com_pdfs(pdfs):
    """
    Cria um arquivo ZIP em memória contendo os PDFs
    """
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for pdf in pdfs:
            zip_file.writestr(pdf['name'], pdf['content'])
    zip_buffer.seek(0)
    return zip_buffer.getvalue()

def testar_gerar_presigned_url():
    """
    Testa a geração de Pre-signed URL para upload de ZIP
    """
    print("=" * 60)
    print("Teste de Geração de Pre-signed URL (ZIP)")
    print("=" * 60)
    
    # Verificar API Key
    if not API_KEY:
        print("⚠️  AVISO: API_GATEWAY_API_KEY não está configurada")
        print("   Configure com: export API_GATEWAY_API_KEY='sua-chave-aqui'")
        print("   Usando API key padrão do projeto...")
    else:
        print(f"✅ API Key configurada: {API_KEY[:10]}...{API_KEY[-4:]}")
    
    # Nome do arquivo ZIP
    cpf_teste = "12345678900"
    zip_filename = f"documentos_{cpf_teste}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
    
    print(f"\n📦 Gerando Pre-signed URL para: {zip_filename}")
    print(f"   CPF: {cpf_teste}")
    print(f"   Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Preparar payload (nova estrutura)
    payload = {
        "cpf_proponente": cpf_teste,
        "nome_arquivo": zip_filename
    }
    
    print(f"\n📋 Payload preparado:")
    print(f"   {json.dumps(payload, indent=2)}")
    
    # Preparar headers
    headers = {
        'Content-Type': 'application/json',
    }
    if API_KEY:
        headers['x-api-key'] = API_KEY
        print(f"\n🔑 Headers configurados:")
        print(f"   Content-Type: {headers['Content-Type']}")
        print(f"   x-api-key: {API_KEY[:10]}...{API_KEY[-4:]}")
    else:
        print(f"\n🔑 Headers configurados:")
        print(f"   Content-Type: {headers['Content-Type']}")
        print(f"   x-api-key: [NÃO CONFIGURADO]")
    
    # Enviar requisição
    print(f"\n🚀 Enviando requisição POST para:")
    print(f"   URL: {URL_API_GATEWAY}")
    print(f"   Método: POST")
    print(f"   Timeout: 30s")
    
    try:
        print(f"\n⏳ Aguardando resposta do API Gateway...")
        response = requests.post(URL_API_GATEWAY, json=payload, headers=headers, timeout=30)
        
        print(f"\n📊 Status Code: {response.status_code}")
        print(f"   Status: {response.status_code} ({'OK' if response.status_code == 200 else 'ERRO'})")
        
        print(f"\n📋 Response Headers:")
        for key, value in response.headers.items():
            print(f"   {key}: {value}")
        
        print(f"\n📄 Response Body:")
        try:
            response_data = response.json()
            print(f"   {json.dumps(response_data, indent=2)}")
        except:
            print(f"   {response.text}")
        
        if response.status_code == 200:
            print("\n✅ SUCESSO! Pre-signed URL gerada")
            
            if "upload_url" in response_data and "object_key" in response_data:
                print(f"\n🎉 Upload URL recebida")
                print(f"   Object Key: {response_data['object_key']}")
                print(f"   Upload URL (primeiros 100 chars): {response_data['upload_url'][:100]}...")
                if "transaction_id" in response_data:
                    print(f"   Transaction ID: {response_data['transaction_id']}")
                return response_data
            else:
                print("\n⚠️  AVISO: Response não contém 'upload_url' ou 'object_key'")
                print(f"   Campos disponíveis: {list(response_data.keys())}")
                return None
        else:
            print(f"\n❌ ERRO: Status {response.status_code}")
            print(f"   Tipo de erro: {response.status_code} ({'Bad Request' if response.status_code == 400 else 'Internal Server Error' if response.status_code == 500 else 'Unknown'})")
            if response.status_code == 400:
                print(f"   Possível causa: Validação de entrada falhou (extensão de arquivo, formato, etc.)")
            elif response.status_code == 401:
                print(f"   Possível causa: Autenticação falhou (API key inválida ou ausente)")
            elif response.status_code == 403:
                print(f"   Possível causa: Permissão negada (API key sem acesso)")
            elif response.status_code == 500:
                print(f"   Possível causa: Erro interno no Lambda (verificar CloudWatch logs)")
            return None
            
    except requests.exceptions.Timeout:
        print("\n⏱️  TIMEOUT: A requisição excedeu o tempo limite (30s)")
        print("   Possível causa: Lambda demorando muito para processar ou API Gateway lento")
        return None
    except requests.exceptions.ConnectionError as e:
        print(f"\n🔌 ERRO DE CONEXÃO: Não foi possível conectar ao API Gateway")
        print(f"   Erro: {str(e)}")
        print("   Possível causa: URL incorreta, serviço fora do ar, ou problema de rede")
        return None
    except Exception as e:
        print(f"\n💥 ERRO INESPERADO: {str(e)}")
        print(f"   Tipo: {type(e).__name__}")
        return None

def testar_upload_via_presigned_url(upload_url, zip_data):
    """
    Testa o upload do ZIP via Pre-signed URL
    """
    print("\n" + "=" * 60)
    print("Teste de Upload via Pre-signed URL")
    print("=" * 60)
    
    print(f"\n📤 Preparando upload do ZIP...")
    print(f"   Tamanho do ZIP: {len(zip_data)} bytes")
    print(f"   Tamanho em KB: {len(zip_data) / 1024:.2f} KB")
    print(f"   Tamanho em MB: {len(zip_data) / (1024 * 1024):.2f} MB")
    
    print(f"\n🔗 Pre-signed URL (primeiros 100 chars):")
    print(f"   {upload_url[:100]}...")
    
    print(f"\n🔑 Headers para upload:")
    print(f"   Content-Type: application/zip")
    
    try:
        print(f"\n⏳ Iniciando upload para o S3...")
        print(f"   Método: PUT")
        print(f"   Timeout: 60s")
        
        response = requests.put(
            upload_url,
            data=zip_data,
            headers={'Content-Type': 'application/zip'},
            timeout=60
        )
        
        print(f"\n📊 Status Code: {response.status_code}")
        print(f"   Status: {response.status_code} ({'OK' if response.status_code == 200 else 'ERRO'})")
        
        print(f"\n📋 Response Headers:")
        for key, value in response.headers.items():
            print(f"   {key}: {value}")
        
        if response.status_code == 200:
            print("\n✅ SUCESSO! ZIP enviado para o S3")
            print(f"   Upload concluído com sucesso")
            return True
        else:
            print(f"\n❌ ERRO: Status {response.status_code}")
            print(f"   Response Body: {response.text}")
            if response.status_code == 400:
                print(f"   Possível causa: Requisição mal formatada ou headers incorretos")
            elif response.status_code == 403:
                print(f"   Possível causa: Pre-signed URL expirada ou inválida")
            elif response.status_code == 404:
                print(f"   Possível causa: Bucket ou objeto não encontrado")
            return False
            
    except requests.exceptions.Timeout:
        print("\n⏱️  TIMEOUT: O upload excedeu o tempo limite (60s)")
        print("   Possível causa: Arquivo muito grande ou conexão lenta")
        return False
    except Exception as e:
        print(f"\n💥 ERRO INESPERADO: {str(e)}")
        print(f"   Tipo: {type(e).__name__}")
        return False

def carregar_pdfs_reais():
    """
    Carrega os arquivos PDF reais da pasta data/dummy_uploads
    """
    print(f"\n📁 Buscando PDFs em data/dummy_uploads/...")
    pdf_dir = Path(__file__).parent / "data" / "dummy_uploads"
    pdf_files = []
    
    if pdf_dir.exists():
        print(f"   Diretório encontrado: {pdf_dir}")
        for pdf_file in pdf_dir.glob("*.pdf"):
            print(f"   - Encontrado: {pdf_file.name}")
            with open(pdf_file, "rb") as f:
                pdf_content = f.read()
                pdf_files.append({
                    "name": pdf_file.name,
                    "content": pdf_content,
                    "size": len(pdf_content)
                })
                print(f"     Tamanho: {len(pdf_content)} bytes ({len(pdf_content) / 1024:.2f} KB)")
    else:
        print(f"   Diretório não encontrado: {pdf_dir}")
    
    print(f"\n📊 Total de PDFs carregados: {len(pdf_files)}")
    return pdf_files

def criar_zip_com_pdfs(pdfs):
    """
    Cria um arquivo ZIP em memória contendo os PDFs
    """
    print(f"\n🔄 Iniciando compressão ZIP...")
    print(f"   Número de arquivos: {len(pdfs)}")
    
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for pdf in pdfs:
            print(f"   - Adicionando ao ZIP: {pdf['name']} ({pdf['size']} bytes)")
            zip_file.writestr(pdf['name'], pdf['content'])
    
    zip_buffer.seek(0)
    zip_data = zip_buffer.getvalue()
    
    print(f"\n✅ ZIP criado com sucesso")
    print(f"   Tamanho original: {sum(pdf['size'] for pdf in pdfs)} bytes")
    print(f"   Tamanho ZIP: {len(zip_data)} bytes")
    print(f"   Taxa de compressão: {(1 - len(zip_data) / sum(pdf['size'] for pdf in pdfs)) * 100:.1f}%")
    
    return zip_data

def testar_sem_api_key():
    """
    Testa sem API Key para verificar se a autenticação está funcionando
    """
    print("\n" + "=" * 60)
    print("Teste de Autenticação (sem API Key)")
    print("=" * 60)
    
    print(f"\n🔓 Testando requisição SEM API Key...")
    print(f"   Isso deve ser rejeitado se a autenticação estiver ativa")
    
    cpf_teste = "12345678900"
    zip_filename = f"documentos_{cpf_teste}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
    
    payload = {
        "cpf_proponente": cpf_teste,
        "nome_arquivo": zip_filename
    }
    
    print(f"\n📋 Payload:")
    print(f"   {json.dumps(payload, indent=2)}")
    
    headers = {
        'Content-Type': 'application/json',
        # Sem x-api-key
    }
    
    print(f"\n🔑 Headers:")
    print(f"   Content-Type: {headers['Content-Type']}")
    print(f"   x-api-key: [NÃO ENVIADO]")
    
    try:
        print(f"\n⏳ Enviando requisição...")
        response = requests.post(URL_API_GATEWAY, json=payload, headers=headers, timeout=30)
        
        print(f"\n📊 Status Code: {response.status_code}")
        
        if response.status_code == 401 or response.status_code == 403:
            print("✅ Autenticação está ativa (rejeitou request sem API Key)")
            print(f"   Status {response.status_code} indica que a API Key é obrigatória")
            return True
        elif response.status_code == 200:
            print("⚠️  AVISO: API aceitou request sem API Key (autenticação pode não estar ativa)")
            print(f"   Status 200 indica que a API aceita requisições sem autenticação")
            return False
        else:
            print(f"Status inesperado: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"Erro no teste de autenticação: {str(e)}")
        return False

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🧪 INICIANDO TESTE DE INTEGRAÇÃO COM AWS API GATEWAY")
    print("=" * 60)
    print(f"\n⚙️  Configurações:")
    print(f"   API Gateway URL: {URL_API_GATEWAY}")
    print(f"   API Key: {API_KEY[:10]}...{API_KEY[-4:] if API_KEY else 'NÃO CONFIGURADA'}")
    print(f"   Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Teste principal: gerar pre-signed URL
    print(f"\n📍 ETAPA 1/3: Gerar Pre-signed URL")
    print("-" * 60)
    resultado_url = testar_gerar_presigned_url()
    
    if resultado_url:
        # Carregar PDFs reais para criar ZIP
        print(f"\n� ETAPA 2/3: Carregar PDFs e criar ZIP")
        print("-" * 60)
        pdfs = carregar_pdfs_reais()
        
        if not pdfs:
            print("⚠️  Nenhum PDF encontrado em data/dummy_uploads/")
            print("   Usando PDF de teste fallback...")
            pdf_bytes = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>\nendobj\n4 0 obj\n<< /Length 44 >>\nstream\nBT\n/F1 12 Tf\n100 700 Td\n(Test PDF) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f\n0000000009 00000 n\n0000000058 00000 n\n0000000115 00000 n\n0000000206 00000 n\ntrailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n299\n%%EOF"
            pdfs = [{
                "name": "teste_documento.pdf",
                "content": pdf_bytes,
                "size": len(pdf_bytes)
            }]
            print(f"   PDF de teste criado: {len(pdf_bytes)} bytes")
        
        # Criar ZIP
        zip_data = criar_zip_com_pdfs(pdfs)
        
        # Testar upload via pre-signed URL
        print(f"\n📍 ETAPA 3/3: Upload do ZIP via Pre-signed URL")
        print("-" * 60)
        resultado_upload = testar_upload_via_presigned_url(resultado_url['upload_url'], zip_data)
        
        # Teste de autenticação (opcional)
        if API_KEY:
            print(f"\n📍 ETAPA EXTRA: Teste de Autenticação")
            print("-" * 60)
            input("\nPressione Enter para testar autenticação (sem API Key)...")
            testar_sem_api_key()
        
        print("\n" + "=" * 60)
        print("📊 RESUMO DO TESTE")
        print("=" * 60)
        print(f"   Geração de URL: {'✅ SUCESSO' if resultado_url else '❌ FALHOU'}")
        print(f"   Upload do ZIP: {'✅ SUCESSO' if resultado_upload else '❌ FALHOU'}")
        
        if resultado_upload:
            print("\n🎉 TESTE FINALIZADO COM SUCESSO")
            print("   A integração com API Gateway está funcionando!")
            print("   ZIP enviado para o S3 via Pre-signed URL")
        else:
            print("\n❌ TESTE FALHOU")
            print("   Verifique a configuração do API Gateway e Lambda")
        print("=" * 60 + "\n")
    else:
        print("\n" + "=" * 60)
        print("❌ TESTE FALHOU")
        print("   Não foi possível gerar Pre-signed URL")
        print("   Verifique a configuração do API Gateway e Lambda")
        print("=" * 60 + "\n")
