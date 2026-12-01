from datetime import date
from decimal import Decimal


def formatar(valor):
    if valor is None:
        return "-"
    if isinstance(valor, bool):
        return "sim" if valor else "não"
    if isinstance(valor, Decimal):
        return f"{valor:.2f}"
    if isinstance(valor, date):
        return valor.isoformat()
    return str(valor)


def mostrar_tabela(linhas):
    if not linhas:
        print("Nenhum registro encontrado.")
        return
    colunas = list(linhas[0].keys())
    textos = [[formatar(linha[coluna]) for coluna in colunas] for linha in linhas]
    larguras = [max(len(coluna), *(len(texto[i]) for texto in textos)) for i, coluna in enumerate(colunas)]
    print(" | ".join(coluna.ljust(larguras[i]) for i, coluna in enumerate(colunas)))
    print("-+-".join("-" * largura for largura in larguras))
    for texto in textos:
        print(" | ".join(valor.ljust(larguras[i]) for i, valor in enumerate(texto)))
    print(f"({len(linhas)} registro(s))")


def numero(texto):
    return float(texto.replace(",", "."))


def data(texto):
    return date.fromisoformat(texto)


def sim_nao(texto):
    texto = texto.lower()
    if texto in ("s", "sim"):
        return True
    if texto in ("n", "nao", "não"):
        return False
    raise ValueError


def opcao_de(opcoes):
    def converter(texto):
        if texto.isdigit() and 1 <= int(texto) <= len(opcoes):
            return opcoes[int(texto) - 1]
        raise ValueError
    return converter


def ler(mensagem, converter=str, atual=None, opcional=False):
    sufixo = f" [{formatar(atual)}]" if atual is not None else ""
    while True:
        texto = input(f"{mensagem}{sufixo}: ").strip()
        if not texto:
            if atual is not None:
                return atual
            if opcional:
                return None
            print("  Campo obrigatório.")
            continue
        try:
            return converter(texto)
        except ValueError:
            print("  Valor inválido, tente de novo.")


def confirmar(mensagem):
    return input(f"{mensagem} (s/n): ").strip().lower() in ("s", "sim")


def mostrar_resultado(sucesso, mensagem):
    print(mensagem if sucesso else "Nenhuma alteração feita.")


def remover_registro(obter, remover, campo, rotulo="ID", aviso=""):
    id_registro = ler(rotulo, int)
    registro = obter(id_registro)
    if registro is None:
        print("Registro não encontrado.")
        return
    if confirmar(f"Remover '{registro[campo]}'?{aviso}") and remover(id_registro):
        print("Registro removido.")


def rodar_menu(titulo, opcoes, texto_sair="Voltar"):
    while True:
        print(f"\n===== {titulo} =====")
        for chave, (texto, _) in opcoes.items():
            print(f" {chave} - {texto}")
        print(f" 0 - {texto_sair}")
        escolha = input("Escolha uma opção: ").strip()
        if escolha == "0":
            return
        if escolha in opcoes:
            opcoes[escolha][1]()
        else:
            print("Opção inválida.")
