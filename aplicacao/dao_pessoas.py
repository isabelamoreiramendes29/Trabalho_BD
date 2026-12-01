from mysql.connector import Error
from connection_dao import close_connection, consultar, executar, get_connection

def listar_farmaceuticos():
    sql = """
        SELECT 
        f.id, f.nome, f.cpf, f.data_admissao, f.turno, 
        l.nome AS laboratorio
        FROM farmaceutico f
        JOIN laboratorio l ON l.id = f.laboratorio_id
        ORDER BY f.id
        """
    return consultar(sql)

def buscar_farmaceuticos(nome="", turno="", laboratorio=""):
    sql = """
        SELECT 
                f.id, f.nome, f.cpf, f.data_admissao, f.turno, 
                l.nome AS laboratorio
                FROM farmaceutico f
                JOIN laboratorio l ON l.id = f.laboratorio_id
                WHERE f.nome LIKE %s AND f.turno LIKE %s AND l.nome LIKE %s
                ORDER BY f.id
    """
    return consultar(sql, (f"%{nome}%", f"%{turno}%", f"%{laboratorio}%"))
        
def obter_farmaceutico(id_farmaceutico):
    linhas = consultar("SELECT * FROM farmaceutico WHERE id = %s", (id_farmaceutico,))
    return linhas[0] if linhas else None

def inserir_farmaceutico(nome, cpf, data_admissao, turno, laboratorio_id):
    sql = "INSERT INTO farmaceutico (nome, cpf, data_admissao, turno, laboratorio_id) VALUES (%s, %s, %s, %s, %s)"
    return executar(sql, (nome, cpf, data_admissao, turno, laboratorio_id)) > 0

def atualizar_farmaceutico(id_farmaceutico, nome, cpf, data_admissao, turno, laboratorio_id):
    sql = """
        UPDATE farmaceutico
        SET nome = %s, cpf = %s, data_admissao = %s, turno = %s, laboratorio_id = %s
        WHERE id = %s
    """
    return executar(sql, (nome, cpf, data_admissao, turno, laboratorio_id, id_farmaceutico)) > 0

def alterar_turno_em_massa(turno, laboratorio_id=None):
    if laboratorio_id is None:
        return executar("UPDATE farmaceutico SET turno = %s", (turno,))
    return executar("UPDATE farmaceutico SET turno = %s WHERE laboratorio_id = %s",
    (turno, laboratorio_id))

def remover_farmaceutico(id_farmaceutico):
    conn = get_connection()
    if conn is None:
        return False
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM registro_crf WHERE farmaceutico_id = %s", (id_farmaceutico,))
        cursor.execute("DELETE FROM farmaceutico WHERE id = %s", (id_farmaceutico,))
        conn.commit()
        return cursor.rowcount > 0
    except Error as e:
        conn.rollback()
        print(f"Erro ao remover: {e.msg}")
        return False
    finally:
        close_connection(conn, cursor)

def listar_registros():
    sql = """
            SELECT 
            r.farmaceutico_id, r.numero_crf, r.uf, r.data_validade,
            f.nome AS farmaceutico
            FROM registro_crf r
            JOIN farmaceutico f ON f.id = r.farmaceutico_id 
            ORDER BY r.farmaceutico_id
            """
    return consultar(sql)

def obter_registro(farmaceutico_id):
    linhas = consultar("SELECT * FROM registro_crf WHERE farmaceutico_id = %s", (farmaceutico_id,))
    return linhas[0] if linhas else None

def buscar_registros(numero="", uf="", vence_ate=None):
    sql = """
        SELECT r.farmaceutico_id, f.nome AS farmaceutico, r.numero_crf, r.uf, r.data_validade
        FROM registro_crf r
        JOIN farmaceutico f ON f.id = r.farmaceutico_id
        WHERE r.numero_crf LIKE %s AND r.uf LIKE %s
    """
    parametros = [f"%{numero}%", f"%{uf}%"]
    if vence_ate:
        sql += "AND r.data_validade <= %s"
        parametros.append(vence_ate)
    sql += " ORDER BY r.data_validade"
    return consultar(sql, tuple(parametros))

def inserir_registro(farmaceutico_id, numero_crf, uf, data_validade):
    sql = "INSERT INTO registro_crf (farmaceutico_id, numero_crf, uf, data_validade) VALUES (%s, %s, %s, %s)"
    return executar(sql, (farmaceutico_id, numero_crf, uf, data_validade)) > 0

def atualizar_registro(farmaceutico_id, numero_crf, uf, data_validade):
    sql = """
        UPDATE registro_crf
        SET numero_crf = %s, uf = %s, data_validade = %s
        WHERE farmaceutico_id = %s
    """
    return executar(sql, (numero_crf, uf, data_validade, farmaceutico_id)) > 0

def remover_registro_crf(farmaceutico_id):
    return executar("DELETE FROM registro_crf WHERE farmaceutico_id = %s", (farmaceutico_id,)) > 0

def prorrogar_validades(meses, uf=None):
    """UPDATE sem filtro (todos os registros) ou filtrado por UF."""
    if uf is None:
        sql = "UPDATE registro_crf SET data_validade = DATE_ADD(data_validade, INTERVAL %s MONTH)"
        return executar(sql, (meses,))
    sql = """
        UPDATE registro_crf SET data_validade = DATE_ADD(data_validade, INTERVAL %s MONTH)
        WHERE uf = %s
    """
    return executar(sql, (meses, uf))

def listar_farmaceuticos_com_crf(nome=""):
    sql = """
        SELECT f.id AS id_farmaceutico, f.nome AS nome_farmaceutico, f.cpf, f.data_admissao, f.turno, r.numero_crf, r.uf, r.data_validade
        FROM farmaceutico AS f
        INNER JOIN registro_crf AS r ON r.farmaceutico_id = f.id
        WHERE f.nome LIKE %s
        ORDER BY f.nome
        """
    return consultar(sql, (f"%{nome}%",))

def listar_clientes():
    return consultar("SELECT * FROM cliente ORDER BY id")

def buscar_clientes(nome="", cpf=""):
    sql = "SELECT * FROM cliente WHERE nome LIKE %s AND cpf LIKE %s ORDER BY id"
    return consultar(sql, (f"%{nome}%", f"%{cpf}%"))

def obter_cliente(id_cliente):
    linhas = consultar("SELECT * FROM cliente WHERE id = %s", (id_cliente,))
    return linhas[0] if linhas else None


def inserir_cliente(nome, cpf, telefone, data_nascimento):
    sql = "INSERT INTO cliente (nome, cpf, telefone, data_nascimento) VALUES (%s, %s, %s, %s)"
    return executar(sql, (nome, cpf, telefone, data_nascimento)) > 0


def atualizar_cliente(id_cliente, nome, cpf, telefone, data_nascimento):
    sql = """
        UPDATE cliente SET nome = %s, cpf = %s, telefone = %s, data_nascimento = %s
        WHERE id = %s
    """
    return executar(sql, (nome, cpf, telefone, data_nascimento, id_cliente)) > 0


def remover_cliente(id_cliente):
    return executar("DELETE FROM cliente WHERE id = %s", (id_cliente,)) > 0

def listar_compras_por_cliente(nome=""):
    """JOIN 1:N cliente -> venda."""
    sql = """
        SELECT c.nome AS cliente, COUNT(v.id) AS quantidade_compras, COALESCE(SUM(v.valor_total), 0) AS total_gasto
        FROM cliente AS c
        LEFT JOIN venda AS v ON v.cliente_id = c.id
        WHERE c.nome LIKE %s
        GROUP BY c.id, c.nome
        ORDER BY total_gasto DESC
    """
    return consultar(sql, (f"%{nome}%",))

def listar_vendas_completas(cliente=""):
    sql = """
        SELECT
        v.id AS venda,
        v.data_venda,
        c.nome AS cliente,
        f.nome AS farmaceutico,
        m.nome_comercial AS medicamento,
        iv.quantidade,
        iv.preco_unitario,
        iv.quantidade * iv.preco_unitario AS subtotal
    FROM venda AS v
    INNER JOIN cliente AS c ON c.id = v.cliente_id
    INNER JOIN farmaceutico AS f ON f.id = v.farmaceutico_id
    INNER JOIN item_venda AS iv ON iv.venda_id = v.id
    INNER JOIN medicamento AS m ON m.id = iv.medicamento_id
    WHERE c.nome LIKE %s
    ORDER BY v.data_venda, v.id
"""
    return consultar(sql, (f"%{cliente}%",))