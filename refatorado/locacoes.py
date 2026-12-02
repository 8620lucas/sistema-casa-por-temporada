from dados import locacoes, casas, clientes
from clientes import selecionar_cliente
from casas import listar_casas, buscar_casa_por_id
from utils import ler_inteiro, executar_menu
from avaliacoes import registrar_avaliacao, exibir_relatorio_avaliacoes

# --- Regras de negócio (constantes) ---
LIMITE_LOCACOES_ATIVAS = 3   # máximo de casas alugadas simultaneamente por cliente
PRAZO_MIN_DIAS = 1
PRAZO_MAX_DIAS = 30
DESCONTO_COMBO = 0.15        # desconto se o cliente já tiver outra locação ativa
MULTA_FIXA_POR_DIA = 50.00   # somada à diária, por dia de atraso na saída (checkout)



def gerar_id_locacao():
    return max((l["id"] for l in locacoes), default=0) + 1


def locacoes_ativas(cliente_id=None):
    """Retorna locações ativas, opcionalmente filtradas por cliente."""
    return [
        l for l in locacoes
        if l["ativa"] and (cliente_id is None or l["cliente_id"] == cliente_id)
    ]



def calcular_valor_locacao(dias, valor_diaria, possui_locacao_ativa):
    """Retorna (desconto, total) de uma locação."""
    subtotal = dias * valor_diaria
    desconto = subtotal * DESCONTO_COMBO if possui_locacao_ativa else 0.0
    return desconto, subtotal - desconto


def calcular_multa(dias_atraso, valor_diaria):
    return dias_atraso * (valor_diaria + MULTA_FIXA_POR_DIA)



def selecionar_casa_disponivel():
    listar_casas(apenas_disponiveis=True)
    id_casa = ler_inteiro("\nDigite o ID da Casa desejada: ")
    if id_casa is None:
        return None

    casa = buscar_casa_por_id(id_casa)
    if not casa or casa["unidades_disponiveis"] <= 0:
        print("[ERRO] Casa inexistente ou sem unidades disponíveis no momento.")
        return None
    return casa


def ler_quantidade_hospedes(casa):
    """Lê a quantidade de hóspedes e valida contra a capacidade da casa."""
    quantidade = ler_inteiro("Quantidade de hóspedes: ", "[ERRO] Informe um número válido de hóspedes.")
    if quantidade is None:
        return None
    if quantidade < 1:
        print("[ERRO] É necessário informar pelo menos 1 hóspede.")
        return None
    if quantidade > casa["capacidade_maxima"]:
        print(
            f"[BLOQUEADO] A casa '{casa['nome']}' comporta no máximo "
            f"{casa['capacidade_maxima']} hóspede(s), mas foram informados {quantidade}."
        )
        return None
    return quantidade


def ler_dias_locacao():
    dias = ler_inteiro(
        f"Quantidade de diárias ({PRAZO_MIN_DIAS} a {PRAZO_MAX_DIAS}): ",
        "[ERRO] Informe um número válido de diárias.",
    )
    if dias is None:
        return None
    if not PRAZO_MIN_DIAS <= dias <= PRAZO_MAX_DIAS:
        print(f"[ERRO] O prazo de locação deve ser entre {PRAZO_MIN_DIAS} e {PRAZO_MAX_DIAS} diárias.")
        return None
    return dias



def registrar_locacao(cliente, casa, quantidade_hospedes, dias, total):
    casa["unidades_disponiveis"] -= 1
    locacao = {
        "id": gerar_id_locacao(),
        "cliente_id": cliente["id"],
        "cliente_nome": cliente["nome"],
        "casa_id": casa["id"],
        "casa_nome": casa["nome"],
        "quantidade_hospedes": quantidade_hospedes,
        "dias": dias,
        "valor_total": total,
        "ativa": True,
    }
    locacoes.append(locacao)
    return locacao


def alugar_casa():
    print("\n--- REGISTRAR NOVA LOCAÇÃO ---")
    if not clientes or not casas:
        print("[ERRO] É necessário ter clientes e casas cadastrados.")
        return

    cliente = selecionar_cliente("\nDigite o ID do Cliente: ")
    if not cliente:
        return

    ativas_cliente = locacoes_ativas(cliente["id"])
    if len(ativas_cliente) >= LIMITE_LOCACOES_ATIVAS:
        print(f"[ERRO] Limite atingido! Este cliente já possui {LIMITE_LOCACOES_ATIVAS} casas alugadas simultaneamente.")
        return

    casa = selecionar_casa_disponivel()
    if not casa:
        return

    quantidade_hospedes = ler_quantidade_hospedes(casa)
    if quantidade_hospedes is None:
        return

    dias = ler_dias_locacao()
    if dias is None:
        return

    desconto, total = calcular_valor_locacao(dias, casa["valor_diaria"], bool(ativas_cliente))
    locacao = registrar_locacao(cliente, casa, quantidade_hospedes, dias, total)

    print("\n[SUCESSO] Locação registrada!")
    print(f"Contrato #{locacao['id']} | Cliente: {cliente['nome']} | Casa: {casa['nome']} ({dias} diária(s))")
    if desconto > 0:
        print(f"Desconto Combo ({DESCONTO_COMBO:.0%} por múltiplas locações): -R$ {desconto:.2f}")
    print(f"Valor Total: R$ {total:.2f}")

    registrar_avaliacao(cliente["nome"], casa["nome"])


def ler_dias_atraso():
    """Lê dias de atraso no checkout. Entrada inválida conta como 0 (no prazo)."""
    try:
        return max(0, int(input("Houve dias de atraso na saída (checkout)? (0 se no prazo): ")))
    except ValueError:
        return 0


def devolver_casa():
    print("\n--- ENCERRAMENTO DE LOCAÇÃO (CHECKOUT) ---")
    ativas = locacoes_ativas()
    if not ativas:
        print("Não há locações ativas no momento.")
        return

    for l in ativas:
        print(f"Contrato ID: {l['id']} | Cliente: {l['cliente_nome']} | Casa: {l['casa_nome']} | Prazo: {l['dias']} diária(s)")

    id_loc = ler_inteiro("\nDigite o ID do Contrato para encerrar: ", "[ERRO] ID inválido.")
    if id_loc is None:
        return

    locacao = next((l for l in ativas if l["id"] == id_loc), None)
    if not locacao:
        print("[ERRO] Contrato ativo não encontrado.")
        return

    casa = buscar_casa_por_id(locacao["casa_id"])
    dias_atraso = ler_dias_atraso()

    if dias_atraso > 0 and casa:
        multa = calcular_multa(dias_atraso, casa["valor_diaria"])
        locacao["valor_total"] += multa
        print(f"[AVISO] Multa por atraso ({dias_atraso} dia(s)): R$ {multa:.2f}")

    locacao["ativa"] = False
    if casa:
        casa["unidades_disponiveis"] += 1

    print(f"[SUCESSO] Casa liberada para nova locação! Valor final acertado: R$ {locacao['valor_total']:.2f}")


def exibir_relatorios():
    print("\n=== RELATÓRIOS GERENCIAIS ===")
    print(f"Clientes Cadastrados          : {len(clientes)}")
    print(f"Casas no Catálogo             : {len(casas)}")
    print(f"Unidades Disponíveis          : {sum(c['unidades_disponiveis'] for c in casas)}")
    print(f"Casas Atualmente Alugadas     : {len(locacoes_ativas())}")
    print(f"Total de Locações Realizadas  : {len(locacoes)}")
    print(f"Faturamento Total Acumulado   : R$ {sum(l['valor_total'] for l in locacoes):.2f}")

    print("\n--- Histórico de Locações ---")
    if not locacoes:
        print("Nenhuma locação registrada ainda.")
    else:
        for l in locacoes:
            status = "ALUGADA" if l["ativa"] else "ENCERRADA"
            print(f"#{l['id']} | {l['cliente_nome']} -> '{l['casa_nome']}' | R$ {l['valor_total']:.2f} | [{status}]")

    exibir_relatorio_avaliacoes()


def menu_locacoes():
    executar_menu("GERENCIAR LOCAÇÕES", {
        "1": ("Alugar Casa", alugar_casa),
        "2": ("Encerrar Locação (Checkout)", devolver_casa),
    })