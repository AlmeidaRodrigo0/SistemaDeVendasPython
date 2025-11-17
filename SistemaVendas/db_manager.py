import sqlite3

class DBManager:
    def __init__(self, db_nome="vendas.db"):
        # O arquivo do banco de dados será criado nesta pasta
        self.conn = sqlite3.connect(db_nome) 
        self.cursor = self.conn.cursor()
        self._criar_tabelas()

    def _criar_tabelas(self):
        # 1. Tabela CLIENTE
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS cliente (
                id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                telefone TEXT
            )
        """)
        # 2. Tabela PRODUTO
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS produto (
                id_produto INTEGER PRIMARY KEY AUTOINCREMENT,
                descricao TEXT NOT NULL,
                preco REAL NOT NULL
            )
        """)
        # 3. Tabela PEDIDO
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS pedido (
                id_pedido INTEGER PRIMARY KEY AUTOINCREMENT,
                data_pedido TEXT NOT NULL,
                quantidade INTEGER NOT NULL,
                total_item REAL NOT NULL,
                id_cliente INTEGER,
                id_produto INTEGER,
                FOREIGN KEY (id_cliente) REFERENCES cliente(id_cliente),
                FOREIGN KEY (id_produto) REFERENCES produto(id_produto)
            )
        """)
        self.conn.commit()
    
    # Funções de CRUD (Create, Read, Update, Delete)
    def executar_query(self, query, params=()):
        self.cursor.execute(query, params)
        self.conn.commit()
        return self.cursor

    def buscar_dados(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def fechar(self):
        self.conn.close()