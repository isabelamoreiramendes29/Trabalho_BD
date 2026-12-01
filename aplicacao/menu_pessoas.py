import dao_pessoas as dao
from dao_catalogo import listar_laboratorios
from utils import data, ler, mostrar_resultado, mostrar_tabela, opcao_de, remover_registro, rodar_menu

TURNOS = ["MANHA", "TARDE", "NOITE"]
TEXTO_TURNOS = "Turno (1 - Manhã, 2 - Tarde, 3 - Noite)"


def uf(texto):
    if len(texto) == 2 and texto.isalpha():
        return texto.upper()
    raise ValueError


def buscar_farmaceuticos():
    nome = ler("Nome contém (Enter = qualquer)", opcional=True) or ""
    turno = ler(f"{TEXTO_TURNOS} (Enter = qualquer)", opcao_de(TURNOS), opcional=True) or ""
    laboratorio = ler("Laboratório contém (Enter = qualquer)", opcional=True) or ""
    mostrar_tabela(dao.buscar_farmaceuticos(nome, turno, laboratorio))


def ler_dados_farmaceutico(atual=None):
    atual = atual or {}
    nome = ler("Nome", atual=atual.get("nome"))
    cpf = ler("CPF (11 dígitos)", atual=atual.get("cpf"))
    admissao = ler("Data de admissão (AAAA-MM-DD)", data, atual=atual.get("data_admissao"))
    turno = ler(TEXTO_TURNOS, opcao_de(TURNOS), atual=atual.get("turno"))
    mostrar_tabela(listar_laboratorios())
    laboratorio_id = ler("ID do laboratório", int, atual=atual.get("laboratorio_id"))
    return nome, cpf, admissao, turno, laboratorio_id


def inserir_farmaceutico():
    dados = ler_dados_farmaceutico()
    mostrar_resultado(dao.inserir_farmaceutico(*dados), "Farmacêutico cadastrado.")


def atualizar_farmaceutico():
    id_farmaceutico = ler("ID do farmacêutico", int)
    atual = dao.obter_farmaceutico(id_farmaceutico)
    if atual is None:
        print("Farmacêutico não encontrado.")
        return
    print("(Enter mantém o valor atual)")
    dados = ler_dados_farmaceutico(atual)
    mostrar_resultado(dao.atualizar_farmaceutico(id_farmaceutico, *dados), "Farmacêutico atualizado.")


def alterar_turno_em_massa():
    turno = ler(f"Novo {TEXTO_TURNOS.lower()}", opcao_de(TURNOS))
    laboratorio_id = ler("ID do laboratório (Enter = todos os farmacêuticos)", int, opcional=True)
    quantidade = dao.alterar_turno_em_massa(turno, laboratorio_id)
    if quantidade >= 0:
        print(f"{quantidade} farmacêutico(s) com o turno alterado.")


def menu_farmaceuticos():
    rodar_menu("Farmacêuticos", {
        "1": ("Listar todos", lambda: mostrar_tabela(dao.listar_farmaceuticos())),
        "2": ("Buscar por nome, turno ou laboratório", buscar_farmaceuticos),
        "3": ("Cadastrar", inserir_farmaceutico),
        "4": ("Atualizar", atualizar_farmaceutico),
        "5": ("Alterar o turno (todos ou de um laboratório)", alterar_turno_em_massa),
        "6": ("Remover por ID", lambda: remover_registro(
            dao.obter_farmaceutico, dao.remover_farmaceutico, "nome",
            aviso=" O registro CRF dele também será removido.")),
    })


def buscar_registros():
    numero = ler("Número do CRF contém (Enter = qualquer)", opcional=True) or ""
    estado = ler("UF (Enter = qualquer)", uf, opcional=True) or ""
    vence_ate = ler("Vence até (AAAA-MM-DD, Enter = qualquer data)", data, opcional=True)
    mostrar_tabela(dao.buscar_registros(numero, estado, vence_ate))


def ler_dados_registro(atual=None):
    atual = atual or {}
    numero = ler("Número do CRF", atual=atual.get("numero_crf"))
    estado = ler("UF", uf, atual=atual.get("uf"))
    validade = ler("Data de validade (AAAA-MM-DD)", data, atual=atual.get("data_validade"))
    return numero, estado, validade


def inserir_registro():
    mostrar_tabela(dao.listar_farmaceuticos())
    farmaceutico_id = ler("ID do farmacêutico", int)
    dados = ler_dados_registro()
    mostrar_resultado(dao.inserir_registro(farmaceutico_id, *dados), "Registro CRF cadastrado.")


def atualizar_registro():
    farmaceutico_id = ler("ID do farmacêutico", int)
    atual = dao.obter_registro(farmaceutico_id)
    if atual is None:
        print("Registro CRF não encontrado.")
        return
    print("(Enter mantém o valor atual)")
    dados = ler_dados_registro(atual)
    mostrar_resultado(dao.atualizar_registro(farmaceutico_id, *dados), "Registro CRF atualizado.")


def prorrogar_validades():
    meses = ler("Prorrogar por quantos meses", int)
    estado = ler("UF (Enter = todos os registros)", uf, opcional=True)
    quantidade = dao.prorrogar_validades(meses, estado)
    if quantidade >= 0:
        print(f"{quantidade} registro(s) prorrogado(s).")


def menu_registros():
    rodar_menu("Registros CRF", {
        "1": ("Listar todos", lambda: mostrar_tabela(dao.listar_registros())),
        "2": ("Buscar por número, UF ou validade", buscar_registros),
        "3": ("Cadastrar", inserir_registro),
        "4": ("Atualizar", atualizar_registro),
        "5": ("Prorrogar validades (todos ou de uma UF)", prorrogar_validades),
        "6": ("Remover pelo ID do farmacêutico", lambda: remover_registro(
            dao.obter_registro, dao.remover_registro_crf, "numero_crf", rotulo="ID do farmacêutico")),
        "7": ("Farmacêuticos com seus registros (JOIN 1:1)",
              lambda: mostrar_tabela(dao.listar_farmaceuticos_com_crf())),
    })


def buscar_clientes():
    nome = ler("Nome contém (Enter = qualquer)", opcional=True) or ""
    cpf = ler("CPF contém (Enter = qualquer)", opcional=True) or ""
    mostrar_tabela(dao.buscar_clientes(nome, cpf))


def ler_dados_cliente(atual=None):
    atual = atual or {}
    nome = ler("Nome", atual=atual.get("nome"))
    cpf = ler("CPF (11 dígitos)", atual=atual.get("cpf"))
    telefone = ler("Telefone (Enter = sem telefone)", atual=atual.get("telefone"), opcional=True)
    nascimento = ler("Data de nascimento (AAAA-MM-DD, Enter = sem data)", data,
                     atual=atual.get("data_nascimento"), opcional=True)
    return nome, cpf, telefone, nascimento


def inserir_cliente():
    dados = ler_dados_cliente()
    mostrar_resultado(dao.inserir_cliente(*dados), "Cliente cadastrado.")


def atualizar_cliente():
    id_cliente = ler("ID do cliente", int)
    atual = dao.obter_cliente(id_cliente)
    if atual is None:
        print("Cliente não encontrado.")
        return
    print("(Enter mantém o valor atual)")
    dados = ler_dados_cliente(atual)
    mostrar_resultado(dao.atualizar_cliente(id_cliente, *dados), "Cliente atualizado.")


def compras_por_cliente():
    nome = ler("Nome do cliente contém (Enter = todos)", opcional=True) or ""
    mostrar_tabela(dao.listar_compras_por_cliente(nome))


def vendas_de_um_cliente():
    nome = ler("Nome do cliente contém (Enter = todos)", opcional=True) or ""
    mostrar_tabela(dao.listar_vendas_completas(nome))


def menu_clientes():
    rodar_menu("Clientes", {
        "1": ("Listar todos", lambda: mostrar_tabela(dao.listar_clientes())),
        "2": ("Buscar por nome ou CPF", buscar_clientes),
        "3": ("Cadastrar", inserir_cliente),
        "4": ("Atualizar", atualizar_cliente),
        "5": ("Remover por ID", lambda: remover_registro(dao.obter_cliente, dao.remover_cliente, "nome")),
        "6": ("Compras e total gasto por cliente (JOIN 1:N)", compras_por_cliente),
        "7": ("Vendas completas de um cliente", vendas_de_um_cliente),
    })


def menu_pessoas():
    rodar_menu("Pessoas", {
        "1": ("Farmacêuticos", menu_farmaceuticos),
        "2": ("Registros CRF", menu_registros),
        "3": ("Clientes", menu_clientes),
    })


if __name__ == "__main__":
    menu_pessoas()
