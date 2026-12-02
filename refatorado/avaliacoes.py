from dados import avaliacoes
from utils import ler_inteiro

NOTA_MINIMA = 1
NOTA_MAXIMA = 5


def gerar_id_avaliacao():
    return max((a["id"] for a in avaliacoes), default=0) + 1


def registrar_avaliacao(cliente_nome, casa_nome):
    print("\n--- AVALIAÇÃO DE ATENDIMENTO ---")
    deseja = input("Deseja avaliar o atendimento da Casa da Sogra Locações? (S/N): ").strip().upper()
    if deseja != "S":
        print("Obrigado! Voltando ao menu...")
        return

    nota = ler_inteiro(
        f"Dê uma nota de {NOTA_MINIMA} a {NOTA_MAXIMA} para o atendimento ({NOTA_MINIMA} = Péssimo | {NOTA_MAXIMA} = Excelente): ",
        f"[ERRO] Entrada inválida! Digite um número de {NOTA_MINIMA} a {NOTA_MAXIMA}. Avaliação cancelada.",
    )
    if nota is None:
        return
    if not NOTA_MINIMA <= nota <= NOTA_MAXIMA:
        print(f"[ERRO] A nota deve ser entre {NOTA_MINIMA} e {NOTA_MAXIMA}. Avaliação cancelada.")
        return

    comentario = input("Deixe um comentário ou sugestão (opcional - pressione ENTER para pular): ").strip()

    nova_avaliacao = {
        "id": gerar_id_avaliacao(),
        "cliente_nome": cliente_nome,
        "casa_nome": casa_nome,
        "nota": nota,
        "comentario": comentario or "Sem comentários",
    }
    avaliacoes.append(nova_avaliacao)
    print(f"[SUCESSO] Obrigado pela sua avaliação ({nota}/{NOTA_MAXIMA})! Seu feedback ajuda a melhorar nosso atendimento.")


def exibir_relatorio_avaliacoes():
    print("\n--- Avaliações de Atendimento ---")
    if not avaliacoes:
        print("Nenhuma avaliação registrada ainda.")
        return

    media = sum(a["nota"] for a in avaliacoes) / len(avaliacoes)
    print(f"Total de Avaliações : {len(avaliacoes)}")
    print(f"Média de Satisfação : {media:.2f} / {NOTA_MAXIMA:.2f}")
    for a in avaliacoes:
        print(f"#{a['id']} | {a['cliente_nome']} (Casa: '{a['casa_nome']}') | Nota: {a['nota']}/{NOTA_MAXIMA} | Comentário: {a['comentario']}")