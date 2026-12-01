import mysql.connector
from connection_dao import consultar, executar, get_connection, close_connection


# CRUD de vendas
SQL_VENDAS = """
    SELECT v.id, v.data_venda, v.hora_venda, v.valor_total,
           v.forma_pagamento, c.nome AS cliente, f.nome AS farmaceutico
    FROM venda v
    JOIN cliente c ON c.id = v.cliente_id
    JOIN farmaceutico f ON f.id = v.farmaceutico_id
"""


def listar_vendas():
    return consultar(SQL_VENDAS + " ORDER BY v.id")


def buscar_vendas(cliente="", forma_pagamento="", data_venda=None, id_venda=None):
    sql = SQL_VENDAS + " WHERE c.nome LIKE %s AND v.forma_pagamento LIKE %s"
    parametros = [f"%{cliente}%", f"%{forma_pagamento}%"]
    if data_venda is not None:
        sql += " AND v.data_venda = %s"
        parametros.append(data_venda)
    if id_venda is not None:
        sql += " AND v.id = %s"
        parametros.append(id_venda)
    return consultar(sql + " ORDER BY v.id", tuple(parametros))


def obter_venda(id_venda):
    linhas = consultar("SELECT * FROM venda WHERE id = %s", (id_venda,))
    return linhas[0] if linhas else None


def inserir_venda(data_venda, hora_venda, forma_pagamento, cliente_id, farmaceutico_id):
    sql = """
        INSERT INTO venda (data_venda, hora_venda, forma_pagamento, cliente_id, farmaceutico_id)
        VALUES (%s, %s, %s, %s, %s)
    """
    return executar(sql, (data_venda, hora_venda, forma_pagamento, cliente_id, farmaceutico_id)) > 0


def atualizar_venda(id_venda, data_venda, hora_venda, forma_pagamento, cliente_id, farmaceutico_id):
    sql = """
        UPDATE venda SET data_venda = %s, hora_venda = %s, forma_pagamento = %s,
                         cliente_id = %s, farmaceutico_id = %s
        WHERE id = %s
    """
    return executar(sql, (data_venda, hora_venda, forma_pagamento, cliente_id,
                          farmaceutico_id, id_venda)) > 0


# Operacoes que alteram mais de uma tabela precisam de uma transacao.
# executar() abre uma conexao e faz commit a cada chamada; por isso usamos
# a mesma conexao nas operacoes compostas, como no dao_pessoas.py.
def _transacao(operacao):
    conn = get_connection()
    if conn is None:
        return False
    cursor = conn.cursor(dictionary=True)
    try:
        operacao(cursor)
        conn.commit()
        return True
    except (mysql.connector.Error, ValueError) as e:
        conn.rollback()
        print(f"Erro na operação: {e}")
        return False
    finally:
        close_connection(conn, cursor)


def _bloquear_venda(cursor, venda_id):
    cursor.execute("SELECT id FROM venda WHERE id = %s FOR UPDATE", (venda_id,))
    if cursor.fetchone() is None:
        raise ValueError("Venda não encontrada.")


def _atualizar_total(cursor, venda_id):
    cursor.execute("""
        UPDATE venda SET valor_total = (
            SELECT COALESCE(SUM(quantidade * preco_unitario), 0)
            FROM item_venda WHERE venda_id = %s
        ) WHERE id = %s
    """, (venda_id, venda_id))


def remover_venda(id_venda):
    def operacao(cursor):
        _bloquear_venda(cursor, id_venda)
        # O trigger devolve_estoque atua para cada item removido.
        cursor.execute("DELETE FROM item_venda WHERE venda_id = %s", (id_venda,))
        cursor.execute("DELETE FROM venda WHERE id = %s", (id_venda,))
    return _transacao(operacao)


# CRUD de itens de venda (chave primaria composta)
SQL_ITENS = """
    SELECT iv.venda_id, iv.medicamento_id, m.nome_comercial AS medicamento,
           iv.quantidade, iv.preco_unitario,
           iv.quantidade * iv.preco_unitario AS subtotal
    FROM item_venda iv
    JOIN medicamento m ON m.id = iv.medicamento_id
"""


def listar_itens():
    return consultar(SQL_ITENS + " ORDER BY iv.venda_id, iv.medicamento_id")


def buscar_itens(venda_id=None, medicamento="", medicamento_id=None):
    sql = SQL_ITENS + " WHERE m.nome_comercial LIKE %s"
    parametros = [f"%{medicamento}%"]
    if venda_id is not None:
        sql += " AND iv.venda_id = %s"
        parametros.append(venda_id)
    if medicamento_id is not None:
        sql += " AND iv.medicamento_id = %s"
        parametros.append(medicamento_id)
    return consultar(sql + " ORDER BY iv.venda_id, iv.medicamento_id", tuple(parametros))


def obter_item(venda_id, medicamento_id):
    linhas = consultar("SELECT * FROM item_venda WHERE venda_id = %s AND medicamento_id = %s",
                       (venda_id, medicamento_id))
    return linhas[0] if linhas else None


def inserir_item(venda_id, medicamento_id, quantidade):
    def operacao(cursor):
        if quantidade <= 0:
            raise ValueError("A quantidade deve ser positiva.")
        _bloquear_venda(cursor, venda_id)
        cursor.execute("SELECT preco, quantidade_estoque FROM medicamento WHERE id = %s FOR UPDATE",
                       (medicamento_id,))
        medicamento = cursor.fetchone()
        if medicamento is None:
            raise ValueError("Medicamento não encontrado.")
        if quantidade > medicamento["quantidade_estoque"]:
            raise ValueError("Estoque insuficiente.")
        cursor.execute("""
            INSERT INTO item_venda (venda_id, medicamento_id, quantidade, preco_unitario)
            VALUES (%s, %s, %s, %s)
        """, (venda_id, medicamento_id, quantidade, medicamento["preco"]))
        # O trigger baixa_estoque ja desconta a quantidade.
        _atualizar_total(cursor, venda_id)
    return _transacao(operacao)


def atualizar_item(venda_id, medicamento_id, quantidade, preco_unitario):
    def operacao(cursor):
        if quantidade <= 0 or not preco_unitario.is_finite() or preco_unitario < 0:
            raise ValueError("Quantidade ou preço inválido.")
        _bloquear_venda(cursor, venda_id)
        cursor.execute("""
            SELECT quantidade FROM item_venda
            WHERE venda_id = %s AND medicamento_id = %s FOR UPDATE
        """, (venda_id, medicamento_id))
        item = cursor.fetchone()
        if item is None:
            raise ValueError("Item não encontrado.")
        diferenca = quantidade - item["quantidade"]
        # Nao ha trigger de UPDATE. Ajustamos apenas a diferenca.
        if diferenca != 0:
            cursor.execute("""
                UPDATE medicamento SET quantidade_estoque = quantidade_estoque - %s
                WHERE id = %s AND quantidade_estoque >= %s
            """, (diferenca, medicamento_id, max(diferenca, 0)))
            if cursor.rowcount == 0:
                raise ValueError("Estoque insuficiente.")
        cursor.execute("""
            UPDATE item_venda SET quantidade = %s, preco_unitario = %s
            WHERE venda_id = %s AND medicamento_id = %s
        """, (quantidade, preco_unitario, venda_id, medicamento_id))
        _atualizar_total(cursor, venda_id)
    return _transacao(operacao)


def remover_item(venda_id, medicamento_id):
    def operacao(cursor):
        _bloquear_venda(cursor, venda_id)
        cursor.execute("DELETE FROM item_venda WHERE venda_id = %s AND medicamento_id = %s",
                       (venda_id, medicamento_id))
        if cursor.rowcount == 0:
            raise ValueError("Item não encontrado.")
        # O trigger devolve_estoque ja repoe a quantidade.
        _atualizar_total(cursor, venda_id)
    return _transacao(operacao)
