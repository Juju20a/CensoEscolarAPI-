import sqlite3
from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

DATABASE_NAME = "censoescolar.db"

# Tamanho padrão de página para endpoints de listagem
DEFAULT_PAGE_SIZE = 20


def get_db():
    """Retorna uma conexão com o banco de dados."""
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row  # Permite acessar colunas por nome
    return conn


def is_data_valida(data_string):
    """Valida se a string está em formato YYYY-MM-DD."""
    try:
        datetime.strptime(data_string, '%Y-%m-%d')
        return True
    except ValueError:
        return False




@app.get("/")
def index():
    """Retorna versão da API."""
    return '{"versao":"2.0.0"}', 200


# ============================================================================
# ENDPOINTS DE USUÁRIOS
# ============================================================================

@app.get("/usuarios")
def getUsuarios():
    """
    Lista usuários com paginação.
    Query params: page (padrão 1), page_size (padrão 20)
    """
    try:
        page = max(1, int(request.args.get('page', 1)))
        page_size = min(100, int(request.args.get('page_size', DEFAULT_PAGE_SIZE)))
        offset = (page - 1) * page_size

        conn = get_db()
        cursor = conn.cursor()

        # Contar total de registros
        cursor.execute("SELECT COUNT(*) as total FROM tb_usuario")
        total = cursor.fetchone()['total']

        # Buscar página
        cursor.execute(
            "SELECT id, nome, cpf, nascimento FROM tb_usuario ORDER BY id LIMIT ? OFFSET ?",
            (page_size, offset)
        )
        rows = cursor.fetchall()
        conn.close()

        usuarios = [dict(row) for row in rows]

        return jsonify({
            "usuarios": usuarios,
            "paginacao": {
                "total": total,
                "pagina": page,
                "tamanho_pagina": page_size,
                "total_paginas": (total + page_size - 1) // page_size
            }
        }), 200
    except Exception as e:
        return {"mensagem": f"Erro ao listar usuários: {str(e)}"}, 500


@app.get("/usuarios/<int:id>")
def getUsuariosById(id: int):
    """Busca um usuário pelo ID."""
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT id, nome, cpf, nascimento FROM tb_usuario WHERE id = ?", (id,))
        row = cursor.fetchone()
        conn.close()

        if row is None:
            return {"mensagem": "Usuário não encontrado"}, 404

        return jsonify(dict(row)), 200
    except Exception as e:
        return {"mensagem": f"Erro ao buscar usuário: {str(e)}"}, 500


@app.post("/usuarios")
def setUsuario():
    """
    Cria um novo usuário.
    Body: {"nome": "...", "cpf": "...", "nascimento": "YYYY-MM-DD"}
    """
    try:
        usuarioJson = request.get_json()

        # Validações
        nome = usuarioJson.get('nome', '').strip()
        if (not nome) or (not all(part.isalpha() for part in nome.split())):
            return {"mensagem": "O nome do usuário é inválido!"}, 400

        cpf = usuarioJson.get('cpf', '').strip()
        if (not cpf) or (len(cpf) != 11) or (not cpf.isdigit()):
            return {"mensagem": "O cpf do usuário é inválido!"}, 400

        nascimento = usuarioJson.get('nascimento', '').strip()
        if not is_data_valida(nascimento):
            return {"mensagem": "A data de nascimento do usuário é inválida!"}, 400

        # Inserir no banco
        conn = get_db()
        cursor = conn.cursor()

        statement = "INSERT INTO tb_usuario(nome, cpf, nascimento) VALUES (?, ?, ?)"
        cursor.execute(statement, (nome, cpf, nascimento))
        id_novo = cursor.lastrowid

        conn.commit()
        conn.close()

        usuarioJson_response = {
            "id": id_novo,
            "nome": nome,
            "cpf": cpf,
            "nascimento": nascimento
        }

        return usuarioJson_response, 201
    except Exception as e:
        return {"mensagem": f"Erro ao criar usuário: {str(e)}"}, 500


@app.put("/usuarios/<int:id>")
def updateUsuario(id: int):
    """
    Atualiza um usuário existente.
    Body: {"nome": "...", "cpf": "...", "nascimento": "YYYY-MM-DD"}
    """
    try:
        usuarioJson = request.get_json()

        conn = get_db()
        cursor = conn.cursor()

        # Verificar se usuário existe
        cursor.execute("SELECT id FROM tb_usuario WHERE id = ?", (id,))
        if cursor.fetchone() is None:
            conn.close()
            return {"mensagem": "Usuário não encontrado"}, 404

        # Validações
        nome = usuarioJson.get('nome', '').strip()
        if (not nome) or (not all(part.isalpha() for part in nome.split())):
            conn.close()
            return {"mensagem": "O nome do usuário é inválido!"}, 400

        cpf = usuarioJson.get('cpf', '').strip()
        if (not cpf) or (len(cpf) != 11) or (not cpf.isdigit()):
            conn.close()
            return {"mensagem": "O cpf do usuário é inválido!"}, 400

        nascimento = usuarioJson.get('nascimento', '').strip()
        if not is_data_valida(nascimento):
            conn.close()
            return {"mensagem": "A data de nascimento do usuário é inválida!"}, 400

        # Atualizar
        statement = "UPDATE tb_usuario SET nome = ?, cpf = ?, nascimento = ? WHERE id = ?"
        cursor.execute(statement, (nome, cpf, nascimento, id))
        conn.commit()
        conn.close()

        return {
            "id": id,
            "nome": nome,
            "cpf": cpf,
            "nascimento": nascimento
        }, 200
    except Exception as e:
        return {"mensagem": f"Erro ao atualizar usuário: {str(e)}"}, 500


@app.delete("/usuarios/<int:id>")
def deleteUsuario(id: int):
    """Deleta um usuário."""
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM tb_usuario WHERE id = ?", (id,))
        if cursor.fetchone() is None:
            conn.close()
            return {"mensagem": "Usuário não encontrado"}, 404

        cursor.execute("DELETE FROM tb_usuario WHERE id = ?", (id,))
        conn.commit()
        conn.close()

        return {"mensagem": "Usuário deletado com sucesso"}, 200
    except Exception as e:
        return {"mensagem": f"Erro ao deletar usuário: {str(e)}"}, 500


# ============================================================================
# ENDPOINTS DE INSTITUIÇÕES DE ENSINO
# ============================================================================

@app.get("/instituicoesensino")
def listar_instituicoes():
    """
    Lista instituições de ensino com paginação.
    Query params: page (padrão 1), page_size (padrão 20), co_uf (opcional: filtrar por UF)
    """
    try:
        page = max(1, int(request.args.get('page', 1)))
        page_size = min(100, int(request.args.get('page_size', DEFAULT_PAGE_SIZE)))
        co_uf = request.args.get('co_uf')
        offset = (page - 1) * page_size

        conn = get_db()
        cursor = conn.cursor()

        # Contar total de registros (com filtro opcional)
        if co_uf:
            cursor.execute("SELECT COUNT(*) as total FROM tb_instituicao WHERE co_uf = ?", (int(co_uf),))
        else:
            cursor.execute("SELECT COUNT(*) as total FROM tb_instituicao")
        total = cursor.fetchone()['total']

        # Buscar página
        if co_uf:
            cursor.execute(
                "SELECT id, codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp "
                "FROM tb_instituicao WHERE co_uf = ? ORDER BY id LIMIT ? OFFSET ?",
                (int(co_uf), page_size, offset)
            )
        else:
            cursor.execute(
                "SELECT id, codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp "
                "FROM tb_instituicao ORDER BY id LIMIT ? OFFSET ?",
                (page_size, offset)
            )
        rows = cursor.fetchall()
        conn.close()

        instituicoes = [dict(row) for row in rows]

        return jsonify({
            "instituicoes": instituicoes,
            "paginacao": {
                "total": total,
                "pagina": page,
                "tamanho_pagina": page_size,
                "total_paginas": (total + page_size - 1) // page_size
            }
        }), 200
    except Exception as e:
        return {"mensagem": f"Erro ao listar instituições: {str(e)}"}, 500


@app.get("/instituicoesensino/<int:id>")
def getInstituicoesEnsinoById(id: int):
    """Busca uma instituição pelo ID."""
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp "
            "FROM tb_instituicao WHERE id = ?",
            (id,)
        )
        row = cursor.fetchone()
        conn.close()

        if row is None:
            return {"mensagem": "Instituição não encontrada"}, 404

        return jsonify(dict(row)), 200
    except Exception as e:
        return {"mensagem": f"Erro ao buscar instituição: {str(e)}"}, 500


@app.post("/instituicoesensino")
def criar_instituicao():
    """
    Cria uma nova instituição de ensino.
    Body: {"codigo": "...", "nome": "...", "co_uf": 25, "co_municipio": ..., "qt_mat_bas": ..., ...}
    """
    try:
        dados = request.get_json()

        # Validações básicas
        if not dados.get('codigo') or not dados.get('nome'):
            return {"mensagem": "Campos obrigatórios faltando: codigo, nome"}, 400

        conn = get_db()
        cursor = conn.cursor()

        statement = (
            "INSERT INTO tb_instituicao(codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)"
        )
        cursor.execute(statement, (
            dados.get('codigo'),
            dados.get('nome'),
            dados.get('co_uf', 0),
            dados.get('co_municipio', 0),
            dados.get('qt_mat_bas', 0),
            dados.get('qt_mat_prof', 0),
            dados.get('qt_mat_esp', 0)
        ))
        id_novo = cursor.lastrowid
        conn.commit()
        conn.close()

        return {
            "id": id_novo,
            "codigo": dados.get('codigo'),
            "nome": dados.get('nome'),
            "co_uf": dados.get('co_uf', 0),
            "co_municipio": dados.get('co_municipio', 0),
            "qt_mat_bas": dados.get('qt_mat_bas', 0),
            "qt_mat_prof": dados.get('qt_mat_prof', 0),
            "qt_mat_esp": dados.get('qt_mat_esp', 0)
        }, 201
    except Exception as e:
        return {"mensagem": f"Erro ao criar instituição: {str(e)}"}, 500


@app.put("/instituicoesensino/<int:id>")
def atualizar_instituicao(id: int):
    """Atualiza uma instituição existente."""
    try:
        dados = request.get_json()

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM tb_instituicao WHERE id = ?", (id,))
        if cursor.fetchone() is None:
            conn.close()
            return {"mensagem": "Instituição não encontrada"}, 404

        statement = (
            "UPDATE tb_instituicao SET codigo = ?, nome = ?, co_uf = ?, co_municipio = ?, "
            "qt_mat_bas = ?, qt_mat_prof = ?, qt_mat_esp = ? WHERE id = ?"
        )
        cursor.execute(statement, (
            dados.get('codigo'),
            dados.get('nome'),
            dados.get('co_uf'),
            dados.get('co_municipio'),
            dados.get('qt_mat_bas'),
            dados.get('qt_mat_prof'),
            dados.get('qt_mat_esp'),
            id
        ))
        conn.commit()
        conn.close()

        return {
            "id": id,
            "codigo": dados.get('codigo'),
            "nome": dados.get('nome'),
            "co_uf": dados.get('co_uf'),
            "co_municipio": dados.get('co_municipio'),
            "qt_mat_bas": dados.get('qt_mat_bas'),
            "qt_mat_prof": dados.get('qt_mat_prof'),
            "qt_mat_esp": dados.get('qt_mat_esp')
        }, 200
    except Exception as e:
        return {"mensagem": f"Erro ao atualizar instituição: {str(e)}"}, 500


@app.delete("/instituicoesensino/<int:id>")
def deletar_instituicao(id: int):
    """Deleta uma instituição."""
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM tb_instituicao WHERE id = ?", (id,))
        if cursor.fetchone() is None:
            conn.close()
            return {"mensagem": "Instituição não encontrada"}, 404

        cursor.execute("DELETE FROM tb_instituicao WHERE id = ?", (id,))
        conn.commit()
        conn.close()

        return {"mensagem": "Instituição deletada com sucesso"}, 200
    except Exception as e:
        return {"mensagem": f"Erro ao deletar instituição: {str(e)}"}, 500


# ============================================================================
# EXECUTAR A APLICAÇÃO
# ============================================================================

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
