"""
Exemplo de Webhook Receptor para PUC Docs

Este script demonstra como criar um servidor webhook que recebe
os documentos enviados pelo sistema PUC Docs.
"""

from flask import Flask, request, jsonify
import base64
import os
from datetime import datetime
import json

app = Flask(__name__)

# Diretório para salvar os documentos recebidos
UPLOAD_DIR = 'uploads_recebidos'
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Log de documentos recebidos
LOG_FILE = 'webhook_log.json'


def log_document(data):
    """Salva um log do documento recebido"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'id_telefone': data.get('id_telefone'),
        'document_type': data.get('document_type'),
        'document_name': data.get('document_name'),
        'file_name': data.get('file_name'),
        'file_size': data.get('file_size'),
        'status': 'received'
    }
    
    # Ler log existente
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            try:
                logs = json.load(f)
            except:
                logs = []
    
    # Adicionar novo log
    logs.append(log_entry)
    
    # Salvar log atualizado
    with open(LOG_FILE, 'w', encoding='utf-8') as f:
        json.dump(logs, f, indent=2, ensure_ascii=False)


@app.route('/')
def index():
    """Página inicial do webhook"""
    return """
    <h1>🎓 PUC Docs - Webhook Receptor</h1>
    <p>Webhook está ativo e pronto para receber documentos!</p>
    <p>Endpoint: <code>POST /webhook</code></p>
    <p>Total de documentos recebidos: {}</p>
    """.format(len(get_logs()))


@app.route('/webhook', methods=['POST'])
def receive_document():
    """
    Endpoint principal que recebe os documentos
    
    Payload esperado:
    {
        "id_telefone": "556281508319",
        "document_type": "historico_escolar",
        "document_name": "Histórico Escolar",
        "file_name": "historico.pdf",
        "file_base64": "base64_string...",
        "file_size": 123456,
        "timestamp": "2024-02-03T10:30:45.123Z"
    }
    """
    try:
        # Obter dados do payload
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'Payload vazio'
            }), 400
        
        # Validar campos obrigatórios
        required_fields = ['id_telefone', 'document_type', 'file_name', 'file_base64']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo obrigatório ausente: {field}'
                }), 400
        
        # Extrair informações
        id_telefone = data['id_telefone']
        document_type = data['document_type']
        file_name = data['file_name']
        file_base64 = data['file_base64']
        file_size = data.get('file_size', 0)
        
        print(f"\n📥 Recebendo documento:")
        print(f"   - ID Telefone: {id_telefone}")
        print(f"   - Tipo: {document_type}")
        print(f"   - Arquivo: {file_name}")
        print(f"   - Tamanho: {file_size} bytes")
        
        # Decodificar arquivo base64
        try:
            file_content = base64.b64decode(file_base64)
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Erro ao decodificar base64: {str(e)}'
            }), 400
        
        # Criar diretório para o aluno se não existir
        student_dir = os.path.join(UPLOAD_DIR, id_telefone)
        os.makedirs(student_dir, exist_ok=True)
        
        # Nome do arquivo de saída
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_filename = f"{document_type}_{timestamp}_{file_name}"
        output_path = os.path.join(student_dir, output_filename)
        
        # Salvar arquivo
        with open(output_path, 'wb') as f:
            f.write(file_content)
        
        print(f"   ✅ Arquivo salvo em: {output_path}")
        
        # Registrar no log
        log_document(data)
        
        # Aqui você pode adicionar lógica adicional:
        # - Validar o documento
        # - Enviar para um serviço de OCR
        # - Notificar administradores
        # - Atualizar banco de dados
        # - Enviar email de confirmação
        # etc.
        
        # Simular análise do documento
        document_id = f"DOC{timestamp}{id_telefone[-4:]}"
        
        # Retornar resposta de sucesso
        return jsonify({
            'success': True,
            'message': 'Documento recebido e processado com sucesso',
            'document_id': document_id,
            'file_path': output_path,
            'received_at': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        print(f"❌ Erro ao processar documento: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Erro ao processar documento: {str(e)}'
        }), 500


@app.route('/logs', methods=['GET'])
def view_logs():
    """Visualizar logs de documentos recebidos"""
    logs = get_logs()
    return jsonify({
        'success': True,
        'total': len(logs),
        'logs': logs
    })


@app.route('/stats', methods=['GET'])
def get_stats():
    """Estatísticas dos documentos recebidos"""
    logs = get_logs()
    
    # Contar por tipo de documento
    document_types = {}
    students = set()
    
    for log in logs:
        doc_type = log.get('document_type', 'unknown')
        document_types[doc_type] = document_types.get(doc_type, 0) + 1
        students.add(log.get('id_telefone'))
    
    return jsonify({
        'success': True,
        'total_documents': len(logs),
        'total_students': len(students),
        'by_type': document_types
    })


def get_logs():
    """Obter logs salvos"""
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except:
                return []
    return []


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🎓 PUC Docs - Webhook Receptor")
    print("="*60)
    print(f"📂 Diretório de uploads: {os.path.abspath(UPLOAD_DIR)}")
    print(f"📝 Arquivo de log: {os.path.abspath(LOG_FILE)}")
    print("\nEndpoints disponíveis:")
    print("  - POST /webhook        - Receber documentos")
    print("  - GET  /logs           - Ver logs de recebimento")
    print("  - GET  /stats          - Estatísticas")
    print("\n🚀 Iniciando servidor na porta 8080...")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=8080)
