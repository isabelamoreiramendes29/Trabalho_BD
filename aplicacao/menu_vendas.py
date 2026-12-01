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
    return dia, horario, pagamento, cliente_id, farmaceutico_id


def inserir_venda():
    mostrar_resultado(dao.inserir_venda(*ler_dados_venda()), "Venda cadastrada. Adicione os itens no menu de itens.")


def atualizar_venda():
    id_venda = ler("ID da venda", inteiro_positivo)
    atual = dao.obter_venda(id_venda)
    if atual is None:
        print("Venda não encontrada.")
        return
    print("(Enter mantém o valor atual)")
    mostrar_resultado(dao.atualizar_venda(id_venda, *ler_dados_venda(atual)), "Venda atualizada.")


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