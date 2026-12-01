from dao_catalogo import listar_composicao
from dao_pessoas import listar_compras_por_cliente, listar_farmaceuticos_com_crf
from menu_catalogo import menu_catalogo
from menu_pessoas import menu_pessoas
from utils import mostrar_tabela, rodar_menu

try:
    from menu_vendas import menu_vendas
except ImportError:
    menu_vendas = None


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
    itens = [
        ("Catálogo (laboratórios, princípios ativos, medicamentos e lotes)", menu_catalogo),
        ("Pessoas (farmacêuticos, registros CRF e clientes)", menu_pessoas),
    ]
    if menu_vendas is not None:
        itens.append(("Vendas", menu_vendas))
    itens.append(("Consultas com JOIN (1:1, 1:N e N:M)", menu_consultas))
    opcoes = {str(numero): item for numero, item in enumerate(itens, start=1)}
    rodar_menu("Farmácia - Menu principal", opcoes, texto_sair="Sair")
    print("Até logo!")


if __name__ == "__main__":
    main()
