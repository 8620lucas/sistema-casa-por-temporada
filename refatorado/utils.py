"""Funções utilitárias compartilhadas por todos os módulos."""

ERRO_ID_PADRAO = "[ERRO] Digite um ID numérico válido."


def ler_inteiro(prompt, mensagem_erro=ERRO_ID_PADRAO):
    """Lê um inteiro do usuário. Retorna None (e avisa) se a entrada for inválida."""
    try:
        return int(input(prompt))
    except ValueError:
        print(mensagem_erro)
        return None


def converter_decimal(texto):
    """Converte texto em float aceitando vírgula como separador decimal."""
    return float(texto.strip().replace(",", "."))


def executar_menu(titulo, opcoes, rotulo_saida="Voltar ao Menu Principal",
                  cabecalho=None, rodape=None, prompt="Escolha uma opção: "):
    """Exibe um menu em loop até o usuário escolher 0.

    `opcoes` é um dict {"1": ("Rótulo", funcao_sem_argumentos), ...}.
    `cabecalho` (opcional) é uma função que substitui o título padrão.
    """
    while True:
        if cabecalho:
            cabecalho()
        else:
            print(f"\n=== {titulo} ===")
        for chave, (rotulo, _) in opcoes.items():
            print(f"{chave} - {rotulo}")
        print(f"0 - {rotulo_saida}")
        if rodape:
            print(rodape)

        opcao = input(prompt).strip()
        if opcao == "0":
            return
        if opcao in opcoes:
            opcoes[opcao][1]()
        else:
            print("[ERRO] Opção inválida!")
