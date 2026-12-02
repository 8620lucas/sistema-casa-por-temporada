from clientes import menu_clientes
from casas import menu_casas
from locacoes import menu_locacoes, exibir_relatorios
from utils import executar_menu

SEPARADOR = "=" * 40


def exibir_cabecalho():
    print(f"\n{SEPARADOR}")
    print("           Casa da Sogra Locações     ")
    print("porque ninguém aguenta ficar muito tempo com a sogra")
    print(SEPARADOR)
    print("MENU PRINCIPAL")


def menu_principal():
    executar_menu(
        "MENU PRINCIPAL",
        {
            "1": ("Gerenciar Clientes", menu_clientes),
            "2": ("Gerenciar Casas", menu_casas),
            "3": ("Locações (Alugar / Encerrar)", menu_locacoes),
            "4": ("Relatórios", exibir_relatorios),
        },
        rotulo_saida="Sair do Sistema",
        cabecalho=exibir_cabecalho,
        rodape=SEPARADOR,
        prompt="Digite a opção desejada: ",
    )
    print("\nEncerrando o sistema. Obrigado por utilizar a Casa da Sogra Locações!")


if __name__ == "__main__":
    menu_principal()
