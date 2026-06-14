import subprocess
import os

# Função para acessar o diretório do Firebird
def acessar_diretorio_firebird():
    try:
        # Navega até o diretório do Firebird
        os.chdir("C:\\Fortes\\Firebird_2_5\\bin")
        print("Diretório do Firebird acessado com sucesso.")
    except Exception as e:
        print(f"Erro ao acessar o diretório do Firebird: {e}")

# Função para verificar erros no banco de dados
def verificar_erros_banco():
    caminho_banco = r"C:\Fortes\Dados\AC1.FDB"
    if not os.path.exists(caminho_banco):
        print(f"Erro: O arquivo {caminho_banco} não foi encontrado.")
        return

    try:
        comando = f'gfix -v -f {caminho_banco} -user sysdba -pass masterkey'
        resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
        print("Verificação de erros no banco de dados:")
        print(resultado.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Erro ao verificar erros no banco de dados: {e.stderr}")

# Função para corrigir erros no banco de dados
def corrigir_erros_banco():
    caminho_banco = r"C:\Fortes\Dados\AC1.FDB"
    if not os.path.exists(caminho_banco):
        print(f"Erro: O arquivo {caminho_banco} não foi encontrado.")
        return

    try:
        comando = f'gfix -m -f {caminho_banco} -user sysdba -pass masterkey'
        resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
        print("Correção de erros no banco de dados:")
        print(resultado.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Erro ao corrigir erros no banco de dados: {e.stderr}")

# Função para limpar a lixeira do banco de dados
def limpar_lixeira_banco():
    caminho_banco = r"C:\Fortes\Dados\AC1.FDB"
    if not os.path.exists(caminho_banco):
        print(f"Erro: O arquivo {caminho_banco} não foi encontrado.")
        return

    try:
        comando = f'gfix -sweep -user sysdba -pass masterkey {caminho_banco}'
        resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
        print("Limpeza da lixeira do banco de dados:")
        print(resultado.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Erro ao limpar a lixeira do banco de dados: {e.stderr}")

# Função para fazer backup do banco de dados
def fazer_backup_banco():
    caminho_banco = r"C:\Fortes\Dados\AC1.FDB"
    caminho_backup = r"C:\Fortes\Dados\AC.FBK"
    if not os.path.exists(caminho_banco):
        print(f"Erro: O arquivo {caminho_banco} não foi encontrado.")
        return

    try:
        comando = f'gbak -b -v -g -l -user sysdba -pass masterkey {caminho_banco} {caminho_backup}'
        resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
        print("Backup do banco de dados realizado com sucesso:")
        print(resultado.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Erro ao fazer backup do banco de dados: {e.stderr}")

# Função para restaurar o backup do banco de dados
def restaurar_backup_banco():
    caminho_backup = r"C:\Fortes\Dados\AC.FBK"
    caminho_restaurado = r"C:\Fortes\Dados\AC.FDB"
    if not os.path.exists(caminho_backup):
        print(f"Erro: O arquivo {caminho_backup} não foi encontrado.")
        return

    try:
        comando = f'gbak -r -v -p 8192 -user sysdba -pass masterkey {caminho_backup} {caminho_restaurado}'
        resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
        print("Restauração do backup do banco de dados realizada com sucesso:")
        print(resultado.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Erro ao restaurar o backup do banco de dados: {e.stderr}")

# Função para executar todas as etapas em sequência
def executar_todas_etapas():
    print("Iniciando processo de manutenção do banco de dados...")
    acessar_diretorio_firebird()
    verificar_erros_banco()
    corrigir_erros_banco()
    limpar_lixeira_banco()
    fazer_backup_banco()
    restaurar_backup_banco()
    print("Processo de manutenção concluído com sucesso!")

# Menu principal
def menu():
    while True:
        print("\n--- Menu de Manutenção do Banco de Dados ---")
        print("1. Verificar erros no banco de dados")
        print("2. Corrigir erros no banco de dados")
        print("3. Limpar lixeira do banco de dados")
        print("4. Fazer backup do banco de dados")
        print("5. Restaurar backup do banco de dados")
        print("6. Executar todas as etapas")
        print("7. Sair")
        escolha = input("Escolha uma opção: ")

        if escolha == '1':
            verificar_erros_banco()
        elif escolha == '2':
            corrigir_erros_banco()
        elif escolha == '3':
            limpar_lixeira_banco()
        elif escolha == '4':
            fazer_backup_banco()
        elif escolha == '5':
            restaurar_backup_banco()
        elif escolha == '6':
            executar_todas_etapas()
        elif escolha == '7':
            print("Encerrando o programa...")
            break
        else:
            print("Opção inválida. Tente novamente.")

if __name__ == "__main__":
    menu()