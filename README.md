# Biblioteca V2

Sistema de biblioteca em Python com banco de dados SQLite.

## Requisitos
- Python 3.9 ou superior
- Nenhuma dependência externa

## Executar
```bash
python main.py
```

O arquivo `biblioteca.db` já vem inicializado. Se for apagado, o programa
cria novamente o banco e a tabela ao iniciar.

## Funcionalidades
- Cadastro, listagem, busca e remoção de livros
- Empréstimo e devolução por ID
- Estatísticas e identificação do livro mais antigo
- Validação de entradas
- Dados persistentes entre execuções

Cada exemplar recebe um ID próprio. Assim, cópias com o mesmo título podem
ser controladas separadamente. Livros emprestados não podem ser removidos.
