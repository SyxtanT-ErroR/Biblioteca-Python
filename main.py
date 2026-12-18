import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("biblioteca.db")


def conectar():
    conexao = sqlite3.connect(DB_PATH)
    conexao.row_factory = sqlite3.Row
    return conexao


def iniciar_banco():
    with conectar() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS livros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL COLLATE NOCASE,
                autor TEXT NOT NULL COLLATE NOCASE,
                ano INTEGER NOT NULL CHECK (ano > 0),
                emprestado INTEGER NOT NULL DEFAULT 0
                    CHECK (emprestado IN (0, 1))
            )
        """)


def pedir_texto(mensagem):
    while True:
        valor = input(mensagem).strip()
        if valor:
            return valor
        print("Esse campo não pode ficar vazio.")


def pedir_ano():
    while True:
        try:
            ano = int(input("Ano de publicação: "))
            if 1 <= ano <= 2100:
                return ano
            print("Digite um ano entre 1 e 2100.")
        except ValueError:
            print("Digite somente números inteiros.")


def cadastrar_livro():
    print("\n=== CADASTRAR LIVRO ===")
    titulo = pedir_texto("Título: ")
    autor = pedir_texto("Autor: ")
    ano = pedir_ano()
    with conectar() as db:
        db.execute(
            "INSERT INTO livros (titulo, autor, ano) VALUES (?, ?, ?)",
            (titulo, autor, ano)
        )
    print("Livro cadastrado com sucesso!")


def listar_livros():
    with conectar() as db:
        livros = db.execute(
            "SELECT * FROM livros ORDER BY titulo COLLATE NOCASE, id"
        ).fetchall()
    if not livros:
        print("\nNenhum livro cadastrado.")
        return
    print("\n=== LIVROS ===")
    for livro in livros:
        status = "Emprestado" if livro["emprestado"] else "Disponível"
        print(
            f'\nID: {livro["id"]} | {livro["titulo"]}\n'
            f'Autor: {livro["autor"]} | Ano: {livro["ano"]}\n'
            f'Status: {status}'
        )
        print("-" * 40)


def buscar_livro():
    termo = pedir_texto("\nBuscar por título ou autor: ")
    with conectar() as db:
        livros = db.execute(
            """SELECT * FROM livros
               WHERE titulo LIKE ? COLLATE NOCASE
                  OR autor LIKE ? COLLATE NOCASE
               ORDER BY titulo COLLATE NOCASE""",
            (f"%{termo}%", f"%{termo}%")
        ).fetchall()
    if not livros:
        print("Nenhum livro encontrado.")
        return
    for livro in livros:
        status = "Emprestado" if livro["emprestado"] else "Disponível"
        print(
            f'ID {livro["id"]}: {livro["titulo"]} - {livro["autor"]} '
            f'({livro["ano"]}) | {status}'
        )


def pedir_id():
    while True:
        try:
            identificador = int(input("ID do livro: "))
            if identificador > 0:
                return identificador
            print("O ID deve ser maior que zero.")
        except ValueError:
            print("Digite um ID numérico válido.")


def alterar_emprestimo(novo_status):
    identificador = pedir_id()
    with conectar() as db:
        livro = db.execute(
            "SELECT * FROM livros WHERE id = ?", (identificador,)
        ).fetchone()
        if livro is None:
            print("Livro não encontrado.")
            return
        if livro["emprestado"] == novo_status:
            print("Esse livro já está nesse status.")
            return
        db.execute(
            "UPDATE livros SET emprestado = ? WHERE id = ?",
            (novo_status, identificador)
        )
    print("Operação realizada com sucesso!")


def emprestar_livro():
    print("\n=== EMPRESTAR ===")
    listar_livros()
    alterar_emprestimo(1)


def devolver_livro():
    print("\n=== DEVOLVER ===")
    listar_livros()
    alterar_emprestimo(0)


def remover_livro():
    print("\n=== REMOVER ===")
    listar_livros()
    identificador = pedir_id()
    with conectar() as db:
        livro = db.execute(
            "SELECT * FROM livros WHERE id = ?", (identificador,)
        ).fetchone()
        if livro is None:
            print("Livro não encontrado.")
            return
        if livro["emprestado"]:
            print("Não é possível remover um livro emprestado.")
            return
        confirmar = input(
            f'Remover "{livro["titulo"]}"? (S/N): '
        ).strip().upper()
        if confirmar != "S":
            print("Remoção cancelada.")
            return
        db.execute("DELETE FROM livros WHERE id = ?", (identificador,))
    print("Livro removido com sucesso!")


def mostrar_estatisticas():
    with conectar() as db:
        total = db.execute("SELECT COUNT(*) FROM livros").fetchone()[0]
        emprestados = db.execute(
            "SELECT COUNT(*) FROM livros WHERE emprestado = 1"
        ).fetchone()[0]
        antigo = db.execute(
            """SELECT titulo, autor, ano FROM livros
               ORDER BY ano, titulo COLLATE NOCASE LIMIT 1"""
        ).fetchone()

    print("\n=== ESTATÍSTICAS ===")
    print(f"Total: {total}")
    print(f"Disponíveis: {total - emprestados}")
    print(f"Emprestados: {emprestados}")
    if antigo:
        print(
            f'Livro mais antigo: {antigo["titulo"]} '
            f'({antigo["ano"]}) - {antigo["autor"]}'
        )
    else:
        print("Ainda não há livros cadastrados.")


def escolhas():
    while True:
        print("\n======== BIBLIOTECA V2 ========")
        print("1 - Cadastrar livro")
        print("2 - Listar livros")
        print("3 - Buscar livro")
        print("4 - Emprestar livro")
        print("5 - Devolver livro")
        print("6 - Remover livro")
        print("7 - Estatísticas")
        print("0 - Sair")
        opcao = input("Escolha: ").strip()

        if opcao == "1":
            cadastrar_livro()
        elif opcao == "2":
            listar_livros()
        elif opcao == "3":
            buscar_livro()
        elif opcao == "4":
            emprestar_livro()
        elif opcao == "5":
            devolver_livro()
        elif opcao == "6":
            remover_livro()
        elif opcao == "7":
            mostrar_estatisticas()
        elif opcao == "0":
            print("Até mais! Os dados continuam salvos.")
            break
        else:
            print("Opção inválida. Escolha de 0 a 7.")


if __name__ == "__main__":
    iniciar_banco()
    escolhas()
