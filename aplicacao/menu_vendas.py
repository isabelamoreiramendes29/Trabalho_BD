from datetime import time
from decimal import Decimal, InvalidOperation

import dao_vendas as dao
from dao_catalogo import buscar_medicamentos
from dao_pessoas import listar_clientes, listar_farmaceuticos
from utils import (confirmar, data, ler, mostrar_resultado, mostrar_tabela,
                   opcao_de, rodar_menu)

PAGAMENTOS = ["DINHEIRO", "PIX", "CARTAO"]
TEXTO_PAGAMENTOS = "Pagamento (1 - Dinheiro, 2 - PIX, 3 - Cartão)"


def hora(texto):
    # MySQL devolve TIME como timedelta; para entrada usamos HH:MM:SS.
    valor = time.fromisoformat(texto)
    if valor.tzinfo is not None or valor.microsecond:
        raise ValueError
    return valor.strftime("%H:%M:%S")


def inteiro_positivo(texto):
    valor = int(texto)
    if valor <= 0:
        raise ValueError
    return valor


def preco_valido(texto):
    try:
        valor = Decimal(texto.replace(",", "."))
        if (not valor.is_finite() or valor < 0 or valor > Decimal("99999999.99")
                or valor != valor.quantize(Decimal("0.01"))):
            raise ValueError
        return valor
    except InvalidOperation:
        raise ValueError from None


def buscar_vendas():
    id_venda = ler("ID da venda (Enter = qualquer)", inteiro_positivo, opcional=True)
    cliente = ler("Nome do cliente contém (Enter = qualquer)", opcional=True) or ""
    pagamento = ler(TEXTO_PAGAMENTOS + " (Enter = qualquer)", opcao_de(PAGAMENTOS), opcional=True) or ""
    dia = ler("Data (AAAA-MM-DD, Enter = qualquer)", data, opcional=True)
    mostrar_tabela(dao.buscar_vendas(cliente, pagamento, dia, id_venda))


def ler_dados_venda(atual=None):
    atual = atual or {}
    dia = ler("Data da venda (AAAA-MM-DD)", data, atual=atual.get("data_venda"))
    hora_atual = atual.get("hora_venda")
    horario = ler("Hora da venda (HH:MM ou HH:MM:SS)", hora,
                  atual=str(hora_atual) if hora_atual is not None else None)
    pagamento = ler(TEXTO_PAGAMENTOS, opcao_de(PAGAMENTOS), atual=atual.get("forma_pagamento"))
    mostrar_tabela(listar_clientes())
    cliente_id = ler("ID do cliente", inteiro_positivo, atual=atual.get("cliente_id"))
    mostrar_tabela(listar_farmaceuticos())
    farmaceutico_id = ler("ID do farmacêutico", inteiro_positivo, atual=atual.get("farmaceutico_id"))
    valor_total = ler("Valor total da venda (R$)", preco_valido,
                      atual=atual.get("valor_total", Decimal("0.00")))
    return dia, horario, pagamento, cliente_id, farmaceutico_id, valor_total


def inserir_venda():
    mostrar_resultado(dao.inserir_venda(*ler_dados_venda()), "Venda cadastrada. O total será recalculado ao adicionar os itens.")


def atualizar_venda():
    mostrar_tabela(dao.listar_vendas())
    id_venda = ler("ID da venda", inteiro_positivo)
    atual = dao.obter_venda(id_venda)
    if atual is None:
        print("Venda não encontrada.")
        return
    print("(Enter mantém o valor atual)")
    print("Se houver itens, o total deve ser igual à soma deles.")
    dados = ler_dados_venda(atual)
    mostrar_resultado(dao.atualizar_venda(id_venda, *dados),
                      f"Venda {id_venda} atualizada.")


def remover_venda():
    id_venda = ler("ID da venda", inteiro_positivo)
    if dao.obter_venda(id_venda) is None:
        print("Venda não encontrada.")
        return
    if confirmar(f"Remover a venda {id_venda} e todos os seus itens?"):
        mostrar_resultado(dao.remover_venda(id_venda), "Venda e itens removidos.")


def buscar_itens():
    venda_id = ler("ID da venda (Enter = qualquer)", inteiro_positivo, opcional=True)
    medicamento_id = ler("ID do medicamento (Enter = qualquer)", inteiro_positivo, opcional=True)
    medicamento = ler("Nome do medicamento contém (Enter = qualquer)", opcional=True) or ""
    mostrar_tabela(dao.buscar_itens(venda_id, medicamento, medicamento_id))


def inserir_item():
    mostrar_tabela(dao.listar_vendas())
    venda_id = ler("ID da venda", inteiro_positivo)
    if dao.obter_venda(venda_id) is None:
        print("Venda não encontrada.")
        return
    mostrar_tabela(buscar_medicamentos())
    medicamento_id = ler("ID do medicamento", inteiro_positivo)
    quantidade = ler("Quantidade", inteiro_positivo)
    mostrar_resultado(dao.inserir_item(venda_id, medicamento_id, quantidade), "Item cadastrado.")


def ler_chave_item():
    venda_id = ler("ID da venda", inteiro_positivo)
    medicamento_id = ler("ID do medicamento", inteiro_positivo)
    return venda_id, medicamento_id


def atualizar_item():
    venda_id, medicamento_id = ler_chave_item()
    atual = dao.obter_item(venda_id, medicamento_id)
    if atual is None:
        print("Item não encontrado.")
        return
    print("(Enter mantém o valor atual)")
    quantidade = ler("Quantidade", inteiro_positivo, atual=atual["quantidade"])
    preco = ler("Preço unitário", preco_valido, atual=atual["preco_unitario"])
    mostrar_resultado(dao.atualizar_item(venda_id, medicamento_id, quantidade, preco), "Item atualizado.")


def remover_item():
    venda_id, medicamento_id = ler_chave_item()
    if dao.obter_item(venda_id, medicamento_id) is None:
        print("Item não encontrado.")
        return
    if confirmar("Remover este item da venda?"):
        mostrar_resultado(dao.remover_item(venda_id, medicamento_id), "Item removido.")


def menu_itens():
    rodar_menu("Itens de venda", {
        "1": ("Listar todos", lambda: mostrar_tabela(dao.listar_itens())),
        "2": ("Buscar por venda ou medicamento", buscar_itens),
        "3": ("Cadastrar", inserir_item),
        "4": ("Atualizar", atualizar_item),
        "5": ("Remover por IDs", remover_item),
    })


def menu_registros_venda():
    rodar_menu("Cadastro de vendas", {
        "1": ("Listar todos", lambda: mostrar_tabela(dao.listar_vendas())),
        "2": ("Buscar por ID, cliente, pagamento ou data", buscar_vendas),
        "3": ("Cadastrar", inserir_venda),
        "4": ("Atualizar", atualizar_venda),
        "5": ("Remover por ID", remover_venda),
    })


def menu_vendas():
    rodar_menu("Vendas", {
        "1": ("Cadastro de vendas", menu_registros_venda),
        "2": ("Itens de venda", menu_itens),
    })


if __name__ == "__main__":
    menu_vendas()
