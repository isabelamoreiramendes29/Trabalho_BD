from dao_catalogo import listar_composicao
from dao_pessoas import listar_compras_por_cliente, listar_farmaceuticos_com_crf
from menu_catalogo import menu_catalogo
from menu_pessoas import menu_pessoas
from utils import mostrar_tabela, rodar_menu

from menu_vendas import menu_vendas


def menu_consultas():
    rodar_menu("Consultas com JOIN", {
        "1": ("1:1 - Farmacêuticos e seus registros CRF",
              lambda: mostrar_tabela(listar_farmaceuticos_com_crf())),
        "2": ("1:N - Compras e total gasto por cliente",
              lambda: mostrar_tabela(listar_compras_por_cliente())),
        "3": ("N:M - Medicamentos e seus princípios ativos",
              lambda: mostrar_tabela(listar_composicao())),
    })


def main():
    rodar_menu("Farmácia - Menu principal", {
        "1": ("Catálogo (laboratórios, princípios ativos, medicamentos e lotes)", menu_catalogo),
        "2": ("Pessoas (farmacêuticos, registros CRF e clientes)", menu_pessoas),
        "3": ("Vendas", menu_vendas),
        "4": ("Consultas com JOIN (1:1, 1:N e N:M)", menu_consultas),
    }, texto_sair="Sair")
    print("Até logo!")


if __name__ == "__main__":
    main()
