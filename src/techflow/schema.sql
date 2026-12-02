-- Estrutura do banco de dados do TechFlow Task Manager.

CREATE TABLE IF NOT EXISTS tarefas (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo      TEXT NOT NULL,
    descricao   TEXT NOT NULL DEFAULT '',
    responsavel TEXT NOT NULL DEFAULT '',
    status      TEXT NOT NULL DEFAULT 'a_fazer'
                CHECK (status IN ('a_fazer', 'em_progresso', 'concluido')),
    prioridade  TEXT NOT NULL DEFAULT 'media'
                CHECK (prioridade IN ('baixa', 'media', 'alta', 'critica')),
    -- Data limite no formato AAAA-MM-DD; NULL indica tarefa sem prazo.
    prazo       TEXT,
    criada_em   TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
