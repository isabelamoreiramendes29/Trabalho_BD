import dao_catalogo as dao
from utils import confirmar, data, ler, mostrar_tabela, numero, opcao_de, rodar_menu, sim_nao

TARJAS = ["Sem Tarja", "Vermelha", "Preta"]
TEXTO_TARJAS = "Tarja (1 - Sem Tarja, 2 - Vermelha, 3 - Preta)"


def remover_registro(obter, remover, campo):
    id_registro = ler("ID", int)
    registro = obter(id_registro)
    if registro is None:
        print("Registro não encontrado.")
        return
    if confirmar(f"Remover '{registro[campo]}'?") and remover(id_registro):
        print("Registro removido.")


def mostrar_resultado(sucesso, mensagem):
    print(mensagem if sucesso else "Nenhuma alteração feita.")


def buscar_laboratorios():
    nome = ler("Nome contém (Enter = qualquer)", opcional=True) or ""
    pais = ler("País contém (Enter = qualquer)", opcional=True) or ""
    mostrar_tabela(dao.buscar_laboratorios(nome, pais))


def inserir_laboratorio():
    nome = ler("Nome")
    cnpj = ler("CNPJ (14 dígitos)")
    pais = ler("País de origem")
    mostrar_resultado(dao.inserir_laboratorio(nome, cnpj, pais), "Laboratório cadastrado.")


def atualizar_laboratorio():
    id_laboratorio = ler("ID do laboratório", int)
    atual = dao.obter_laboratorio(id_laboratorio)
    if atual is None:
        print("Laboratório não encontrado.")
        return
    print("(Enter mantém o valor atual)")
    nome = ler("Nome", atual=atual["nome"])
    cnpj = ler("CNPJ", atual=atual["cnpj"])
    pais = ler("País de origem", atual=atual["pais_origem"])
    mostrar_resultado(dao.atualizar_laboratorio(id_laboratorio, nome, cnpj, pais), "Laboratório atualizado.")


def menu_laboratorios():
    rodar_menu("Laboratórios", {
        "1": ("Listar todos", lambda: mostrar_tabela(dao.listar_laboratorios())),
        "2": ("Buscar por nome ou país", buscar_laboratorios),
        "3": ("Cadastrar", inserir_laboratorio),
        "4": ("Atualizar", atualizar_laboratorio),
        "5": ("Remover por ID", lambda: remover_registro(dao.obter_laboratorio, dao.remover_laboratorio, "nome")),
    })


def buscar_principios():
    nome = ler("Nome contém (Enter = qualquer)", opcional=True) or ""
    mostrar_tabela(dao.buscar_principios(nome))


def inserir_principio():
    nome = ler("Nome")
    descricao = ler("Descrição (Enter = sem descrição)", opcional=True)
    mostrar_resultado(dao.inserir_principio(nome, descricao), "Princípio ativo cadastrado.")


def atualizar_principio():
    id_principio = ler("ID do princípio ativo", int)
    atual = dao.obter_principio(id_principio)
    if atual is None:
        print("Princípio ativo não encontrado.")
        return
    print("(Enter mantém o valor atual)")
    nome = ler("Nome", atual=atual["nome"])
    descricao = ler("Descrição", atual=atual["descricao"], opcional=True)
    mostrar_resultado(dao.atualizar_principio(id_principio, nome, descricao), "Princípio ativo atualizado.")


def menu_principios():
    rodar_menu("Princípios ativos", {
        "1": ("Listar todos", lambda: mostrar_tabela(dao.listar_principios())),
        "2": ("Buscar por nome", buscar_principios),
        "3": ("Cadastrar", inserir_principio),
        "4": ("Atualizar", atualizar_principio),
        "5": ("Remover por ID", lambda: remover_registro(dao.obter_principio, dao.remover_principio, "nome")),
    })


def buscar_medicamentos():
    nome = ler("Nome contém (Enter = qualquer)", opcional=True) or ""
    tarja = ler(f"{TEXTO_TARJAS} (Enter = qualquer)", opcao_de(TARJAS), opcional=True) or ""
    laboratorio = ler("Laboratório contém (Enter = qualquer)", opcional=True) or ""
    mostrar_tabela(dao.buscar_medicamentos(nome, tarja, laboratorio))


def ler_dados_medicamento(atual=None):
    atual = atual or {}
    nome = ler("Nome comercial", atual=atual.get("nome_comercial"))
    preco = ler("Preço", numero, atual=atual.get("preco"))
    tarja = ler(TEXTO_TARJAS, opcao_de(TARJAS), atual=atual.get("tarja"))
    receita_atual = None if not atual else bool(atual["exigencia_receita"])
    exige_receita = ler("Exige receita? (s/n)", sim_nao, atual=receita_atual)
    estoque = ler("Quantidade em estoque", int, atual=atual.get("quantidade_estoque"))
    mostrar_tabela(dao.listar_laboratorios())
    laboratorio_id = ler("ID do laboratório", int, atual=atual.get("laboratorio_id"))
    referencia_id = ler("ID do medicamento de referência (Enter = não é genérico)", int,
                        atual=atual.get("medicamento_referencia_id"), opcional=True)
    return nome, preco, tarja, exige_receita, estoque, laboratorio_id, referencia_id


def inserir_medicamento():
    dados = ler_dados_medicamento()
    mostrar_resultado(dao.inserir_medicamento(*dados), "Medicamento cadastrado.")


def atualizar_medicamento():
    id_medicamento = ler("ID do medicamento", int)
    atual = dao.obter_medicamento(id_medicamento)
    if atual is None:
        print("Medicamento não encontrado.")
        return
    print("(Enter mantém o valor atual)")
    dados = ler_dados_medicamento(atual)
    mostrar_resultado(dao.atualizar_medicamento(id_medicamento, *dados), "Medicamento atualizado.")


def reajustar_precos():
    percentual = ler("Percentual de reajuste (ex.: 10 ou -5)", numero)
    laboratorio_id = ler("ID do laboratório (Enter = todos os medicamentos)", int, opcional=True)
    quantidade = dao.reajustar_precos(percentual, laboratorio_id)
    if quantidade >= 0:
        print(f"{quantidade} medicamento(s) reajustado(s).")


def menu_medicamentos():
    rodar_menu("Medicamentos", {
        "1": ("Listar todos", lambda: mostrar_tabela(dao.listar_medicamentos())),
        "2": ("Buscar por nome, tarja ou laboratório", buscar_medicamentos),
        "3": ("Cadastrar", inserir_medicamento),
        "4": ("Atualizar", atualizar_medicamento),
        "5": ("Reajustar preços (todos ou de um laboratório)", reajustar_precos),
        "6": ("Remover por ID", lambda: remover_registro(dao.obter_medicamento, dao.remover_medicamento,
                                                         "nome_comercial")),
    })


def buscar_lotes():
    medicamento = ler("Medicamento contém (Enter = qualquer)", opcional=True) or ""
    vence_ate = ler("Vence até (AAAA-MM-DD, Enter = qualquer data)", data, opcional=True)
    mostrar_tabela(dao.buscar_lotes(medicamento, vence_ate))


def ler_dados_lote(atual=None):
    atual = atual or {}
    codigo = ler("Código do lote", atual=atual.get("codigo"))
    fabricacao = ler("Data de fabricação (AAAA-MM-DD)", data, atual=atual.get("data_fabricacao"))
    validade = ler("Data de validade (AAAA-MM-DD)", data, atual=atual.get("data_validade"))
    quantidade = ler("Quantidade", int, atual=atual.get("quantidade"))
    mostrar_tabela(dao.buscar_medicamentos())
    medicamento_id = ler("ID do medicamento", int, atual=atual.get("medicamento_id"))
    return codigo, fabricacao, validade, quantidade, medicamento_id


def inserir_lote():
    dados = ler_dados_lote()
    mostrar_resultado(dao.inserir_lote(*dados), "Lote cadastrado.")


def atualizar_lote():
    id_lote = ler("ID do lote", int)
    atual = dao.obter_lote(id_lote)
    if atual is None:
        print("Lote não encontrado.")
        return
    print("(Enter mantém o valor atual)")
    dados = ler_dados_lote(atual)
    mostrar_resultado(dao.atualizar_lote(id_lote, *dados), "Lote atualizado.")


def menu_lotes():
    rodar_menu("Lotes", {
        "1": ("Listar todos", lambda: mostrar_tabela(dao.listar_lotes())),
        "2": ("Buscar por medicamento ou validade", buscar_lotes),
        "3": ("Cadastrar", inserir_lote),
        "4": ("Atualizar", atualizar_lote),
        "5": ("Remover por ID", lambda: remover_registro(dao.obter_lote, dao.remover_lote, "codigo")),
    })


def buscar_composicao():
    medicamento = ler("Medicamento contém", opcional=True) or ""
    mostrar_tabela(dao.listar_composicao(medicamento))


def vincular_principio():
    mostrar_tabela(dao.buscar_medicamentos())
    medicamento_id = ler("ID do medicamento", int)
    mostrar_tabela(dao.listar_principios())
    principio_id = ler("ID do princípio ativo", int)
    mostrar_resultado(dao.vincular_principio(medicamento_id, principio_id), "Princípio ativo ligado ao medicamento.")


def desvincular_principio():
    medicamento_id = ler("ID do medicamento", int)
    principio_id = ler("ID do princípio ativo", int)
    mostrar_resultado(dao.desvincular_principio(medicamento_id, principio_id),
                      "Princípio ativo desligado do medicamento.")


def menu_composicao():
    rodar_menu("Composição dos medicamentos (N:M)", {
        "1": ("Listar medicamentos com seus princípios ativos (JOIN N:M)",
              lambda: mostrar_tabela(dao.listar_composicao())),
        "2": ("Buscar a composição de um medicamento", buscar_composicao),
        "3": ("Ligar um princípio ativo a um medicamento", vincular_principio),
        "4": ("Desligar um princípio ativo de um medicamento", desvincular_principio),
    })


def menu_catalogo():
    rodar_menu("Catálogo", {
        "1": ("Laboratórios", menu_laboratorios),
        "2": ("Princípios ativos", menu_principios),
        "3": ("Medicamentos", menu_medicamentos),
        "4": ("Lotes", menu_lotes),
        "5": ("Composição dos medicamentos", menu_composicao),
    })


if __name__ == "__main__":
    menu_catalogo()
