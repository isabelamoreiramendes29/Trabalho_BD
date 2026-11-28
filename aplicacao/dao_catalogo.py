from connection_dao import consultar, executar


def listar_laboratorios():
    return consultar("SELECT * FROM laboratorio ORDER BY id")


def buscar_laboratorios(nome="", pais=""):
    sql = "SELECT * FROM laboratorio WHERE nome LIKE %s AND pais_origem LIKE %s ORDER BY id"
    return consultar(sql, (f"%{nome}%", f"%{pais}%"))


def obter_laboratorio(id_laboratorio):
    linhas = consultar("SELECT * FROM laboratorio WHERE id = %s", (id_laboratorio,))
    return linhas[0] if linhas else None


def inserir_laboratorio(nome, cnpj, pais_origem):
    sql = "INSERT INTO laboratorio (nome, cnpj, pais_origem) VALUES (%s, %s, %s)"
    return executar(sql, (nome, cnpj, pais_origem)) > 0


def atualizar_laboratorio(id_laboratorio, nome, cnpj, pais_origem):
    sql = "UPDATE laboratorio SET nome = %s, cnpj = %s, pais_origem = %s WHERE id = %s"
    return executar(sql, (nome, cnpj, pais_origem, id_laboratorio)) > 0


def remover_laboratorio(id_laboratorio):
    return executar("DELETE FROM laboratorio WHERE id = %s", (id_laboratorio,)) > 0


def listar_principios():
    return consultar("SELECT * FROM principio_ativo ORDER BY id")


def buscar_principios(nome=""):
    sql = "SELECT * FROM principio_ativo WHERE nome LIKE %s ORDER BY id"
    return consultar(sql, (f"%{nome}%",))


def obter_principio(id_principio):
    linhas = consultar("SELECT * FROM principio_ativo WHERE id = %s", (id_principio,))
    return linhas[0] if linhas else None


def inserir_principio(nome, descricao):
    sql = "INSERT INTO principio_ativo (nome, descricao) VALUES (%s, %s)"
    return executar(sql, (nome, descricao)) > 0


def atualizar_principio(id_principio, nome, descricao):
    sql = "UPDATE principio_ativo SET nome = %s, descricao = %s WHERE id = %s"
    return executar(sql, (nome, descricao, id_principio)) > 0


def remover_principio(id_principio):
    return executar("DELETE FROM principio_ativo WHERE id = %s", (id_principio,)) > 0

def listar_medicamentos():
    sql = """
        SELECT m.id, m.nome_comercial, m.preco, m.tarja, m.exigencia_receita,
               m.quantidade_estoque, estoque_nao_vazio(m.quantidade_estoque) AS situacao,
               l.nome AS laboratorio, r.nome_comercial AS referencia
        FROM medicamento m
        JOIN laboratorio l ON l.id = m.laboratorio_id
        LEFT JOIN medicamento r ON r.id = m.medicamento_referencia_id
        ORDER BY m.id
    """
    return consultar(sql)


def buscar_medicamentos(nome="", tarja="", laboratorio=""):
    sql = """
        SELECT m.id, m.nome_comercial, m.preco, m.tarja, m.quantidade_estoque,
               l.nome AS laboratorio
        FROM medicamento m
        JOIN laboratorio l ON l.id = m.laboratorio_id
        WHERE m.nome_comercial LIKE %s AND m.tarja LIKE %s AND l.nome LIKE %s
        ORDER BY m.id
    """
    return consultar(sql, (f"%{nome}%", f"%{tarja}%", f"%{laboratorio}%"))


def obter_medicamento(id_medicamento):
    linhas = consultar("SELECT * FROM medicamento WHERE id = %s", (id_medicamento,))
    return linhas[0] if linhas else None


def inserir_medicamento(nome, preco, tarja, exige_receita, estoque, laboratorio_id, referencia_id=None):
    sql = """
        INSERT INTO medicamento (nome_comercial, preco, tarja, exigencia_receita,
                                 quantidade_estoque, laboratorio_id, medicamento_referencia_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    return executar(sql, (nome, preco, tarja, exige_receita, estoque, laboratorio_id, referencia_id)) > 0


def atualizar_medicamento(id_medicamento, nome, preco, tarja, exige_receita, estoque, laboratorio_id, referencia_id=None):
    sql = """
        UPDATE medicamento
        SET nome_comercial = %s, preco = %s, tarja = %s, exigencia_receita = %s,
            quantidade_estoque = %s, laboratorio_id = %s, medicamento_referencia_id = %s
        WHERE id = %s
    """
    return executar(sql, (nome, preco, tarja, exige_receita, estoque,
                          laboratorio_id, referencia_id, id_medicamento)) > 0


def reajustar_precos(percentual, laboratorio_id=None):
    if laboratorio_id is None:
        sql = "UPDATE medicamento SET preco = ROUND(preco * (1 + %s / 100), 2)"
        return executar(sql, (percentual,))
    sql = "UPDATE medicamento SET preco = ROUND(preco * (1 + %s / 100), 2) WHERE laboratorio_id = %s"
    return executar(sql, (percentual, laboratorio_id))


def remover_medicamento(id_medicamento):
    return executar("DELETE FROM medicamento WHERE id = %s", (id_medicamento,)) > 0

def listar_lotes():
    sql = """
        SELECT lt.id, lt.codigo, lt.data_fabricacao, lt.data_validade, lt.quantidade,
               m.nome_comercial AS medicamento
        FROM lote lt
        JOIN medicamento m ON m.id = lt.medicamento_id
        ORDER BY lt.id
    """
    return consultar(sql)


def buscar_lotes(medicamento="", vence_ate=None):
    sql = """
        SELECT lt.id, lt.codigo, lt.data_fabricacao, lt.data_validade, lt.quantidade,
               m.nome_comercial AS medicamento
        FROM lote lt
        JOIN medicamento m ON m.id = lt.medicamento_id
        WHERE m.nome_comercial LIKE %s
    """
    parametros = [f"%{medicamento}%"]
    if vence_ate:
        sql += " AND lt.data_validade <= %s"
        parametros.append(vence_ate)
    sql += " ORDER BY lt.data_validade"
    return consultar(sql, tuple(parametros))


def obter_lote(id_lote):
    linhas = consultar("SELECT * FROM lote WHERE id = %s", (id_lote,))
    return linhas[0] if linhas else None


def inserir_lote(codigo, data_fabricacao, data_validade, quantidade, medicamento_id):
    sql = """
        INSERT INTO lote (codigo, data_fabricacao, data_validade, quantidade, medicamento_id)
        VALUES (%s, %s, %s, %s, %s)
    """
    return executar(sql, (codigo, data_fabricacao, data_validade, quantidade, medicamento_id)) > 0


def atualizar_lote(id_lote, codigo, data_fabricacao, data_validade, quantidade, medicamento_id):
    sql = """
        UPDATE lote
        SET codigo = %s, data_fabricacao = %s, data_validade = %s,
            quantidade = %s, medicamento_id = %s
        WHERE id = %s
    """
    return executar(sql, (codigo, data_fabricacao, data_validade, quantidade,
                          medicamento_id, id_lote)) > 0


def remover_lote(id_lote):
    return executar("DELETE FROM lote WHERE id = %s", (id_lote,)) > 0


def listar_composicao(medicamento=""):
    sql = """
        SELECT m.nome_comercial AS medicamento, p.nome AS principio_ativo,
               l.nome AS laboratorio
        FROM medicamento m
        JOIN medicamento_has_principio_ativo mp ON mp.medicamento_id = m.id
        JOIN principio_ativo p ON p.id = mp.principio_ativo_id
        JOIN laboratorio l ON l.id = m.laboratorio_id
        WHERE m.nome_comercial LIKE %s
        ORDER BY m.nome_comercial, p.nome
    """
    return consultar(sql, (f"%{medicamento}%",))


def vincular_principio(medicamento_id, principio_id):
    sql = """
        INSERT INTO medicamento_has_principio_ativo (medicamento_id, principio_ativo_id)
        VALUES (%s, %s)
    """
    return executar(sql, (medicamento_id, principio_id)) > 0


def desvincular_principio(medicamento_id, principio_id):
    sql = """
        DELETE FROM medicamento_has_principio_ativo
        WHERE medicamento_id = %s AND principio_ativo_id = %s
    """
    return executar(sql, (medicamento_id, principio_id)) > 0
