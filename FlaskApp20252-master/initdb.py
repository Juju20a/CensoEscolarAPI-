import sqlite3
import json

DATABASE_NAME = "censoescolar.db"


def load_instituicoes_from_json(cursor):
    """Carrega instituições de ensino do arquivo JSON no banco de dados."""
    try:
        with open('data/instituicoesensino.json', 'r', encoding='utf-8') as f:
            instituicoes = json.load(f)
        
        statement = (
            "INSERT INTO tb_instituicao(codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)"
        )
        
        rows = []
        for inst in instituicoes:
            rows.append((
                str(inst.get('codigo')),
                str(inst.get('nome')),
                int(inst.get('co_uf', 0)),
                int(inst.get('co_municipio', 0)),
                int(inst.get('qt_mat_bas', 0)),
                int(inst.get('qt_mat_prof', 0)),
                int(inst.get('qt_mat_esp', 0))
            ))
        
        cursor.executemany(statement, rows)
        print(f"Carregadas {len(rows)} instituições de ensino do JSON")
    except FileNotFoundError:
        print("Arquivo data/instituicoesensino.json não encontrado. Pulando carga de instituições.")
    except Exception as e:
        print(f"Erro ao carregar instituições: {e}")


def create_tables():
    print("Iniciando criação do banco de dados")
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    with open('schema.sql', 'r', encoding='utf-8') as f:
        print("Criando as tabelas")
        conn.executescript(f.read())

    print("Carregando dados iniciais...")
    load_instituicoes_from_json(cursor)

    print("Inserindo usuário padrão")
    cursor.execute("INSERT INTO tb_usuario (nome, cpf, nascimento) VALUES (?, ?, ?)",
                   ('João da Silva', '00011122255', '2025-10-30'))
    conn.commit()

    print("Banco de dados inicializado com sucesso")
    print("Fechando conexão")
    conn.close()


if __name__ == "__main__":
    create_tables()

