CREATE TABLE IF NOT EXISTS tb_instituicao (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo TEXT NOT NULL,
        nome TEXT NOT NULL,
        co_uf INTEGER NOT NULL,
        co_municipio INTEGER NOT NULL,
        qt_mat_bas INTEGER NOT NULL,
        qt_mat_prof INTEGER NOT NULL,
        qt_mat_esp INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS tb_usuario (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        cpf TEXT NOT NULL,
        nascimento DATE NOT NULL
);

-- Índices para melhorar performance em buscas frequentes
CREATE INDEX IF NOT EXISTS idx_instituicao_uf ON tb_instituicao(co_uf);
CREATE INDEX IF NOT EXISTS idx_instituicao_codigo ON tb_instituicao(codigo);
CREATE INDEX IF NOT EXISTS idx_usuario_cpf ON tb_usuario(cpf);
