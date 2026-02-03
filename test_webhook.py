"""
Script de Teste para PUC Docs

Este script simula o envio de documentos para testar o webhook
sem precisar usar a interface web.
"""

import requests
import base64
import json
from datetime import datetime


def create_test_pdf():
    """Cria um PDF simples para teste"""
    # PDF mínimo válido (Hello World)
    pdf_content = b"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >>
   /MediaBox [0 0 612 792] /Contents 5 0 R >>
endobj
4 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman >>
endobj
5 0 obj
<< /Length 44 >>
stream
BT
/F1 48 Tf
10 400 Td
(PUC Docs Test) Tj
ET
endstream
endobj
xref
0 6
0000000000 65535 f
0000000009 00000 n
0000000058 00000 n
0000000115 00000 n
0000000262 00000 n
0000000338 00000 n
trailer
<< /Size 6 /Root 1 0 R >>
startxref
432
%%EOF
"""
    return pdf_content


def send_document(webhook_url, document_type, file_content, file_name):
    """
    Envia um documento para o webhook
    
    Args:
        webhook_url: URL do webhook
        document_type: Tipo do documento (ex: 'historico_escolar')
        file_content: Conteúdo do arquivo em bytes
        file_name: Nome do arquivo
    """
    
    # Converter para base64
    file_base64 = base64.b64encode(file_content).decode('utf-8')
    
    # Mapear nomes amigáveis
    document_names = {
        'historico_escolar': 'Histórico Escolar',
        'comprovante_matricula': 'Comprovante de Matrícula',
        'certificado_horas': 'Certificado de Horas Complementares',
        'termo_compromisso': 'Termo de Compromisso de Estágio',
        'trabalho_conclusao': 'Trabalho de Conclusão de Curso'
    }
    
    # Preparar payload
    payload = {
        'id_telefone': '556281508319',
        'document_type': document_type,
        'document_name': document_names.get(document_type, document_type),
        'file_name': file_name,
        'file_base64': file_base64,
        'file_size': len(file_content),
        'timestamp': datetime.now().isoformat()
    }
    
    print(f"\n📤 Enviando documento:")
    print(f"   - Tipo: {payload['document_name']}")
    print(f"   - Arquivo: {file_name}")
    print(f"   - Tamanho: {len(file_content)} bytes")
    print(f"   - Webhook: {webhook_url}")
    
    try:
        # Enviar requisição
        response = requests.post(
            webhook_url,
            json=payload,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        # Verificar resposta
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Sucesso! ID do documento: {data.get('document_id')}")
            return True
        else:
            print(f"   ❌ Erro {response.status_code}: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Erro na requisição: {str(e)}")
        return False


def test_all_documents(webhook_url):
    """Testa o envio de todos os tipos de documentos"""
    
    print("\n" + "="*60)
    print("🧪 TESTE DE ENVIO DE DOCUMENTOS - PUC DOCS")
    print("="*60)
    
    # Criar PDF de teste
    pdf_content = create_test_pdf()
    
    # Lista de documentos para testar
    documents = [
        ('historico_escolar', 'historico_escolar_2024.pdf'),
        ('comprovante_matricula', 'comprovante_matricula.pdf'),
        ('certificado_horas', 'certificado_180h.pdf'),
        ('termo_compromisso', 'termo_estagio.pdf'),
        ('trabalho_conclusao', 'tcc_final.pdf')
    ]
    
    results = []
    
    for doc_type, file_name in documents:
        success = send_document(webhook_url, doc_type, pdf_content, file_name)
        results.append((doc_type, success))
    
    # Resumo
    print("\n" + "="*60)
    print("📊 RESUMO DOS TESTES")
    print("="*60)
    
    total = len(results)
    success_count = sum(1 for _, success in results if success)
    
    for doc_type, success in results:
        status = "✅ SUCESSO" if success else "❌ FALHOU"
        print(f"{status} - {doc_type}")
    
    print(f"\nTotal: {success_count}/{total} documentos enviados com sucesso")
    print(f"Taxa de sucesso: {(success_count/total)*100:.1f}%")
    print("="*60 + "\n")


def test_single_document(webhook_url):
    """Testa o envio de um único documento"""
    
    print("\n" + "="*60)
    print("🧪 TESTE DE DOCUMENTO ÚNICO - PUC DOCS")
    print("="*60)
    
    pdf_content = create_test_pdf()
    send_document(webhook_url, 'historico_escolar', pdf_content, 'teste_historico.pdf')
    
    print("="*60 + "\n")


def test_with_real_file(webhook_url, file_path, document_type):
    """Testa com um arquivo real"""
    
    print("\n" + "="*60)
    print("🧪 TESTE COM ARQUIVO REAL - PUC DOCS")
    print("="*60)
    
    try:
        with open(file_path, 'rb') as f:
            file_content = f.read()
        
        file_name = file_path.split('/')[-1]
        send_document(webhook_url, document_type, file_content, file_name)
        
    except FileNotFoundError:
        print(f"\n❌ Arquivo não encontrado: {file_path}")
    except Exception as e:
        print(f"\n❌ Erro ao ler arquivo: {str(e)}")
    
    print("="*60 + "\n")


if __name__ == '__main__':
    # URL do webhook (altere conforme necessário)
    WEBHOOK_URL = 'http://localhost:8080/webhook'
    
    # Escolha o tipo de teste
    print("\n🎓 PUC DOCS - SCRIPT DE TESTE")
    print("\nEscolha o tipo de teste:")
    print("1. Testar todos os documentos")
    print("2. Testar documento único")
    print("3. Testar com arquivo real")
    print("4. Usar webhook personalizado")
    
    choice = input("\nEscolha (1-4): ").strip()
    
    if choice == '1':
        test_all_documents(WEBHOOK_URL)
    
    elif choice == '2':
        test_single_document(WEBHOOK_URL)
    
    elif choice == '3':
        file_path = input("Caminho do arquivo: ").strip()
        print("\nTipos de documento disponíveis:")
        print("1. historico_escolar")
        print("2. comprovante_matricula")
        print("3. certificado_horas")
        print("4. termo_compromisso")
        print("5. trabalho_conclusao")
        doc_choice = input("\nEscolha o tipo (1-5): ").strip()
        
        doc_types = [
            'historico_escolar',
            'comprovante_matricula',
            'certificado_horas',
            'termo_compromisso',
            'trabalho_conclusao'
        ]
        
        if doc_choice.isdigit() and 1 <= int(doc_choice) <= 5:
            document_type = doc_types[int(doc_choice) - 1]
            test_with_real_file(WEBHOOK_URL, file_path, document_type)
        else:
            print("❌ Opção inválida")
    
    elif choice == '4':
        custom_url = input("Digite a URL do webhook: ").strip()
        print("\nTipos de teste:")
        print("1. Todos os documentos")
        print("2. Documento único")
        test_type = input("Escolha (1-2): ").strip()
        
        if test_type == '1':
            test_all_documents(custom_url)
        elif test_type == '2':
            test_single_document(custom_url)
        else:
            print("❌ Opção inválida")
    
    else:
        print("❌ Opção inválida")
