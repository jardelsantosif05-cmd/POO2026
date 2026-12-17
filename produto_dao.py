import sqlite3
from produto import Produto


class ProdutoDAO:
    def __init__(self, nome_banco: str = "sisvenda.db"):
        self.nome_banco = nome_banco
        self._criar_tabela()

    def _conectar(self):
        return sqlite3.connect(self.nome_banco)

    def _criar_tabela(self):
        sql = """
        CREATE TABLE IF NOT EXISTS produtos (
            codigo TEXT PRIMARY KEY,
            descricao TEXT NOT NULL,
            preco_unitario REAL NOT NULL,
            estoque INTEGER NOT NULL DEFAULT 0
        )
        """
        with self._conectar() as conn:
            conn.execute(sql)
            conn.commit()

    def inserir(self, produto: Produto) -> bool:
        sql = """
        INSERT INTO produtos (codigo, descricao, preco_unitario, estoque)
        VALUES (?, ?, ?, ?)
        """
        try:
            with self._conectar() as conn:
                conn.execute(
                    sql,
                    (
                        produto.codigo,
                        produto.descricao,
                        produto.preco_unitario,
                        produto.estoque,
                    ),
                )
                conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def pesquisar(self, codigo: str) -> Produto | None:
        sql = """
        SELECT codigo, descricao, preco_unitario, estoque
        FROM produtos
        WHERE codigo = ?
        """
        with self._conectar() as conn:
            cursor = conn.execute(sql, (codigo,))
            linha = cursor.fetchone()

        if linha is None:
            return None

        codigo_db, descricao_db, preco_db, estoque_db = linha
        return Produto(codigo_db, descricao_db, preco_db, estoque_db)

    def alterar(self, produto: Produto) -> bool:
        sql = """
        UPDATE produtos
        SET descricao = ?, preco_unitario = ?, estoque = ?
        WHERE codigo = ?
        """
        with self._conectar() as conn:
            cursor = conn.execute(
                sql,
                (
                    produto.descricao,
                    produto.preco_unitario,
                    produto.estoque,
                    produto.codigo,
                ),
            )
            conn.commit()
            return cursor.rowcount > 0

    def remover(self, codigo: str) -> bool:
        sql = "DELETE FROM produtos WHERE codigo = ?"
        with self._conectar() as conn:
            cursor = conn.execute(sql, (codigo,))
            conn.commit()
            return cursor.rowcount > 0

    def listar(self) -> list[Produto]:
        sql = """
        SELECT codigo, descricao, preco_unitario, estoque
        FROM produtos
        ORDER BY codigo
        """
        with self._conectar() as conn:
            cursor = conn.execute(sql)
            linhas = cursor.fetchall()

        return [
            Produto(codigo_db, descricao_db, preco_db, estoque_db)
            for codigo_db, descricao_db, preco_db, estoque_db in linhas
        ]
