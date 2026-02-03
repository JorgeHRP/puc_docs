# Exemplo de Payload Enviado ao Webhook

Quando um documento é enviado, o sistema faz uma requisição POST para o webhook configurado com o seguinte payload JSON:

## Estrutura do Payload

```json
{
  "id_telefone": "556281508319",
  "document_type": "historico_escolar",
  "document_name": "Histórico Escolar",
  "file_name": "historico_2024.pdf",
  "file_base64": "JVBERi0xLjQKJeLjz9MKMyAwIG9iago8PC9UeXBlL...(string base64 completa)...",
  "file_size": 245678,
  "timestamp": "2024-02-03T10:30:45.123Z"
}
```

## Descrição dos Campos

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id_telefone` | string | Identificador único do aluno (telefone) |
| `document_type` | string | Tipo do documento (chave do banco de dados) |
| `document_name` | string | Nome amigável do documento |
| `file_name` | string | Nome original do arquivo enviado |
| `file_base64` | string | Conteúdo do arquivo codificado em base64 |
| `file_size` | integer | Tamanho do arquivo em bytes |
| `timestamp` | string | Data e hora do envio (ISO 8601) |

## Tipos de Documentos Possíveis

- `historico_escolar` - Histórico Escolar
- `comprovante_matricula` - Comprovante de Matrícula
- `certificado_horas` - Certificado de Horas Complementares
- `termo_compromisso` - Termo de Compromisso de Estágio
- `trabalho_conclusao` - Trabalho de Conclusão de Curso

## Exemplo Completo com Documento Real

```json
{
  "id_telefone": "556281508319",
  "document_type": "comprovante_matricula",
  "document_name": "Comprovante de Matrícula",
  "file_name": "comprovante_puc_2024.pdf",
  "file_base64": "JVBERi0xLjQKJeLjz9MKMyAwIG9iago8PC9UeXBlL1BhZ2UvUGFyZW50IDIgMCBSL1Jlc291cmNlczw8L0ZvbnQ8PC9GMSAzIDAgUj4+Pj4vTWVkaWFCb3hbMCAwIDYxMiA3OTJdL0NvbnRlbnRzIDQgMCBSPj4KZW5kb2JqCjQgMCBvYmoKPDwvTGVuZ3RoIDQ0Pj4Kc3RyZWFtCkJUCi9GMSA0OCBUZgovLzAuMDAwIDAuMDAwIDAuMDAwIFJHCjAgVHIKMTIwIDcyMCBUZAooSGVsbG8gV29ybGQpIFRqCkVUCmVuZHN0cmVhbQplbmRvYmoKMSAwIG9iago8PC9UeXBlL0NhdGFsb2cvUGFnZXMgMiAwIFI+PgplbmRvYmoKMiAwIG9iago8PC9UeXBlL1BhZ2VzL0NvdW50IDEvS2lkc1szIDAgUl0+PgplbmRvYmoKMyAwIG9iago8PC9UeXBlL0ZvbnQvU3VidHlwZS9UeXBlMS9CYXNlRm9udC9UaW1lcy1Sb21hbj4+CmVuZG9iagp4cmVmCjAgNQowMDAwMDAwMDAwIDY1NTM1IGYKMDAwMDAwMDIxMyAwMDAwMCBuCjAwMDAwMDAyNjIgMDAwMDAgbgowMDAwMDAwMzE5IDAwMDAwIG4KMDAwMDAwMDA5MCAwMDAwMCBuCnRyYWlsZXIKPDwvU2l6ZSA1L1Jvb3QgMSAwIFI+PgpzdGFydHhyZWYKNDAxCiUlRU9GCg==",
  "file_size": 401,
  "timestamp": "2024-02-03T14:25:30.456Z"
}
```

## Como Decodificar o Base64

### Python
```python
import base64

# Decodificar base64
file_content = base64.b64decode(payload['file_base64'])

# Salvar arquivo
with open('documento.pdf', 'wb') as f:
    f.write(file_content)
```

### Node.js
```javascript
const fs = require('fs');

// Decodificar base64
const fileContent = Buffer.from(payload.file_base64, 'base64');

// Salvar arquivo
fs.writeFileSync('documento.pdf', fileContent);
```

### PHP
```php
// Decodificar base64
$fileContent = base64_decode($payload['file_base64']);

// Salvar arquivo
file_put_contents('documento.pdf', $fileContent);
```

## Resposta Esperada do Webhook

O webhook deve retornar uma resposta HTTP 200 OK para confirmar o recebimento:

```json
{
  "success": true,
  "message": "Documento recebido com sucesso",
  "document_id": "12345"
}
```

## Headers da Requisição

```
Content-Type: application/json
User-Agent: PUC-Docs-System/1.0
```

## Tratamento de Erros

Se o webhook retornar erro, o sistema continua funcionando e salva o documento no Supabase, mas loga o erro no console do servidor.

## Exemplo de Webhook Receiver (Python/Flask)

```python
from flask import Flask, request, jsonify
import base64

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def receive_document():
    try:
        data = request.get_json()
        
        # Extrair informações
        id_telefone = data['id_telefone']
        document_type = data['document_type']
        file_name = data['file_name']
        file_base64 = data['file_base64']
        
        # Decodificar arquivo
        file_content = base64.b64decode(file_base64)
        
        # Salvar arquivo
        output_path = f"uploads/{id_telefone}_{document_type}_{file_name}"
        with open(output_path, 'wb') as f:
            f.write(file_content)
        
        # Processar documento (validação, análise, etc.)
        # ...
        
        return jsonify({
            'success': True,
            'message': 'Documento recebido com sucesso',
            'document_id': 12345
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

if __name__ == '__main__':
    app.run(port=8080)
```

## Testando o Webhook

Use ferramentas como **Postman**, **Insomnia** ou **cURL** para testar:

```bash
curl -X POST https://seu-webhook.com/endpoint \
  -H "Content-Type: application/json" \
  -d '{
    "id_telefone": "556281508319",
    "document_type": "historico_escolar",
    "document_name": "Histórico Escolar",
    "file_name": "teste.pdf",
    "file_base64": "JVBERi0xLjQK...",
    "file_size": 1234,
    "timestamp": "2024-02-03T10:30:45.123Z"
  }'
```

## Webhook de Teste

Para testar rapidamente, você pode usar serviços gratuitos como:
- **webhook.site** - https://webhook.site
- **RequestBin** - https://requestbin.com
- **Beeceptor** - https://beeceptor.com

Esses serviços fornecem URLs temporárias que mostram todas as requisições recebidas.
