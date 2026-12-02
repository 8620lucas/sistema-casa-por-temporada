from dados import clientes, locacoes
from utils import ler_inteiro, executar_menu

IDADE_MINIMA = 18
IDADE_MAXIMA = 120
TAMANHO_CPF = 11


def gerar_id_cliente():
    return max((c["id"] for c in clientes), default=0) + 1


def buscar_cliente_por_id(id_cliente):
    return next((c for c in clientes if c["id"] == id_cliente), None)


def cpf_ja_cadastrado(cpf):
    return any(c["cpf"] == cpf for c in clientes)


def cliente_tem_locacao_ativa(id_cliente):
    return any(l["cliente_id"] == id_cliente and l["ativa"] for l in locacoes)


def listar_clientes():
    print("\n--- LISTA DE CLIENTES ---")
    if not clientes:
        print("Nenhum cliente cadastrado.")
        return
    for c in clientes:
        print(
            f"ID: {c['id']} | Nome: {c['nome']} | CPF: {c['cpf']} | "
            f"Idade: {c['idade']} anos | Tel: {c['telefone']}"
        )


def selecionar_cliente(prompt):
    """Lista os clientes e pede o ID. Retorna o cliente ou None (já avisando o erro)."""
    listar_clientes()
    if not clientes:
        return None

    id_busca = ler_inteiro(prompt)
    if id_busca is None:
        return None

    cliente = buscar_cliente_por_id(id_busca)
    if not cliente:
        print("[ERRO] Cliente não encontrado.")
    return cliente


def ler_cpf():
    """Lê e valida o CPF (11 dígitos, único). Retorna None se inválido."""
    cpf = input(f"CPF (apenas {TAMANHO_CPF} números): ").strip()
    if not cpf.isdigit() or len(cpf) != TAMANHO_CPF:
        print(f"[ERRO] CPF inválido! Digite exatamente {TAMANHO_CPF} dígitos numéricos.")
        return None
    if cpf_ja_cadastrado(cpf):
        print("[ERRO] Já existe um cliente cadastrado com este CPF.")
        return None
    return cpf


def ler_idade():
    """Lê e valida a idade (maioridade). Retorna None se inválida."""
    idade = ler_inteiro("Idade do cliente: ", "[ERRO] A idade deve ser um número inteiro.")
    if idade is None:
        return None
    if not IDADE_MINIMA <= idade <= IDADE_MAXIMA:
        print("[ERRO] Idade inválida para cadastro (é necessário ser maior de idade para alugar uma casa).")
        return None
    return idade


def cadastrar_cliente():
    print("\n--- CADASTRAR NOVO CLIENTE ---")
    nome = input("Nome completo: ").strip()
    if not nome:
        print("[ERRO] O nome não pode ficar em branco.")
        return

    cpf = ler_cpf()
    if cpf is None:
        return

    idade = ler_idade()
    if idade is None:
        return

    telefone = input("Telefone com DDD: ").strip()

    novo_cliente = {
        "id": gerar_id_cliente(),
        "nome": nome,
        "cpf": cpf,
        "idade": idade,
        "telefone": telefone,
    }
    clientes.append(novo_cliente)
    print(f"[SUCESSO] Cliente '{nome}' cadastrado com ID {novo_cliente['id']}!")


def alterar_cliente():
    cliente = selecionar_cliente("\nDigite o ID do cliente que deseja alterar: ")
    if not cliente:
        return

    print(f"Editando: {cliente['nome']} (Pressione ENTER para manter o valor atual)")
    novo_nome = input(f"Novo nome [{cliente['nome']}]: ").strip()
    novo_tel = input(f"Novo telefone [{cliente['telefone']}]: ").strip()

    if novo_nome:
        cliente["nome"] = novo_nome
    if novo_tel:
        cliente["telefone"] = novo_tel

    print("[SUCESSO] Dados do cliente atualizados!")


def excluir_cliente():
    cliente = selecionar_cliente("\nDigite o ID do cliente que deseja excluir: ")
    if not cliente:
        return

    # Regra de negócio: impedir exclusão de cliente com locação pendente de encerramento
    if cliente_tem_locacao_ativa(cliente["id"]):
        print("[ERRO] Este cliente possui casas alugadas em aberto e não pode ser excluído.")
        return

    clientes.remove(cliente)
    print(f"[SUCESSO] Cliente '{cliente['nome']}' removido com sucesso.")


def menu_clientes():
    executar_menu("GERENCIAR CLIENTES", {
        "1": ("Cadastrar Cliente", cadastrar_cliente),
        "2": ("Consultar Clientes", listar_clientes),
        "3": ("Alterar Cliente", alterar_cliente),
        "4": ("Excluir Cliente", excluir_cliente),
    })
