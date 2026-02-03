import os
import base64
import requests
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from dotenv import load_dotenv
from supabase import create_client, Client
from functools import wraps
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Carregar variáveis de ambiente
load_dotenv()

# Configurações
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "puc-docs-secret-key-2024")

# Supabase
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Webhook
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

# Credenciais de login
LOGIN_USER = os.getenv("LOGIN_USER", "admin")
LOGIN_PASSWORD = os.getenv("LOGIN_PASSWORD", "puc2024")

# ID do telefone para demonstração
ID_TELEFONE = os.getenv("ID_TELEFONE", "556281508319")

# Tipos de documentos
DOCUMENT_TYPES = {
    'historico_escolar': 'Histórico Escolar',
    'comprovante_matricula': 'Comprovante de Matrícula',
    'certificado_horas': 'Certificado de Horas Complementares',
    'termo_compromisso': 'Termo de Compromisso de Estágio',
    'trabalho_conclusao': 'Trabalho de Conclusão de Curso'
}

# Decorador para rotas protegidas
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    """Redireciona para login ou dashboard"""
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login"""
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if username == LOGIN_USER and password == LOGIN_PASSWORD:
            session['logged_in'] = True
            session['username'] = username
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'message': 'Credenciais inválidas'}), 401
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout do sistema"""
    session.clear()
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard principal com upload de documentos"""
    return render_template('dashboard.html', 
                         document_types=DOCUMENT_TYPES,
                         username=session.get('username'))


@app.route('/api/documents/status', methods=['GET'])
@login_required
def get_documents_status():
    """Retorna o status de todos os documentos"""
    try:
        # Buscar documentos no Supabase
        response = supabase.table("puc_docs_documentos") \
            .select("*") \
            .eq("id_telefone", ID_TELEFONE) \
            .execute()
        
        if response.data and len(response.data) > 0:
            document_data = response.data[0]
            
            # Preparar resposta com status de cada documento
            status = {}
            for doc_type in DOCUMENT_TYPES.keys():
                value = document_data.get(doc_type)
                # null = não enviado, '1' = enviado/análise, '2' = reprovado, '3' = aceito
                status[doc_type] = {
                    'status': value,
                    'status_text': get_status_text(value),
                    'status_class': get_status_class(value)
                }
            
            return jsonify({
                'success': True,
                'documents': status
            })
        else:
            # Nenhum documento encontrado, retornar todos como null
            status = {}
            for doc_type in DOCUMENT_TYPES.keys():
                status[doc_type] = {
                    'status': None,
                    'status_text': 'Pendente',
                    'status_class': 'pending'
                }
            
            return jsonify({
                'success': True,
                'documents': status
            })
            
    except Exception as e:
        logger.error(f"Erro ao buscar status dos documentos: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Erro ao buscar status dos documentos'
        }), 500


@app.route('/api/documents/upload', methods=['POST'])
@login_required
def upload_document():
    """Upload de documento"""
    try:
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'message': 'Nenhum arquivo enviado'
            }), 400
        
        file = request.files['file']
        document_type = request.form.get('document_type')
        
        if not document_type or document_type not in DOCUMENT_TYPES:
            return jsonify({
                'success': False,
                'message': 'Tipo de documento inválido'
            }), 400
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'message': 'Nenhum arquivo selecionado'
            }), 400
        
        # Validar tamanho do arquivo (10MB)
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > 10 * 1024 * 1024:  # 10MB
            return jsonify({
                'success': False,
                'message': 'Arquivo muito grande. Tamanho máximo: 10MB'
            }), 400
        
        # Ler arquivo e converter para base64
        file_content = file.read()
        file_base64 = base64.b64encode(file_content).decode('utf-8')
        
        # Preparar payload para webhook
        webhook_payload = {
            'id_telefone': ID_TELEFONE,
            'document_type': document_type,
            'document_name': DOCUMENT_TYPES[document_type],
            'file_name': file.filename,
            'file_base64': file_base64,
            'file_size': file_size,
            'timestamp': None  # Será preenchido pelo servidor
        }
        
        # Enviar para webhook
        try:
            webhook_response = requests.post(
                WEBHOOK_URL,
                json=webhook_payload,
                timeout=30
            )
            webhook_response.raise_for_status()
            logger.info(f"Documento {document_type} enviado para webhook com sucesso")
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro ao enviar para webhook: {str(e)}")
            # Continuar mesmo com erro no webhook (para demonstração)
        
        # Atualizar status no Supabase
        # Primeiro, verificar se já existe um registro
        existing = supabase.table("puc_docs_documentos") \
            .select("id") \
            .eq("id_telefone", ID_TELEFONE) \
            .execute()
        
        if existing.data and len(existing.data) > 0:
            # Atualizar registro existente
            update_data = {document_type: '1'}  # Status: enviado
            supabase.table("puc_docs_documentos") \
                .update(update_data) \
                .eq("id_telefone", ID_TELEFONE) \
                .execute()
        else:
            # Criar novo registro
            insert_data = {
                'id_telefone': ID_TELEFONE,
                document_type: '1'  # Status: enviado
            }
            supabase.table("puc_docs_documentos") \
                .insert(insert_data) \
                .execute()
        
        logger.info(f"Documento {document_type} salvo no Supabase com sucesso")
        
        return jsonify({
            'success': True,
            'message': f'{DOCUMENT_TYPES[document_type]} enviado com sucesso!',
            'document_type': document_type
        })
        
    except Exception as e:
        logger.error(f"Erro ao fazer upload: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Erro ao enviar documento. Tente novamente.'
        }), 500


def get_status_text(status):
    """Retorna o texto do status"""
    if status is None or status == '':
        return 'Pendente'
    elif status == '1':
        return 'Em Análise'
    elif status == '2':
        return 'Reprovado'
    elif status == '3':
        return 'Aceito'
    else:
        return 'Desconhecido'


def get_status_class(status):
    """Retorna a classe CSS para o status"""
    if status is None or status == '':
        return 'pending'
    elif status == '1':
        return 'analyzing'
    elif status == '2':
        return 'rejected'
    elif status == '3':
        return 'approved'
    else:
        return 'pending'


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)