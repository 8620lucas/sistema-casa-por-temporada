from dados import casas, locacoes
from utils import ler_inteiro, converter_decimal, executar_menu

CAPACIDADE_MINIMA = 1
UNIDADES_MINIMAS = 1
LOCALIZACAO_PADRAO = "A definir"


def gerar_id_casa():
    return max((c["id"] for c in casas), default=0) + 1


def buscar_casa_por_id(id_casa):
    return next((c for c in casas if c["id"] == id_casa), None)


def nome_ja_cadastrado(nome, ignorar=None):
    """Verifica nome duplicado (sem diferenciar maiúsculas), ignorando a própria casa na edição."""
    return any(c["nome"].lower() == nome.lower() for c in casas if c is not ignorar)


def casa_esta_alugada(id_casa):
    return any(l["casa_id"] == id_casa and l["ativa"] for l in locacoes)


def listar_casas(apenas_disponiveis=False):
    titulo = "CASAS DISPONÍVEIS PARA LOCAÇÃO" if apenas_disponiveis else "CATÁLOGO COMPLETO DE CASAS"
    print(f"\n--- {titulo} ---")

    exibidas = [c for c in casas if not apenas_disponiveis or c["unidades_disponiveis"] > 0]
    if not exibidas:
        print("Nenhuma casa encontrada.")
        return

    for c in exibidas:
        print(
            f"ID: {c['id']} | {c['nome']} [{c['localizacao']}] | "
            f"Capacidade: até {c['capacidade_maxima']} hóspede(s) | "
            f"Diária: R$ {c['valor_diaria']:.2f} | Disponíveis: {c['unidades_disponiveis']}"
        )


def selecionar_casa(acao):
    """Lista o catálogo e pede o ID da casa a ser alterada/excluída."""
    listar_casas()
    if not casas:
        return None

    id_busca = ler_inteiro(f"\nDigite o ID da casa que deseja {acao}: ")
    if id_busca is None:
        return None

    casa = buscar_casa_por_id(id_busca)
    if not casa:
        print("[ERRO] Casa não encontrada.")
    return casa


def ler_dados_numericos():
    """Lê e valida capacidade, diária e unidades. Retorna uma tupla ou None."""
    try:
        capacidade_maxima = int(input("Capacidade máxima de hóspedes: "))
        if capacidade_maxima < CAPACIDADE_MINIMA:
            print(f"[ERRO] A capacidade máxima deve ser de pelo menos {CAPACIDADE_MINIMA} hóspede(s).")
            return None

        valor_diaria = converter_decimal(input("Valor da diária (R$): "))
        if valor_diaria <= 0:
            print("[ERRO] O valor da diária deve ser maior que zero.")
            return None

        unidades = int(input("Quantidade de unidades disponíveis para locação: "))
        if unidades < UNIDADES_MINIMAS:
            print(f"[ERRO] É necessário cadastrar pelo menos {UNIDADES_MINIMAS} unidade.")
            return None
    except ValueError:
        print("[ERRO] Capacidade, diária e unidades devem ser números válidos.")
        return None

    return capacidade_maxima, valor_diaria, unidades


def cadastrar_casa():
    print("\n--- CADASTRAR NOVA CASA ---")
    nome = input("Nome da casa/imóvel: ").strip()
    if not nome:
        print("[ERRO] O nome não pode ficar em branco.")
        return

    if nome_ja_cadastrado(nome):
        print("[ERRO] Esta casa já está cadastrada no catálogo.")
        return

    localizacao = input("Localização (ex: Praia do Forte - BA, Monte Verde - MG): ").strip() or LOCALIZACAO_PADRAO

    dados = ler_dados_numericos()
    if dados is None:
        return
    capacidade_maxima, valor_diaria, unidades = dados

    nova_casa = {
        "id": gerar_id_casa(),
        "nome": nome,
        "localizacao": localizacao,
        "capacidade_maxima": capacidade_maxima,
        "valor_diaria": valor_diaria,
        "unidades_disponiveis": unidades,
    }
    casas.append(nova_casa)
    print(f"[SUCESSO] Casa '{nome}' cadastrada com ID {nova_casa['id']}!")


def atualizar_diaria(casa, texto):
    try:
        valor = converter_decimal(texto)
    except ValueError:
        print("[AVISO] Diária inválida, mantido valor anterior.")
        return
    if valor > 0:
        casa["valor_diaria"] = valor


def atualizar_unidades(casa, texto):
    try:
        qtd = int(texto)
    except ValueError:
        print("[AVISO] Quantidade inválida, mantido valor anterior.")
        return
    if qtd >= 0:
        casa["unidades_disponiveis"] = qtd


def alterar_casa():
    casa = selecionar_casa("alterar")
    if not casa:
        return

    print(f"Editando: {casa['nome']} (ENTER para manter o valor atual)")
    novo_nome = input(f"Novo nome [{casa['nome']}]: ").strip()
    nova_diaria = input(f"Nova diária R$ [{casa['valor_diaria']:.2f}]: ").strip()
    novas_unidades = input(f"Nova qtd de unidades [{casa['unidades_disponiveis']}]: ").strip()

    if novo_nome and nome_ja_cadastrado(novo_nome, ignorar=casa):
        print("[ERRO] Já existe outra casa com este nome. Nenhuma alteração foi feita.")
        return

    if novo_nome:
        casa["nome"] = novo_nome
    if nova_diaria:
        atualizar_diaria(casa, nova_diaria)
    if novas_unidades:
        atualizar_unidades(casa, novas_unidades)

    print("[SUCESSO] Dados da casa atualizados!")


def excluir_casa():
    casa = selecionar_casa("excluir")
    if not casa:
        return

    # Regra de negócio: impedir exclusão se houver unidade alugada no momento
    if casa_esta_alugada(casa["id"]):
        print("[ERRO] Não é possível excluir esta casa pois há unidades alugadas no momento.")
        return

    casas.remove(casa)
    print(f"[SUCESSO] Casa '{casa['nome']}' removida do catálogo.")


def menu_casas():
    executar_menu("GERENCIAR CASAS", {
        "1": ("Cadastrar Casa", cadastrar_casa),
        "2": ("Consultar Catálogo", listar_casas),
        "3": ("Alterar Casa", alterar_casa),
        "4": ("Excluir Casa", excluir_casa),
    })
